#pragma once
#include "config.h"
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace lv10 {

struct DacPair {
  uint16_t code_a;
  uint16_t code_b;
};

inline uint32_t crc32_compute(const uint8_t* data, size_t len) {
  uint32_t crc = 0xFFFFFFFFu;
  for (size_t i = 0; i < len; ++i) {
    crc ^= data[i];
    for (int b = 0; b < 8; ++b) {
      crc = (crc >> 1) ^ ((crc & 1u) ? 0xEDB88320u : 0u);
    }
  }
  return ~crc;
}

inline void init_default_cal(CalTable& tbl) {
  tbl.magic = 0x4C563130u; // "LV10"
  tbl.version = CAL_VERSION;
  for (int r = 0; r < 3; ++r) {
    for (int m = 0; m < CAL_COUNT; ++m) {
      tbl.entries[r][m].gain = 1.0f;
      tbl.entries[r][m].offset_mv = 0.0f;
    }
  }
  tbl.monitor = {1.f,0.f};
  tbl.crc32 = crc32_compute(reinterpret_cast<const uint8_t*>(&tbl), sizeof(CalTable) - sizeof(uint32_t));
}

inline bool valid_trim(int r, const CalEntry& c) {
  return r >= 0 && r < 3 && std::isfinite(c.gain) && std::isfinite(c.offset_mv) &&
         c.gain >= 0.95f && c.gain <= 1.05f &&
         std::fabs(c.offset_mv) <= 50.0 * ATT_FACTORS[r];
}

inline bool valid_monitor(const CalEntry& c) {
  return std::isfinite(c.gain) && std::isfinite(c.offset_mv) &&
         c.gain>=.95f && c.gain<=1.05f && std::fabs(c.offset_mv)<=150.;
}

inline bool validate_cal(const CalTable& tbl) {
  if (tbl.magic != 0x4C563130u || tbl.version != CAL_VERSION) return false;
  uint32_t calc = crc32_compute(reinterpret_cast<const uint8_t*>(&tbl), sizeof(CalTable) - sizeof(uint32_t));
  for (int r=0; r<3; ++r)
    for (const auto& e : tbl.entries[r]) if (!valid_trim(r,e)) return false;
  return calc == tbl.crc32 && valid_monitor(tbl.monitor);
}

// Interpolate only AC residual corrections, never between AC and DC.
inline CalEntry correction_at(const CalTable& cal, int r, Hertz hz) {
  int lo=5, hi=CAL_COUNT-1; // 10 Hz and 2000 Hz
  for(int i=0;i<CAL_COUNT;i++) {
    if(hz==CAL_HZ[i])return cal.entries[r][i];
    if(CAL_HZ[i]<hz && CAL_HZ[i]>CAL_HZ[lo])lo=i;
    if(CAL_HZ[i]>hz && CAL_HZ[i]<CAL_HZ[hi])hi=i;
  }
  float t=float(hz-CAL_HZ[lo])/(CAL_HZ[hi]-CAL_HZ[lo]);
  const auto &a=cal.entries[r][lo], &b=cal.entries[r][hi];
  return {a.gain+t*(b.gain-a.gain),a.offset_mv+t*(b.offset_mv-a.offset_mv)};
}

// Nominal inverse of DAC hold, low-pass and amplifier feedback pole.
// Analogue tolerances, loading and slew are NOT included.
constexpr double PI_VALUE=3.14159265358979323846;
inline double inverse_path(Hertz hz) {
  const double w=2*PI_VALUE*hz, z=w/(2*SAMPLE_RATE_HZ);
  const double r=10000.0*10/11;
  const double x=1-w*w*r*10000*3.3e-9*1.5e-9;
  const double y=w*(r+10000)*1.5e-9;
  const double t=w*120000*10e-12;
  return (z/std::sin(z))*std::sqrt((x*x+y*y)*(1+t*t)/(1+t*t/144));
}

inline RangeId select_auto_range(double v_mag_volts) {
  double v_abs = std::fabs(v_mag_volts);
  if (v_abs <= 0.100) return RangeId::RNG_DIV100;
  if (v_abs <= 1.000) return RangeId::RNG_DIV10;
  return RangeId::RNG_X1;
}

inline bool fits_driver(double v, Hertz hz, const CalTable& cal) {
  if (!std::isfinite(v) || std::fabs(v)>10 || (hz!=DC && (hz<FREQ_MIN || hz>FREQ_MAX))) return false;
  int r = static_cast<int>(select_auto_range(v));
  CalEntry e = correction_at(cal,r,hz);
  if (!valid_trim(r,e)) return false;
  double pk = std::fabs(v - e.offset_mv * 0.001);
  if (hz != DC) {
    if (v < .003) return false;
    pk = v * std::sqrt(2.0) * inverse_path(hz) + std::fabs(e.offset_mv * 0.001);
  }
  return pk <= 14.6 * ATT_FACTORS[r] * e.gain;
}

inline const char* range_label(RangeId r) {
  switch (r) {
    case RangeId::RNG_DIV100: return "/100";
    case RangeId::RNG_DIV10:  return "/10";
    default:                  return "x1";
  }
}

inline uint16_t clamp_dac12(double v_dac) {
  long c = std::lround((v_dac / VREF_VOLTS) * 4096.0);
  if (c < 0) c = 0;
  if (c > DAC_MAX_CODE) c = DAC_MAX_CODE;
  return static_cast<uint16_t>(c);
}

// Converts desired instantaneous driver voltage (before attenuator, range +-15.0 V)
// into Coarse (Ch A) + Fine (Ch B) 12-bit DAC codes.
inline DacPair driver_volts_to_codes(double v_drv_req, RangeId rng) {
  if (rng == RangeId::RNG_DIV100 && std::fabs(v_drv_req) <= 1.25) {
    // Fine-only mode on /100: Ch A stays fixed at midscale, Ch B gives ~6.66 uV/LSB at output!
    double vb = (VREF_VOLTS * 0.5) + (v_drv_req / GAIN_B);
    return {static_cast<uint16_t>(DAC_MID_CODE), clamp_dac12(vb)};
  }
  double va_swing = std::max(-13.5, std::min(13.5, v_drv_req));
  uint16_t code_a = clamp_dac12((VREF_VOLTS * 0.5) + (va_swing / GAIN_A));
  double va_actual = (static_cast<double>(code_a) / 4096.0) * VREF_VOLTS;
  double v_drv_a = (va_actual - VREF_VOLTS * 0.5) * GAIN_A;
  double v_rem = v_drv_req - v_drv_a;
  uint16_t code_b = clamp_dac12((VREF_VOLTS * 0.5) + (v_rem / GAIN_B));
  return {code_a, code_b};
}

// Compute calibrated DC target DAC pair
inline DacPair compute_dc_codes(double target_volts, RangeId rng, const CalTable& cal) {
  const CalEntry& ce = cal.entries[static_cast<int>(rng)][0];
  double v_corr = (target_volts - static_cast<double>(ce.offset_mv) * 1e-3) / static_cast<double>(ce.gain);
  double v_drv = v_corr / ATT_FACTORS[static_cast<int>(rng)];
  return driver_volts_to_codes(v_drv, rng);
}

// Half-wave lookup: sin(-pi/2..+pi/2), folded around +/- pi/2 in the ISR.
// The 40000-state accumulator steps by an integer Hz, no phase rounding.
inline __attribute__((always_inline)) uint16_t sine_index(uint16_t phase){
  constexpr int q=SAMPLE_RATE_HZ/4;
  return (phase<q)?q+phase:((phase<3*q)?3*q-phase:phase-3*q);
}
inline __attribute__((always_inline)) uint16_t next_phase(uint16_t phase,Hertz hz){
  uint32_t n=uint32_t(phase)+hz;
  return n>=SAMPLE_RATE_HZ?n-SAMPLE_RATE_HZ:n;
}
inline void build_ac_lut(double target_vrms,Hertz hz,RangeId rng,const CalTable& cal,DacPair* lut){
  int r=static_cast<int>(rng);
  auto trim=correction_at(cal,r,hz);
  double peak=target_vrms*std::sqrt(2.0)*inverse_path(hz)/(ATT_FACTORS[r]*trim.gain);
  double off=-trim.offset_mv*.001/(ATT_FACTORS[r]*trim.gain);
  constexpr double delta=2*PI_VALUE/SAMPLE_RATE_HZ;
  const double c=std::cos(delta),s=std::sin(delta);
  double cs=0,sn=-1;
  for(int i=0;i<SINE_LUT_SIZE;++i){
    lut[i]=driver_volts_to_codes(peak*sn+off,rng);
    double temp=cs*c-sn*s;
    sn=sn*c+cs*s;
    cs=temp;
  }
}
} // namespace lv10

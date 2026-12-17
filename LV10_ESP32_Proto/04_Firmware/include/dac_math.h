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
  tbl.version = 1u;
  for (int r = 0; r < 3; ++r) {
    for (int m = 0; m < 4; ++m) {
      tbl.entries[r][m].gain = 1.0f;
      tbl.entries[r][m].offset_mv = 0.0f;
    }
  }
  tbl.crc32 = crc32_compute(reinterpret_cast<const uint8_t*>(&tbl), sizeof(CalTable) - sizeof(uint32_t));
}

inline bool valid_trim(int r, const CalEntry& c) {
  return r >= 0 && r < 3 && std::isfinite(c.gain) && std::isfinite(c.offset_mv) &&
         c.gain >= 0.95f && c.gain <= 1.05f &&
         std::fabs(c.offset_mv) <= 50.0 * ATT_FACTORS[r];
}

inline bool validate_cal(const CalTable& tbl) {
  if (tbl.magic != 0x4C563130u || tbl.version != 1u) return false;
  uint32_t calc = crc32_compute(reinterpret_cast<const uint8_t*>(&tbl), sizeof(CalTable) - sizeof(uint32_t));
  for (int r=0; r<3; ++r)
    for (const auto& e : tbl.entries[r]) if (!valid_trim(r,e)) return false;
  return calc == tbl.crc32;
}

inline uint16_t mode_freq_hz(WaveMode m) {
  switch (m) {
    case WaveMode::AC_50HZ:   return 50;
    case WaveMode::AC_400HZ:  return 400;
    case WaveMode::AC_1000HZ: return 1000;
    default:                  return 0;
  }
}

inline RangeId select_auto_range(double v_mag_volts) {
  double v_abs = std::fabs(v_mag_volts);
  if (v_abs <= 0.100) return RangeId::RNG_DIV100;
  if (v_abs <= 1.000) return RangeId::RNG_DIV10;
  return RangeId::RNG_X1;
}

inline bool fits_driver(double v, WaveMode mode, const CalTable& cal) {
  if (!std::isfinite(v) || std::fabs(v)>10 || static_cast<int>(mode)>3) return false;
  int r = static_cast<int>(select_auto_range(v));
  const CalEntry& e = cal.entries[r][static_cast<int>(mode)];
  if (!valid_trim(r,e)) return false;
  double pk = std::fabs(v - e.offset_mv * 0.001);
  if (mode != WaveMode::DC) {
    if (v < .003) return false;
    double z = 3.14159265358979323846 * mode_freq_hz(mode) / SAMPLE_RATE_HZ;
    pk = v * std::sqrt(2.0) * z / std::sin(z) + std::fabs(e.offset_mv * 0.001);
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
  const CalEntry& ce = cal.entries[static_cast<int>(rng)][static_cast<int>(WaveMode::DC)];
  double v_corr = (target_volts - static_cast<double>(ce.offset_mv) * 1e-3) / static_cast<double>(ce.gain);
  double v_drv = v_corr / ATT_FACTORS[static_cast<int>(rng)];
  return driver_volts_to_codes(v_drv, rng);
}

// Precompute one full 800-sample period LUT for AC mode (50 / 400 / 1000 Hz)
// Uses ZOH sinc pre-compensation + NVS gain & offset calibration.
inline void build_ac_lut(double target_vrms, WaveMode mode, RangeId rng, const CalTable& cal,
                         DacPair* out_lut, uint16_t& out_period_samples) {
  uint16_t f_hz = mode_freq_hz(mode);
  if (f_hz == 0) f_hz = 50;
  out_period_samples = static_cast<uint16_t>(SAMPLE_RATE_HZ / f_hz); // 800, 100, or 40

  const CalEntry& ce = cal.entries[static_cast<int>(rng)][static_cast<int>(mode)];
  double z = 3.14159265358979323846 * static_cast<double>(f_hz) / static_cast<double>(SAMPLE_RATE_HZ);
  double zoh_comp = z / std::sin(z);
  double v_pk_corr = (target_vrms * 1.41421356237309504880 * zoh_comp) / static_cast<double>(ce.gain);
  double v_off_v = -(static_cast<double>(ce.offset_mv) * 1e-3) / static_cast<double>(ce.gain);
  double att = ATT_FACTORS[static_cast<int>(rng)];

  for (uint16_t i = 0; i < out_period_samples; ++i) {
    double phase = (2.0 * 3.14159265358979323846 * static_cast<double>(i)) / static_cast<double>(out_period_samples);
    double v_inst = v_pk_corr * std::sin(phase) + v_off_v;
    out_lut[i] = driver_volts_to_codes(v_inst / att, rng);
  }
}

} // namespace lv10

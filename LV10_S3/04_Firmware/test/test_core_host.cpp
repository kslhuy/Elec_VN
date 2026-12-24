#include <cassert>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "../include/config.h"
#include "../include/dac_math.h"
#include "../include/relay_ctrl.h"

using namespace lv10;

struct MockRelayIo : public RelayIo {
  bool x1 = false;
  bool div10 = false;
  bool out_en = false;
  bool sim_stuck_closed = false;
  bool sim_arm_open = false;
  int zero_calls = 0;
  std::vector<std::string> log;

  void set_x1(bool on) override {
    // Verify K1 & K2 never both energized!
    assert(!(on && div10));
    x1 = on;
    log.push_back(on ? "K1=ON" : "K1=OFF");
  }
  void set_div10(bool on) override {
    assert(!(on && x1));
    div10 = on;
    log.push_back(on ? "K2=ON" : "K2=OFF");
  }
  void set_out_en(bool on) override {
    out_en = on;
    log.push_back(on ? "K3=ON" : "K3=OFF");
  }
  bool read_fb_n() override {
    if (sim_stuck_closed) return false; // stuck LOW
    if (sim_arm_open) return true;      // stuck HIGH (J6 open)
    return !out_en;                     // normal: LOW when closed
  }
  void delay_ms(uint32_t) override {}
  void zero_dac() override {
    zero_calls++;
    log.push_back("DAC_ZERO");
  }
};

static double ideal_out_volts(DacPair p, RangeId rng) {
  double va = (static_cast<double>(p.code_a) / 4096.0) * VREF_VOLTS;
  double vb = (static_cast<double>(p.code_b) / 4096.0) * VREF_VOLTS;
  double vfilt = (10.0 / 11.0) * va + (1.0 / 11.0) * vb;
  double vdrv = 12.0 * vfilt - 6.0 * VREF_VOLTS;
  return vdrv * ATT_FACTORS[static_cast<int>(rng)];
}

int main() {
  // 1. Calibration CRC32 & defaults
  CalTable cal{};
  init_default_cal(cal);
  assert(validate_cal(cal));
  cal.entries[2][0].gain = 1.005f;
  assert(!validate_cal(cal)); // CRC must fail if unsealed
  cal.crc32 = crc32_compute(reinterpret_cast<const uint8_t*>(&cal), sizeof(CalTable) - sizeof(uint32_t));
  assert(validate_cal(cal));
  init_default_cal(cal);

  // 2. Auto-range selection
  assert(select_auto_range(0.003) == RangeId::RNG_DIV100);
  assert(select_auto_range(-0.100) == RangeId::RNG_DIV100);
  assert(select_auto_range(0.300) == RangeId::RNG_DIV10);
  assert(select_auto_range(-1.000) == RangeId::RNG_DIV10);
  assert(select_auto_range(.100001) == RangeId::RNG_DIV10);
  assert(select_auto_range(1.000001) == RangeId::RNG_X1);
  assert(select_auto_range(10.000) == RangeId::RNG_X1);

  // 3. DC Coarse+Fine accuracy across all ranges
  const double dc_pts[] = {0.003, -0.003, 0.030, -0.030, 0.100, 0.300, -1.000, 5.000, -10.000};
  for (double vt : dc_pts) {
    RangeId r = select_auto_range(vt);
    DacPair cp = compute_dc_codes(vt, r, cal);
    double v_act = ideal_out_volts(cp, r);
    double err_pct = 100.0 * std::fabs(v_act - vt) / std::fabs(vt);
    std::printf("DC target=%+.4fV rng=%s codes=(%u,%u) actual=%+.6fV err=%.4f%%\n",
                vt, range_label(r), cp.code_a, cp.code_b, v_act, err_pct);
    assert(err_pct < 0.15);
    if (std::fabs(vt) <= 0.010) {
      assert(cp.code_a == DAC_MID_CODE); // Fine-only mode active at 3 mV!
    }
  }

  // Exact DDS phase, code range and quantized RMS for all 1,991 frequency choices.
  DacPair lut[SINE_LUT_SIZE];
  for(int p=0; p<40000; ++p){
    unsigned i=sine_index(p);
    assert(i<SINE_LUT_SIZE);
    assert(std::fabs(std::sin(2*PI_VALUE*p/40000.)-std::sin(2*PI_VALUE*(int(i)-10000)/40000.))<1e-12);
  }
  double worst=0;
  for(int f=FREQ_MIN; f<=FREQ_MAX; f++){
    for(double target:{.003,.3,10.}){
      auto r=select_auto_range(target);
      assert(fits_driver(target,f,cal));
      build_ac_lut(target,f,r,cal,lut);
      uint16_t phase=0;
      double sum2=0;
      int wraps=0;
      for(int n=0;n<40000;n++){
        auto pair=lut[sine_index(phase)];
        assert(pair.code_a<=4095 && pair.code_b<=4095);
        double v=ideal_out_volts(pair,r);
        sum2+=v*v;
        uint16_t prev=phase;
        phase=next_phase(phase,f);
        if(phase<prev)++wraps;
      }
      assert(phase==0 && wraps==f);
      double rms=std::sqrt(sum2/40000.)/inverse_path(f);
      double err=100*std::fabs(rms-target)/target;
      if(f==10||f==45||f==50||f==60||f==400||f==1000||f==1234||f==2000)
        std::printf("DDS %4d Hz set %.3f Vrms quantized %.8f Vrms residual %.5f%%\n",f,target,rms,err);
      worst=std::max(worst,err);
      assert(err < .15);
    }
  }
  std::printf("PASS 1991 DDS frequencies x 3 amplitudes, max arithmetic RMS residual %.5f%% (ideal DAC, nominal inverse)\n",worst);
  // 5. Safe Relay State Machine & Fault Lockout
  MockRelayIo io;
  SafeRelayController rly(io);
  rly.force_safe_off();
  assert(rly.state() == OutputState::SAFE_OFF);
  assert(!io.out_en && !io.x1 && !io.div10);

  // J6 ARM_LINK open -> cannot enable output
  io.sim_arm_open = true;
  assert(!rly.set_output_enable(true));
  assert(rly.state() == OutputState::FAULT_LOCKOUT);
  io.sim_arm_open = false;
  assert(!rly.set_output_enable(true));
  SafeRelayController recovered(io);
  assert(recovered.force_safe_off());

  // Normal enable & break-before-make range switch
  assert(recovered.set_output_enable(true));
  assert(recovered.state() == OutputState::ACTIVE);
  assert(recovered.switch_range_safely(RangeId::RNG_X1));
  assert(io.x1 && !io.div10 && !io.out_en); // K3 turned OFF before switching!
  assert(recovered.set_output_enable(true));

  // Stuck relay fault detection
  io.sim_stuck_closed = true;
  assert(!recovered.set_output_enable(false));
  assert(recovered.state() == OutputState::FAULT_LOCKOUT);
  assert(!recovered.set_output_enable(true)); // Locked out!

  std::printf("ALL HOST FIRMWARE UNIT TESTS PASSED.\n");
  return 0;
}

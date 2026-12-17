#pragma once
#include <stdint.h>

namespace lv10 {

// Hardware GPIO map — must match 02_Ho_so/Pinout.csv and KiCad schematic
constexpr int PIN_DAC_MOSI   = 23;
constexpr int PIN_DAC_SCK    = 18;
constexpr int PIN_DAC_CS_N   = 5;
constexpr int PIN_DAC_LDAC_N = 19;

constexpr int PIN_OLED_SCL   = 22;
constexpr int PIN_OLED_SDA   = 21;

constexpr int PIN_ENC_A      = 32;
constexpr int PIN_ENC_B      = 33;
constexpr int PIN_ENC_SW     = 25;

constexpr int PIN_RLY_X1     = 26;
constexpr int PIN_RLY_DIV10  = 27;
constexpr int PIN_RLY_OUT_EN = 17;
constexpr int PIN_OUT_FB_N   = 34; // Input-only, external 10k pull-up R26 to 3V3

// Analog chain constants (verified against 03_Mo_phong/run_sim.py)
constexpr double VREF_VOLTS    = 2.500;
constexpr int    DAC_MAX_CODE  = 4095;
constexpr int    DAC_MID_CODE  = 2048;
constexpr double GAIN_A        = 12.0 * (10.0 / 11.0); // 10.9090909 V/V
constexpr double GAIN_B        = 12.0 * (1.0 / 11.0);  //  1.0909091 V/V
constexpr double ATT_FACTORS[3] = {0.01, 0.10, 1.00};  // 0=/100, 1=/10, 2=x1

constexpr uint32_t SAMPLE_RATE_HZ = 40000;
constexpr uint16_t SINE_LUT_SIZE  = 800; // 40000 / 50 Hz = 800 exact!

// Safety timings (ms)
constexpr uint32_t RELAY_SETTLE_MS = 15;
constexpr uint32_t FB_CHECK_MS     = 25;

enum class WaveMode : uint8_t {
  DC = 0,
  AC_50HZ = 1,
  AC_400HZ = 2,
  AC_1000HZ = 3
};

enum class RangeId : uint8_t {
  RNG_DIV100 = 0, // <= 100 mV
  RNG_DIV10  = 1, // <= 1 V
  RNG_X1     = 2  // <= 10 V
};

enum class OutputState : uint8_t {
  SAFE_OFF = 0,
  SWITCHING = 1,
  ACTIVE = 2,
  FAULT_LOCKOUT = 3
};

struct CalEntry {
  float gain;      // Multiplicative factor (nominal 1.0f)
  float offset_mv; // Additive output offset trim in mV (nominal 0.0f)
};

struct CalTable {
  uint32_t magic;
  uint32_t version;
  CalEntry entries[3][4]; // [range: 0..2][mode: 0..3]
  uint32_t crc32;
};

} // namespace lv10

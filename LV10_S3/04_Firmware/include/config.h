#pragma once
#include <stdint.h>

namespace lv10 {

// ESP32-S3-WROOM-1-N8. FSPI reserved for DAC, HSPI reserved for TFT.
constexpr int PIN_DAC_MOSI = 11, PIN_DAC_SCK = 12;
constexpr int PIN_DAC_CS_N = 10, PIN_DAC_LDAC_N = 13;
constexpr int PIN_I2C_SDA = 8, PIN_I2C_SCL = 9;
constexpr int PIN_ENC_A = 1, PIN_ENC_B = 2, PIN_ENC_SW = 18;
constexpr int PIN_RLY_X1 = 14, PIN_RLY_DIV10 = 15;
constexpr int PIN_RLY_OUT_EN = 16, PIN_OUT_FB_N = 17;
constexpr int PIN_OUTPUT_KEY = 21; // pull-up to 3V3, NO switch to GND
constexpr int TFT_SCK = 6, TFT_MOSI = 7, TFT_CS = 5, TFT_DC = 4;
constexpr int UART_RX = 44, UART_TX = 43;

// Analog chain constants (verified against 03_Mo_phong/simulate.py)
constexpr double VREF_VOLTS    = 2.500;
constexpr int    DAC_MAX_CODE  = 4095;
constexpr int    DAC_MID_CODE  = 2048;
constexpr double GAIN_A        = 12.0 * (10.0 / 11.0); // 10.9090909 V/V
constexpr double GAIN_B        = 12.0 * (1.0 / 11.0);  //  1.0909091 V/V
constexpr double ATT_FACTORS[3] = {0.01, 0.10, 1.00};  // 0=/100, 1=/10, 2=x1

constexpr uint32_t SAMPLE_RATE_HZ = 40000;
constexpr uint16_t SINE_LUT_SIZE = SAMPLE_RATE_HZ/2+1;
static_assert(SAMPLE_RATE_HZ%4==0 && SAMPLE_RATE_HZ<=65535,"DDS clock");
using Hertz=uint16_t;
constexpr Hertz DC=0, FREQ_MIN=10, FREQ_MAX=2000;
constexpr Hertz TONES[]={10,20,30,45,50,60,100,120,200,400,440,500,800,1000,1200,1500,2000};
constexpr Hertz CAL_HZ[]={DC,50,400,1000,45,10,60,100,200,500,1500,2000};
constexpr int CAL_COUNT=sizeof CAL_HZ / sizeof *CAL_HZ;
constexpr uint32_t CAL_VERSION=3;

// Safety timings (ms)
constexpr uint32_t RELAY_SETTLE_MS = 15;
constexpr uint32_t FB_CHECK_MS     = 25;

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
  CalEntry entries[3][CAL_COUNT]; // range, anchor in CAL_HZ
  CalEntry monitor; // approximate, DC-only readback; independent of source trims
  uint32_t crc32;
};

} // namespace lv10

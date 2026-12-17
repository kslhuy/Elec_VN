#pragma once
#include "config.h"
#include <Arduino.h>
#ifdef ARDUINO_ARCH_ESP32
#include <esp32-hal-spi.h>
#include <soc/spi_struct.h>
#include <soc/gpio_struct.h>
#include <esp32/rom/ets_sys.h>
#else
#include <SPI.h>  // Host test
#endif

namespace lv10 {
class DacMcp4922 {
  volatile bool failed_ = false;
#ifdef ARDUINO_ARCH_ESP32
  // Dedicated VSPI peripheral on the classic ESP32. No RTOS mutex in the ISR.
  static inline __attribute__((always_inline)) bool frame(uint16_t w) {
    SPI3.data_buf[0] = __builtin_bswap16(w);
    GPIO.out_w1tc = 1u << PIN_DAC_CS_N;
    SPI3.cmd.usr = 1;
    unsigned limit = 256;
    while (SPI3.cmd.usr && --limit) {}
    GPIO.out_w1ts = 1u << PIN_DAC_CS_N;
    ets_delay_us(1);
    return limit != 0;
  }
#endif
public:
  bool good() const { return !failed_; }
  void begin() {
    pinMode(PIN_DAC_CS_N, OUTPUT);
    digitalWrite(PIN_DAC_CS_N, HIGH);
    pinMode(PIN_DAC_LDAC_N, OUTPUT);
    digitalWrite(PIN_DAC_LDAC_N, HIGH);
#ifdef ARDUINO_ARCH_ESP32
    auto* bus = spiStartBus(VSPI, spiFrequencyToClockDiv(10000000), SPI_MODE0, SPI_MSBFIRST);
    if (!bus) { failed_ = true; return; }
    spiAttachSCK(bus, PIN_DAC_SCK);
    spiAttachMOSI(bus, PIN_DAC_MOSI);
    SPI3.user.usr_miso = 0;
    SPI3.mosi_dlen.usr_mosi_dbitlen = 15;
    SPI3.miso_dlen.usr_miso_dbitlen = 0;
#else
    SPI.begin(PIN_DAC_SCK, -1, PIN_DAC_MOSI, PIN_DAC_CS_N);
#endif
    write_midscale();
  }
  void write_midscale() { write_pair(DAC_MID_CODE,DAC_MID_CODE); }

  inline __attribute__((always_inline)) void write_pair(uint16_t a, uint16_t b) {
    if (failed_) return;
    // A then B, unbuffered reference, gain 1, simultaneous active-low LDAC.
    uint16_t cmd_a = 0x3000u | (a & 0x0fffu);
    uint16_t cmd_b = 0xb000u | (b & 0x0fffu);
#ifdef ARDUINO_ARCH_ESP32
    if (!frame(cmd_a) || !frame(cmd_b)) {
      failed_ = true;
      GPIO.out_w1tc = 1u << PIN_RLY_OUT_EN;
      return;
    }
    GPIO.out_w1tc = 1u << PIN_DAC_LDAC_N;
    ets_delay_us(1);
    GPIO.out_w1ts = 1u << PIN_DAC_LDAC_N;
#else
    SPI.transfer16(cmd_a);
    SPI.transfer16(cmd_b);
    SPI.endTransaction();
#endif
  }
};
} // namespace lv10

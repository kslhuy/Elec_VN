#pragma once
#include "config.h"
#include "dac_math.h"
#include <Arduino.h>
#include <SPI.h>

namespace lv10 {

class DacMcp4922 {
public:
  void begin() {
    pinMode(PIN_DAC_CS_N, OUTPUT);
    pinMode(PIN_DAC_LDAC_N, OUTPUT);
    digitalWrite(PIN_DAC_CS_N, HIGH);
    digitalWrite(PIN_DAC_LDAC_N, HIGH);

    SPI.begin(PIN_DAC_SCK, -1, PIN_DAC_MOSI, PIN_DAC_CS_N);
    write_midscale();
  }

  void write_midscale() {
    write_pair(static_cast<uint16_t>(DAC_MID_CODE), static_cast<uint16_t>(DAC_MID_CODE));
  }

  // ISR-friendly synchronous dual-channel update:
  // MCP4922 16-bit frame: [A/B(15), BUF(14)=0, ~GA(13)=1(1x), ~SHDN(12)=1(active), D11..D0]
  void IRAM_ATTR write_pair(uint16_t code_a, uint16_t code_b) {
    uint16_t cmd_a = static_cast<uint16_t>(0x3000u | (code_a & 0x0FFFu));
    uint16_t cmd_b = static_cast<uint16_t>(0xB000u | (code_b & 0x0FFFu));

    SPI.beginTransaction(SPISettings(20000000, MSBFIRST, SPI_MODE0));
    digitalWrite(PIN_DAC_CS_N, LOW);
    SPI.transfer16(cmd_a);
    digitalWrite(PIN_DAC_CS_N, HIGH);

    digitalWrite(PIN_DAC_CS_N, LOW);
    SPI.transfer16(cmd_b);
    digitalWrite(PIN_DAC_CS_N, HIGH);
    SPI.endTransaction();

    // Latch both channels simultaneously
    digitalWrite(PIN_DAC_LDAC_N, LOW);
    delayMicroseconds(1);
    digitalWrite(PIN_DAC_LDAC_N, HIGH);
  }
};

} // namespace lv10

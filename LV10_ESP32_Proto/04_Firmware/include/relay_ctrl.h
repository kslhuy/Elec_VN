#pragma once
#include "config.h"

#ifdef ARDUINO
#include <Arduino.h>
#endif

namespace lv10 {

// Pure hardware-abstraction interface so host unit tests can test the exact state machine
struct RelayIo {
  virtual ~RelayIo() = default;
  virtual void set_x1(bool on) = 0;
  virtual void set_div10(bool on) = 0;
  virtual void set_out_en(bool on) = 0;
  virtual bool read_fb_n() = 0; // LOW = K3 closed, HIGH = K3 open
  virtual void delay_ms(uint32_t ms) = 0;
  virtual void zero_dac() = 0;
};

#ifdef ARDUINO
struct EspRelayIo : public RelayIo {
  void begin() {
    pinMode(PIN_RLY_X1, OUTPUT);
    pinMode(PIN_RLY_DIV10, OUTPUT);
    pinMode(PIN_RLY_OUT_EN, OUTPUT);
    pinMode(PIN_OUT_FB_N, INPUT); // External 10k pull-up R26 on PCB
    digitalWrite(PIN_RLY_OUT_EN, LOW);
    digitalWrite(PIN_RLY_X1, LOW);
    digitalWrite(PIN_RLY_DIV10, LOW);
  }
  void set_x1(bool on) override { digitalWrite(PIN_RLY_X1, on ? HIGH : LOW); }
  void set_div10(bool on) override { digitalWrite(PIN_RLY_DIV10, on ? HIGH : LOW); }
  void set_out_en(bool on) override { digitalWrite(PIN_RLY_OUT_EN, on ? HIGH : LOW); }
  bool read_fb_n() override { return digitalRead(PIN_OUT_FB_N) != 0; }
  void delay_ms(uint32_t ms) override { ::delay(ms); }
  void zero_dac() override {
    if (zero_cb) zero_cb();
  }
  void (*zero_cb)() = nullptr;
};
#endif

class SafeRelayController {
public:
  explicit SafeRelayController(RelayIo& io) : io_(io) {}

  void force_safe_off() {
    io_.zero_dac();
    io_.set_out_en(false);
    io_.delay_ms(RELAY_SETTLE_MS);
    io_.set_x1(false);
    io_.set_div10(false);
    current_range_ = RangeId::RNG_DIV100;
    if (state_ != OutputState::FAULT_LOCKOUT) {
      state_ = OutputState::SAFE_OFF;
    }
  }

  bool clear_fault() {
    io_.set_out_en(false);
    io_.delay_ms(RELAY_SETTLE_MS);
    if (!io_.read_fb_n()) {
      // K3 still reads shorted LOW while disabled -> hardware stuck contact!
      return false;
    }
    state_ = OutputState::SAFE_OFF;
    return true;
  }

  bool switch_range_safely(RangeId target_range) {
    if (state_ == OutputState::FAULT_LOCKOUT) return false;
    bool was_active = (state_ == OutputState::ACTIVE);
    if (was_active) {
      state_ = OutputState::SWITCHING;
      io_.zero_dac();
      io_.set_out_en(false);
      io_.delay_ms(RELAY_SETTLE_MS);
      if (!io_.read_fb_n()) {
        // Relay failed to open!
        state_ = OutputState::FAULT_LOCKOUT;
        return false;
      }
    }
    // Set K1 / K2 while output is disconnected
    switch (target_range) {
      case RangeId::RNG_DIV100:
        io_.set_x1(false);
        io_.set_div10(false);
        break;
      case RangeId::RNG_DIV10:
        io_.set_x1(false);
        io_.set_div10(true);
        break;
      case RangeId::RNG_X1:
        io_.set_div10(false);
        io_.set_x1(true);
        break;
    }
    io_.delay_ms(RELAY_SETTLE_MS);
    current_range_ = target_range;
    return true;
  }

  // Enables K3 and verifies OUT_FB_N feedback (returns false if J6 ARM_LINK open or contact fault)
  bool set_output_enable(bool enable) {
    if (state_ == OutputState::FAULT_LOCKOUT) return false;
    if (!enable) {
      io_.zero_dac();
      io_.set_out_en(false);
      io_.delay_ms(RELAY_SETTLE_MS);
      if (!io_.read_fb_n()) {
        state_ = OutputState::FAULT_LOCKOUT;
        return false;
      }
      state_ = OutputState::SAFE_OFF;
      return true;
    }

    io_.set_out_en(true);
    io_.delay_ms(FB_CHECK_MS);
    if (io_.read_fb_n()) {
      // K3 did not close (e.g., J6 ARM_LINK jumper removed or relay open)
      io_.set_out_en(false);
      state_ = OutputState::SAFE_OFF;
      return false;
    }
    state_ = OutputState::ACTIVE;
    return true;
  }

  OutputState state() const { return state_; }
  RangeId current_range() const { return current_range_; }

private:
  RelayIo& io_;
  OutputState state_ = OutputState::SAFE_OFF;
  RangeId current_range_ = RangeId::RNG_DIV100;
};

} // namespace lv10

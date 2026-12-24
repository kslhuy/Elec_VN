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

  // A fault is latched until a reset and a successful open-contact check.
  bool trip() {
    io_.set_out_en(false);
    io_.zero_dac();
    state_ = OutputState::FAULT_LOCKOUT;
    return false;
  }
  bool fb_high() const { return io_.read_fb_n(); }
  bool supervise() {
    if (state_ == OutputState::FAULT_LOCKOUT) return false;
    if (fb_high() != (state_ != OutputState::ACTIVE)) return trip();
    return true;
  }

  bool force_safe_off() {
    if (!set_output_enable(false)) return false;
    io_.set_x1(false);
    io_.set_div10(false);
    current_range_ = RangeId::RNG_DIV100;
    io_.delay_ms(RELAY_SETTLE_MS);
    return supervise();
  }

  bool switch_range_safely(RangeId target) {
    if (!set_output_enable(false)) return false;
    if (target == current_range_) return true;
    state_ = OutputState::SWITCHING;
    io_.set_x1(false);
    io_.set_div10(false);
    io_.delay_ms(RELAY_SETTLE_MS);
    if (!supervise()) return false;
    if (target == RangeId::RNG_X1) io_.set_x1(true);
    else if (target == RangeId::RNG_DIV10) io_.set_div10(true);
    else if (target != RangeId::RNG_DIV100) return trip();
    io_.delay_ms(RELAY_SETTLE_MS);
    current_range_ = target;
    state_ = OutputState::SAFE_OFF;
    return supervise();
  }

  bool set_output_enable(bool enable) {
    if (state_ == OutputState::FAULT_LOCKOUT) return false;
    if (!enable) {
      io_.set_out_en(false);
      io_.zero_dac();
      io_.delay_ms(FB_CHECK_MS);
      state_ = OutputState::SAFE_OFF;
      return supervise();
    }
    if (state_ != OutputState::SAFE_OFF || !fb_high()) return trip();
    io_.set_out_en(true);
    io_.delay_ms(FB_CHECK_MS);
    state_ = OutputState::ACTIVE;
    return supervise();
  }
  OutputState state() const { return state_; }
  RangeId current_range() const { return current_range_; }
private:
  RelayIo& io_;
  OutputState state_ = OutputState::SAFE_OFF;
  RangeId current_range_ = RangeId::RNG_DIV100;
};
} // namespace lv10

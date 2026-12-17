#pragma once
#include "config.h"
#include "dac_math.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h>

namespace lv10 {

struct UiState {
  WaveMode mode = WaveMode::DC;
  double target_v = 0.000;      // Signed for DC (-10..+10), RMS positive for AC (0.003..10)
  int step_idx = 2;             // 0: 1mV, 1: 10mV, 2: 100mV, 3: 1V
  int cursor_field = 1;         // 0: MODE, 1: V_SET, 2: STEP
  bool editing = false;
  bool target_valid = true;
  bool dirty_signal = false;
  bool toggle_output_req = false;
  char status_banner[24] = "READY (BOOT OFF)";
};

class OledEncoderUi {
public:
  OledEncoderUi() : disp_(128, 64, &Wire, -1) {}

  bool begin() {
    Wire.begin(PIN_OLED_SDA, PIN_OLED_SCL, 400000);
    pinMode(PIN_ENC_A, INPUT);
    pinMode(PIN_ENC_B, INPUT);
    pinMode(PIN_ENC_SW, INPUT);
    last_ab_ = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
    for (uint8_t addr : {0x3C, 0x3D}) {
      Wire.beginTransmission(addr);
      if (Wire.endTransmission()==0 && disp_.begin(SSD1306_SWITCHCAPVCC,addr,false,false)) {
        ok_=true;
        break;
      }
    }
    return ok_;
  }

  void poll(UiState& ui) {
    // 1. Quadrature EC11 state table
    static const int8_t QEM[16] = {0,-1,1,0, 1,0,0,-1, -1,0,0,1, 0,1,-1,0};
    uint8_t cur_ab = static_cast<uint8_t>((digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B));
    if (cur_ab != last_ab_) {
      enc_accum_ += QEM[(last_ab_ << 2) | cur_ab];
      last_ab_ = cur_ab;
      if (enc_accum_ >= 4 || enc_accum_ <= -4) {
        int dir = (enc_accum_ > 0) ? 1 : -1;
        enc_accum_ = 0;
        handle_rotate(ui, dir);
      }
    }

    // 2. Push button (short press = edit/select, long press >= 800 ms = toggle output)
    bool pressed = (digitalRead(PIN_ENC_SW) == LOW);
    uint32_t now = millis();
    if (pressed && !btn_down_) {
      btn_down_ = true;
      btn_down_ms_ = now;
      long_fired_ = false;
    } else if (pressed && btn_down_ && !long_fired_ && (now - btn_down_ms_ >= 800)) {
      long_fired_ = true;
      ui.toggle_output_req = true;
    } else if (!pressed && btn_down_) {
      if (!long_fired_ && (now - btn_down_ms_ >= 30)) {
        ui.editing = !ui.editing;
      }
      btn_down_ = false;
    }
  }

  void render(const UiState& ui, OutputState out_st, RangeId rng) {
    if (!ok_) return;
    disp_.clearDisplay();
    disp_.setTextColor(SSD1306_WHITE);

    // Header bar
    disp_.setTextSize(1);
    disp_.setCursor(0, 0);
    disp_.print("LV10 PROTO  RNG:");
    disp_.print(range_label(rng));

    // Output state badge
    disp_.setCursor(0, 10);
    if (out_st == OutputState::ACTIVE) {
      disp_.print("OUT: [ON ] ");
    } else if (out_st == OutputState::FAULT_LOCKOUT) {
      disp_.print("OUT: [FLT] ");
    } else {
      disp_.print("OUT: [OFF] ");
    }
    disp_.print(ui.status_banner);

    // Mode line
    disp_.setCursor(0, 22);
    disp_.print(ui.cursor_field == 0 ? (ui.editing ? "*" : ">") : " ");
    disp_.print("MODE: ");
    switch (ui.mode) {
      case WaveMode::DC:        disp_.print("DC (+/-)"); break;
      case WaveMode::AC_50HZ:   disp_.print("AC 50 Hz"); break;
      case WaveMode::AC_400HZ:  disp_.print("AC 400 Hz"); break;
      case WaveMode::AC_1000HZ: disp_.print("AC 1000 Hz"); break;
    }

    // Big voltage display
    disp_.setTextSize(2);
    disp_.setCursor(0, 34);
    disp_.print(ui.cursor_field == 1 ? (ui.editing ? "*" : ">") : " ");
    if (std::fabs(ui.target_v) < 0.9995) {
      disp_.print(ui.target_v * 1000.0, 1);
      disp_.print(" mV");
    } else {
      disp_.print(ui.target_v, 3);
      disp_.print(" V");
    }

    // Footer step + hint
    disp_.setTextSize(1);
    disp_.setCursor(0, 55);
    static constexpr const char* STEP_NAMES[4] = {"1mV", "10mV", "100mV", "1V"};
    disp_.print(ui.cursor_field == 2 ? (ui.editing ? "*" : ">") : " ");
    disp_.print("STEP:");
    disp_.print(STEP_NAMES[ui.step_idx]);
    disp_.print(" Hold=OUT");

    disp_.display();
  }

private:
  Adafruit_SSD1306 disp_;
  bool ok_ = false;
  uint8_t last_ab_ = 0;
  int8_t enc_accum_ = 0;
  bool btn_down_ = false;
  bool long_fired_ = false;
  uint32_t btn_down_ms_ = 0;

  static void handle_rotate(UiState& ui, int dir) {
    static constexpr double STEPS[4] = {0.001, 0.010, 0.100, 1.000};
    if (!ui.editing) {
      ui.cursor_field = (ui.cursor_field + dir + 3) % 3;
      return;
    }
    if (ui.cursor_field == 0) {
      int m = (static_cast<int>(ui.mode) + dir + 4) % 4;
      ui.mode = static_cast<WaveMode>(m);
      if (ui.mode != WaveMode::DC && ui.target_v < 0.003) {
        ui.target_v = std::max(0.003, std::fabs(ui.target_v));
      }
      ui.dirty_signal = true;
    } else if (ui.cursor_field == 1) {
      double nv = ui.target_v + dir * STEPS[ui.step_idx];
      if (ui.mode == WaveMode::DC) {
        if (nv > 10.0) nv = 10.0;
        if (nv < -10.0) nv = -10.0;
      } else {
        if (nv > 10.0) nv = 10.0;
        if (nv < 0.003) nv = 0.003;
      }
      ui.target_v = std::round(nv*1e9)/1e9;
      ui.dirty_signal = true;
    } else {
      ui.step_idx = (ui.step_idx + dir + 4) % 4;
    }
  }
};

} // namespace lv10

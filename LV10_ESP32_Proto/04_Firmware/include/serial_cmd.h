#pragma once
#include "config.h"
#include "dac_math.h"
#include "cal_nvs.h"
#include "relay_ctrl.h"
#include "ui_oled_enc.h"
#include <Arduino.h>
#include <cstring>
#include <cstdlib>

namespace lv10 {

inline void print_status(const UiState& ui, const SafeRelayController& rly) {
  Serial.printf("STATUS out=%s range=%s mode=%d target_V=%.6f fb_ok=%d\n",
                rly.state() == OutputState::ACTIVE ? "ON" :
                (rly.state() == OutputState::FAULT_LOCKOUT ? "FAULT" : "OFF"),
                range_label(rly.current_range()),
                static_cast<int>(ui.mode),
                ui.target_v,
                rly.state() != OutputState::FAULT_LOCKOUT ? 1 : 0);
}

inline void handle_serial_line(char* line, UiState& ui, SafeRelayController& rly,
                               CalTable& cal, CalStorage& storage, bool& need_apply) {
  // Trim trailing whitespace
  size_t len = std::strlen(line);
  while (len > 0 && (line[len - 1] == '\r' || line[len - 1] == '\n' || line[len - 1] == ' ')) {
    line[--len] = '\0';
  }
  if (len == 0) return;

  if (std::strcmp(line, "HELP") == 0) {
    Serial.println("Commands: STATUS | SET DC <V> | SET AC <Vrms> <50|400|1000> | OUT ON | OUT OFF | CAL SHOW | CAL SET <rng 0..2> <mode 0..3> <gain> <off_mV> | CAL SAVE | CAL RESET");
  } else if (std::strcmp(line, "STATUS") == 0) {
    print_status(ui, rly);
  } else if (std::strncmp(line, "SET DC ", 7) == 0) {
    double v = std::strtod(line + 7, nullptr);
    if (v < -10.0 || v > 10.0) {
      Serial.println("ERR DC range is -10.0 .. +10.0 V");
      return;
    }
    ui.mode = WaveMode::DC;
    ui.target_v = v;
    need_apply = true;
    Serial.printf("OK DC %.6f V\n", v);
  } else if (std::strncmp(line, "SET AC ", 7) == 0) {
    char* p2 = nullptr;
    double v = std::strtod(line + 7, &p2);
    long f = p2 ? std::strtol(p2, nullptr, 10) : 50;
    if (v < 0.003 || v > 10.0) {
      Serial.println("ERR AC RMS range is 0.003 .. 10.0 V");
      return;
    }
    WaveMode wm = WaveMode::AC_50HZ;
    if (f == 400) wm = WaveMode::AC_400HZ;
    else if (f == 1000) wm = WaveMode::AC_1000HZ;
    else if (f != 50) {
      Serial.println("ERR freq must be 50, 400, or 1000");
      return;
    }
    ui.mode = wm;
    ui.target_v = v;
    need_apply = true;
    Serial.printf("OK AC %.6f Vrms @ %ld Hz\n", v, f);
  } else if (std::strcmp(line, "OUT ON") == 0) {
    need_apply = true;
    if (rly.set_output_enable(true)) {
      std::snprintf(ui.status_banner, sizeof(ui.status_banner), "ACTIVE");
      Serial.println("OK OUT ON");
    } else {
      std::snprintf(ui.status_banner, sizeof(ui.status_banner), "NO ARM / FLT");
      Serial.println("ERR OUT ON failed (check J6 ARM_LINK or fault)");
    }
  } else if (std::strcmp(line, "OUT OFF") == 0) {
    rly.set_output_enable(false);
    std::snprintf(ui.status_banner, sizeof(ui.status_banner), "SAFE OFF");
    Serial.println("OK OUT OFF");
  } else if (std::strcmp(line, "CAL SHOW") == 0) {
    for (int r = 0; r < 3; ++r) {
      for (int m = 0; m < 4; ++m) {
        Serial.printf("CAL rng=%d mode=%d gain=%.6f off_mV=%.4f\n",
                      r, m, cal.entries[r][m].gain, cal.entries[r][m].offset_mv);
      }
    }
  } else if (std::strncmp(line, "CAL SET ", 8) == 0) {
    int r = -1, m = -1;
    float g = 1.0f, off = 0.0f;
    if (std::sscanf(line + 8, "%d %d %f %f", &r, &m, &g, &off) == 4 &&
        r >= 0 && r <= 2 && m >= 0 && m <= 3 && g > 0.5f && g < 1.5f) {
      cal.entries[r][m].gain = g;
      cal.entries[r][m].offset_mv = off;
      need_apply = true;
      Serial.printf("OK CAL SET rng=%d mode=%d gain=%.6f off_mV=%.4f\n", r, m, g, off);
    } else {
      Serial.println("ERR CAL SET syntax/range");
    }
  } else if (std::strcmp(line, "CAL SAVE") == 0) {
    Serial.println(storage.save(cal) ? "OK CAL SAVED TO NVS" : "ERR CAL SAVE FAILED");
  } else if (std::strcmp(line, "CAL RESET") == 0) {
    init_default_cal(cal);
    storage.save(cal);
    need_apply = true;
    Serial.println("OK CAL RESET TO UNITY");
  } else {
    Serial.println("ERR unknown cmd (type HELP)");
  }
}

} // namespace lv10

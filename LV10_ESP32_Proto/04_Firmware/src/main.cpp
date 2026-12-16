#include <Arduino.h>
#include <WiFi.h>
#include "config.h"
#include "dac_math.h"
#include "dac_mcp4922.h"
#include "relay_ctrl.h"
#include "cal_nvs.h"
#include "ui_oled_enc.h"
#include "serial_cmd.h"

using namespace lv10;

static DacMcp4922 g_dac;
static EspRelayIo g_rly_io;
static SafeRelayController g_rly(g_rly_io);
static CalTable g_cal;
static CalStorage g_storage;
static OledEncoderUi g_ui_hw;
static UiState g_ui;

static hw_timer_t* g_timer = nullptr;
static volatile bool g_ac_running = false;
static DacPair g_lut_buf[2][SINE_LUT_SIZE];
static volatile uint8_t g_active_buf = 0;
static volatile uint16_t g_lut_len = 800;
static volatile uint16_t g_lut_idx = 0;

static void zero_dac_cb() {
  g_ac_running = false;
  g_dac.write_midscale();
}

static void IRAM_ATTR on_dac_timer() {
  if (!g_ac_running) return;
  uint16_t idx = g_lut_idx;
  uint16_t len = g_lut_len;
  const DacPair& p = g_lut_buf[g_active_buf][idx];
  g_dac.write_pair(p.code_a, p.code_b);
  idx++;
  if (idx >= len) idx = 0;
  g_lut_idx = idx;
}

static void apply_signal() {
  RangeId target_rng = select_auto_range(g_ui.target_v);
  bool was_active = (g_rly.state() == OutputState::ACTIVE);

  if (target_rng != g_rly.current_range()) {
    g_ac_running = false;
    g_rly.switch_range_safely(target_rng);
  }

  if (g_ui.mode == WaveMode::DC) {
    g_ac_running = false;
    DacPair dc = compute_dc_codes(g_ui.target_v, target_rng, g_cal);
    g_dac.write_pair(dc.code_a, dc.code_b);
  } else {
    uint8_t next_buf = 1u - g_active_buf;
    uint16_t period_n = 800;
    build_ac_lut(std::fabs(g_ui.target_v), g_ui.mode, target_rng, g_cal, g_lut_buf[next_buf], period_n);
    g_ac_running = false;
    g_lut_len = period_n;
    g_lut_idx = 0;
    g_active_buf = next_buf;
    g_ac_running = true;
  }

  if (was_active) {
    if (!g_rly.set_output_enable(true)) {
      std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "NO ARM / FLT");
    } else {
      std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "ACTIVE");
    }
  }
}

void setup() {
  // Keep RF off to minimize analog noise floor on 3 mV range
  WiFi.mode(WIFI_OFF);
  btStop();

  Serial.begin(115200);
  g_rly_io.zero_cb = zero_dac_cb;
  g_rly_io.begin();
  g_dac.begin();
  g_rly.force_safe_off();

  bool cal_ok = g_storage.load(g_cal);
  g_ui_hw.begin();

  // 40 kHz DAC timer (1 MHz tick, alarm at 25 ticks = 25 us)
  g_timer = timerBegin(0, 80, true);
  timerAttachInterrupt(g_timer, &on_dac_timer, true);
  timerAlarmWrite(g_timer, 1000000 / SAMPLE_RATE_HZ, true);
  timerAlarmEnable(g_timer);

  apply_signal();
  std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "%s", cal_ok ? "SAFE OFF" : "DEF CAL");
  g_ui_hw.render(g_ui, g_rly.state(), g_rly.current_range());
  Serial.println("LV10_ESP32_Proto Ready (Output SAFE OFF). Type HELP.");
}

void loop() {
  static char rx_buf[128];
  static size_t rx_len = 0;
  static uint32_t last_oled_ms = 0;
  bool need_apply = false;

  g_ui_hw.poll(g_ui);
  if (g_ui.dirty_signal) {
    g_ui.dirty_signal = false;
    need_apply = true;
  }
  if (g_ui.toggle_output_req) {
    g_ui.toggle_output_req = false;
    if (g_rly.state() == OutputState::ACTIVE) {
      g_rly.set_output_enable(false);
      std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "SAFE OFF");
    } else {
      apply_signal();
      if (g_rly.set_output_enable(true)) {
        std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "ACTIVE");
      } else {
        std::snprintf(g_ui.status_banner, sizeof(g_ui.status_banner), "NO ARM / FLT");
      }
    }
  }

  while (Serial.available() > 0) {
    char ch = static_cast<char>(Serial.read());
    if (ch == '\n' || ch == '\r') {
      if (rx_len > 0) {
        rx_buf[rx_len] = '\0';
        handle_serial_line(rx_buf, g_ui, g_rly, g_cal, g_storage, need_apply);
        rx_len = 0;
      }
    } else if (rx_len + 1 < sizeof(rx_buf)) {
      rx_buf[rx_len++] = ch;
    }
  }

  if (need_apply) {
    apply_signal();
  }

  uint32_t now = millis();
  if (now - last_oled_ms >= 80) {
    last_oled_ms = now;
    g_ui_hw.render(g_ui, g_rly.state(), g_rly.current_range());
  }
}

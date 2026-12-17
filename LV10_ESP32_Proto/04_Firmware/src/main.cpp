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
static DacPair g_lut[SINE_LUT_SIZE];
static volatile uint16_t g_len=0, g_idx=0;
#ifdef ARDUINO_ARCH_ESP32
static portMUX_TYPE g_mux=portMUX_INITIALIZER_UNLOCKED;
#endif

// Only main writes a stopped table. Synchronize against any in-flight SPI frame.
static void run_ac(bool run) {
#ifdef ARDUINO_ARCH_ESP32
  portENTER_CRITICAL(&g_mux);
#endif
  g_ac_running=run;
#ifdef ARDUINO_ARCH_ESP32
  portEXIT_CRITICAL(&g_mux);
#endif
}
static void zero_dac_cb() {
  run_ac(false);
  g_dac.write_midscale();
}

static void IRAM_ATTR on_dac_timer() {
#ifdef ARDUINO_ARCH_ESP32
  portENTER_CRITICAL_ISR(&g_mux);
#endif
  if(g_ac_running) {
    const auto& p=g_lut[g_idx];
    g_dac.write_pair(p.code_a,p.code_b);
    g_idx=(g_idx+1>=g_len)?0:g_idx+1;
  }
#ifdef ARDUINO_ARCH_ESP32
  portEXIT_CRITICAL_ISR(&g_mux);
#endif
}

static void banner(const char* text) {
  std::snprintf(g_ui.status_banner,sizeof(g_ui.status_banner),"%s",text);
}

static bool healthy() {
  if (!g_dac.good() && g_rly.state()!=OutputState::FAULT_LOCKOUT) g_rly.trip();
  if (!g_rly.supervise()) { banner("FAULT"); return false; }
  return true;
}

static bool apply_signal(bool enable) {
  if (!healthy()) return false;
  bool valid=g_ui.target_valid && fits_driver(g_ui.target_v,g_ui.mode,g_cal);
  if (!enable || !valid) {
    if (!g_rly.force_safe_off() || !healthy()) { banner("FAULT"); return false; }
    banner(valid?"OFF":"CHECK SET");
    return !enable;
  }
  RangeId r=select_auto_range(g_ui.target_v);
  if (!g_rly.switch_range_safely(r) || !healthy()) { banner("FAULT"); return false; }
  if (g_ui.mode==WaveMode::DC) {
    auto pair=compute_dc_codes(g_ui.target_v,r,g_cal);
    g_dac.write_pair(pair.code_a,pair.code_b);
  } else {
    uint16_t n=0;
    build_ac_lut(g_ui.target_v,g_ui.mode,r,g_cal,g_lut,n);
    if (!healthy()) return false;
    g_len=n;
    g_idx=0;
    run_ac(true);
  }
  delay(3); // allow DAC and analog filters to settle before K3 closes
  if (!healthy() || !g_rly.set_output_enable(true) || !healthy()) {
    banner("FAULT");
    return false;
  }
  banner("ACTIVE");
  return true;
}

void setup() {
  g_rly_io.begin();
  g_dac.begin();
  g_rly_io.zero_cb=zero_dac_cb;
  g_rly.force_safe_off();
  WiFi.mode(WIFI_OFF);
  btStop();
  Serial.begin(115200);
  bool loaded=g_storage.load(g_cal);
  g_ui_hw.begin();
  g_timer=timerBegin(0,80,true);
  if (g_timer) {
    timerAttachInterrupt(g_timer,&on_dac_timer,true);
    timerAlarmWrite(g_timer,1000000/SAMPLE_RATE_HZ,true);
    timerAlarmEnable(g_timer);
  } else g_rly.trip();
  if (healthy()) banner(loaded?"OFF":"DEF CAL");
  g_ui_hw.render(g_ui,g_rly.state(),g_rly.current_range());
  Serial.println(healthy()?"LV10 v1.1 OFF. Type HELP":"LV10 FAULT");
}

void loop() {
  static char rx[128];
  static size_t len=0;
  static bool bad=false;
  static uint32_t last_display=0;
  healthy();
  g_ui_hw.poll(g_ui);
  if (g_ui.dirty_signal || g_ui.toggle_output_req) {
    bool on=g_rly.state()==OutputState::ACTIVE;
    if (g_ui.dirty_signal) g_ui.target_valid=true;
    apply_signal(g_ui.toggle_output_req?!on:on);
    g_ui.dirty_signal=g_ui.toggle_output_req=false;
  }
  for (int i=0;i<256 && Serial.available()>0;++i) {
    char ch=static_cast<char>(Serial.read());
    if (ch=='\n' || ch=='\r') {
      if (bad) Serial.println("ERR malformed line. OUT inhibited");
      else if (len) {
        rx[len]='\0';
        healthy();
        handle_serial_line(rx,g_ui,g_rly,g_cal,g_storage,apply_signal);
      }
      len=0;
      bad=false;
    } else if (!bad) {
      if ((ch<' ' && ch!='\t') || len>=sizeof(rx)-1) {
        bad=true;
        g_ui.target_valid=false;
        apply_signal(false);
      } else rx[len++]=ch;
    }
  }
  healthy();
  uint32_t now=millis();
  if (now-last_display>=100) {
    last_display=now;
    g_ui_hw.render(g_ui,g_rly.state(),g_rly.current_range());
  }
}

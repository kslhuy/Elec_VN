#include <Arduino.h>
#include <WiFi.h>
#include "config.h"
#include "dac_math.h"
#include "dac_mcp4922.h"
#include "relay_ctrl.h"
#include "cal_nvs.h"
#include "monitor.h"
#include "serial_cmd.h"

using namespace lv10;

// Keep S3 IRAM callbacks outside inline functions to place Xtensa literals first.
#ifdef ARDUINO_ARCH_ESP32
void IRAM_ATTR lv10::Panel::encoderEdge(void* context){
  auto &self=*static_cast<Panel*>(context);
  portENTER_CRITICAL_ISR(&self.encMux);
  uint32_t pins=GPIO.in;
  uint8_t ab=((pins>>PIN_ENC_A)&1)*2+((pins>>PIN_ENC_B)&1);
  uint8_t prev=self.last_ab;
  if((ab^prev)==3)self.accum=0;
  else if(ab!=prev && self.accum>-128 && self.accum<128){
    self.accum+=((ab>>1)^(prev&1))?1:-1;
  }
  self.last_ab=ab;
  portEXIT_CRITICAL_ISR(&self.encMux);
}
#endif

static DacMcp4922 g_dac;
static EspRelayIo g_rly_io;
static SafeRelayController g_rly(g_rly_io);
static CalTable g_cal;
static CalStorage g_storage;
static DcMonitor monitor;
static Panel g_ui_hw;
static UiState g_ui;

static hw_timer_t* g_timer = nullptr;
static volatile bool g_ac_running = false;
static DacPair g_lut[SINE_LUT_SIZE];
static volatile Hertz g_frequency=0;
static volatile uint16_t g_phase=0;
static volatile uint32_t g_frames=0;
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
    const auto& p=g_lut[sine_index(g_phase)];
    g_dac.write_pair(p.code_a,p.code_b);
    g_phase=next_phase(g_phase,g_frequency);
    ++g_frames;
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
  g_ui.clearReadings();
  if(g_ui.field>=REF)g_ui.editing=false;
  bool valid=g_ui.target_valid && fits_driver(g_ui.target_v,g_ui.hz,g_cal);
  if (!enable || !valid) {
    if(enable && !valid)g_ui.target_valid=false;
    if (!g_rly.force_safe_off() || !healthy()) { banner("FAULT"); return false; }
    banner(valid?"OFF":"CHECK SET");
    return !enable;
  }
  RangeId r=select_auto_range(g_ui.target_v);
  if (!g_rly.switch_range_safely(r) || !healthy()) { banner("FAULT"); return false; }
  if (g_ui.hz==DC) {
    auto pair=compute_dc_codes(g_ui.target_v,r,g_cal);
    g_dac.write_pair(pair.code_a,pair.code_b);
  } else {
    build_ac_lut(g_ui.target_v,g_ui.hz,r,g_cal,g_lut);
    if (!healthy()) return false;
    g_frequency=g_ui.hz;
    g_phase=0;
    g_frames=0;
    run_ac(true);
  }
  delay(3); // allow DAC and analog filters to settle before K3 closes
#ifdef ARDUINO_ARCH_ESP32
  // Do not close K3 if the S3 timer interrupt was not installed.
  if (g_ac_running && g_frames<20) g_rly.trip();
#endif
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
#ifdef ARDUINO_ARCH_ESP32
  Serial.begin(115200,SERIAL_8N1,UART_RX,UART_TX);
#else
  Serial.begin(115200);
#endif
  bool loaded=g_storage.load(g_cal);
  if(!g_ui_hw.begin())g_rly.trip();
  monitor.begin();
  g_timer=timerBegin(0,80,true);
  if (g_timer) {
#ifdef ARDUINO_ARCH_ESP32
    timerAttachInterruptFlag(g_timer,&on_dac_timer,false,ESP_INTR_FLAG_IRAM | ESP_INTR_FLAG_LEVEL2);
#else
    timerAttachInterrupt(g_timer,&on_dac_timer,false);
#endif
    timerAlarmWrite(g_timer,1000000/SAMPLE_RATE_HZ,true);
    timerAlarmEnable(g_timer);
  } else g_rly.trip();
  if (healthy()) banner(loaded?"OFF":"DEF CAL");
  g_ui_hw.render(g_ui,g_rly.state(),g_rly.current_range());
  Serial.println(healthy()?"LV10 S3 OFF. Type HELP":"LV10 FAULT");
}

void loop() {
  static char rx[128];
  static size_t len=0;
  static bool bad=false;
  static uint32_t last_display=0;
  healthy();
  g_ui_hw.poll(g_ui,g_rly.state()==OutputState::ACTIVE);
  if (g_ui.dirty_signal || g_ui.toggle_output_req) {
    bool on=g_rly.state()==OutputState::ACTIVE;
    if (g_ui.dirty_signal) g_ui.target_valid=fits_driver(g_ui.target_v,g_ui.hz,g_cal);
    // Local edits never re-close K3 without a fresh hold.
    if (on || g_ui.toggle_output_req)apply_signal(g_ui.toggle_output_req && !on);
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
  monitor.poll(g_ui,g_rly.state()==OutputState::ACTIVE,g_cal.monitor);
  uint32_t now=millis();
#ifdef ARDUINO_ARCH_ESP32
  static uint32_t previous=0,heartbeat=0;
  uint32_t frames=g_frames;
  if(!g_ac_running || frames!=previous){previous=frames;heartbeat=now;}
  else if(now-heartbeat>5){g_rly.trip();healthy();}
#endif
  if (now-last_display>=100) {
    last_display=now;
    g_ui_hw.render(g_ui,g_rly.state(),g_rly.current_range());
  }
}

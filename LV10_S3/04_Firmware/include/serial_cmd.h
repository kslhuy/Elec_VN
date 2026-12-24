#pragma once
#include "panel.h"
#include "relay_ctrl.h"
#include "cal_nvs.h"
#include <Arduino.h>
#include <cstring>
#include <cstdlib>
#include <cerrno>

namespace lv10 {
inline bool parse_number(const char* s,double& v) {
  char* end=nullptr;
  errno=0;
  v=std::strtod(s,&end);
  return end!=s && *end=='\0' && errno==0 && std::isfinite(v);
}

inline bool parse_unsigned(const char* s, int& v) {
  v=0;
  if(!*s || std::strlen(s)>4)return false;
  while(*s){
    if(*s<'0' || *s>'9')return false;
    v=v*10+(*s++-'0');
  }
  return true;
}

// Consume one line synchronously. Only apply() can take K3 from open to closed.
inline void handle_serial_line(char* line, UiState& ui, SafeRelayController& relay,
                               CalTable& cal, CalStorage& storage, bool (*apply)(bool)) {
  const char* t[7]={};
  int n=0;
  for (char* word=std::strtok(line," \t"); word && n<7; word=std::strtok(nullptr," \t")) t[n++]=word;
  if (!n) return;
  auto is=[&](int i,const char* w){return i<n && std::strcmp(t[i],w)==0;};
  bool active=relay.state()==OutputState::ACTIVE;
  if (n==1 && is(0,"HELP")) {
    Serial.println("STATUS | SET DC <V> | SET AC <Vrms> <10..2000 Hz> | CHECK <ref_V> <dut_V> | OUT ON/OFF | CAL SHOW/SET <r> <m> <gain> <mV>/MON <gain> <mV>/SAVE/RESET");
  } else if (n==1 && is(0,"STATUS")) {
    Serial.printf("STATUS out=%s range=%s mode=%s Hz=%u target_V=%.6f fb_n=%d valid=%d\n",
      active?"ON":(relay.state()==OutputState::SAFE_OFF?"OFF":"FAULT"),
      range_label(relay.current_range()),ui.hz==DC?"DC":"AC",unsigned(ui.hz),ui.target_v,
      relay.fb_high()?1:0,ui.target_valid?1:0);
    if(active && std::isfinite(ui.monitor)) Serial.printf("MON_DC_V=%.5f MON_RAW_V=%.6f\n",ui.monitor,ui.monitor_raw);
  } else if (is(0,"CHECK")) {
    double ref=0,dut=0;
    ui.ref=ui.dut=NAN;
    if(!active || n!=3 || !parse_number(t[1],ref) || !parse_number(t[2],dut) ||
       std::fabs(ref)<1e-6 || std::fabs(ref)>12 || std::fabs(dut)>12 ||
       (ui.hz!=DC && (ref<0 || dut<0))){
      Serial.println("ERR CHECK needs active output and external readings");
      return;
    }
    ui.editing=false;ui.ref=ref;ui.dut=dut;
    Serial.printf("REF=%.6f DUT=%.6f ERROR_PCT=%.5f\n",ref,dut,ui.error());
  } else if (is(0,"SET")) {
    double v=0;
    int hz=0;
    bool ok=(is(1,"DC") && n==3) || (is(1,"AC") && n==4 &&
             parse_unsigned(t[3],hz) && hz>=FREQ_MIN && hz<=FREQ_MAX);
    if (!ok || !parse_number(t[2],v) || !fits_driver(v,hz,cal)) {
      ui.target_valid=false;
      apply(false);
      Serial.println("ERR SET syntax, range or headroom. OUT inhibited");
      return;
    }
    ui.hz=hz;
    if(hz)ui.last_hz=hz;
    ui.editing=false;
    ui.target_v=v;
    ui.target_valid=true;
    Serial.println(apply(active)?"OK SET":"ERR SET FAULT");
  } else if (n==2 && is(0,"OUT") && (is(1,"ON")||is(1,"OFF"))) {
    bool on=is(1,"ON");
    if (!apply(on)) Serial.println("ERR OUT inhibited or FAULT");
    else Serial.println(on?"OK OUT ON":"OK OUT OFF");
  } else if (n==2 && is(0,"CAL") && is(1,"SHOW")) {
    for(int r=0;r<3;r++) for(int m=0;m<CAL_COUNT;m++)
      Serial.printf("CAL rng=%d mode=%d Hz=%u gain=%.6f off_mV=%.4f\n",r,m,unsigned(CAL_HZ[m]),cal.entries[r][m].gain,cal.entries[r][m].offset_mv);
    Serial.printf("CAL MON gain=%.6f off_mV=%.4f\n",cal.monitor.gain,cal.monitor.offset_mv);
  } else if (is(0,"CAL")) {
    if (relay.state()!=OutputState::SAFE_OFF) {
      Serial.println("ERR CAL requires OFF");
      return;
    }
    if (n==2 && (is(1,"SAVE")||is(1,"RESET"))) {
      CalTable tmp=cal;
      if (is(1,"RESET")) init_default_cal(tmp);
      if (storage.save(tmp)) { cal=tmp; Serial.println("OK CAL SAVED"); }
      else Serial.println("ERR CAL SAVE FAILED");
      return;
    }
    double g=0,off=0;
    if(n==4 && is(1,"MON") && parse_number(t[2],g) && parse_number(t[3],off) &&
       g>=.95 && g<=1.05 && std::fabs(off)<=150.){
      cal.monitor={float(g),float(off)};
      Serial.println("OK CAL MON RAM");
      return;
    }
    int r=0,m=0;
    if(n==6 && is(1,"SET") && parse_unsigned(t[2],r) && r<3 &&
       parse_unsigned(t[3],m) && m<CAL_COUNT &&
       parse_number(t[4],g) && parse_number(t[5],off) && g>=.95 && g<=1.05 && std::fabs(off)<=50.) {
      CalEntry entry{static_cast<float>(g),static_cast<float>(off)};
      if(valid_trim(r,entry)) {
        cal.entries[r][m]=entry;
        Serial.println("OK CAL SET RAM");
        return;
      }
    }
    Serial.println("ERR CAL syntax/range");
  } else {
    ui.target_valid=false;
    apply(false);
    Serial.println("ERR command. OUT inhibited");
  }
}
} // namespace lv10

#pragma once
#include "ui_oled_enc.h"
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
    Serial.println("STATUS | SET DC <V> | SET AC <Vrms> <50|400|1000> | OUT ON/OFF | CAL SHOW/SET <r> <m> <gain> <mV>/SAVE/RESET");
  } else if (n==1 && is(0,"STATUS")) {
    Serial.printf("STATUS out=%s range=%s mode=%d target_V=%.6f fb_n=%d valid=%d\n",
      active?"ON":(relay.state()==OutputState::SAFE_OFF?"OFF":"FAULT"),
      range_label(relay.current_range()),static_cast<int>(ui.mode),ui.target_v,
      relay.fb_high()?1:0,ui.target_valid?1:0);
  } else if (is(0,"SET")) {
    double v=0;
    WaveMode mode=WaveMode::DC;
    bool ac=is(1,"AC");
    bool ok=(is(1,"DC") && n==3) || (ac && n==4 && (is(3,"50")||is(3,"400")||is(3,"1000")));
    if (ac) mode=is(3,"50")?WaveMode::AC_50HZ:(is(3,"400")?WaveMode::AC_400HZ:WaveMode::AC_1000HZ);
    if (!ok || !parse_number(t[2],v) || !fits_driver(v,mode,cal)) {
      ui.target_valid=false;
      apply(false);
      Serial.println("ERR SET syntax, range or headroom. OUT inhibited");
      return;
    }
    ui.mode=mode;
    ui.target_v=v;
    ui.target_valid=true;
    Serial.println(apply(active)?"OK SET":"ERR SET FAULT");
  } else if (n==2 && is(0,"OUT") && (is(1,"ON")||is(1,"OFF"))) {
    bool on=is(1,"ON");
    if (!apply(on)) Serial.println("ERR OUT inhibited or FAULT");
    else Serial.println(on?"OK OUT ON":"OK OUT OFF");
  } else if (n==2 && is(0,"CAL") && is(1,"SHOW")) {
    for(int r=0;r<3;r++) for(int m=0;m<4;m++)
      Serial.printf("CAL rng=%d mode=%d gain=%.6f off_mV=%.4f\n",r,m,cal.entries[r][m].gain,cal.entries[r][m].offset_mv);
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
    if(n==6 && is(1,"SET") && (is(2,"0")||is(2,"1")||is(2,"2")) &&
       (is(3,"0")||is(3,"1")||is(3,"2")||is(3,"3")) &&
       parse_number(t[4],g) && parse_number(t[5],off) && g>=.95 && g<=1.05 && std::fabs(off)<=50.) {
      int r=t[2][0]-'0', m=t[3][0]-'0';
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

#pragma once
#include <Arduino.h>
#include "dac_math.h"
#include <cstdio>
#include <cstring>
#ifdef ARDUINO_ARCH_ESP32
#include <SPI.h>
#include <soc/gpio_struct.h>
#include <Adafruit_ILI9341.h>
#endif

namespace lv10 {
constexpr double steps[]={.00001,.0001,.001,.01,.1,1.};
constexpr const char* stepNames[]={"10uV","100uV","1mV","10mV","100mV","1V"};
constexpr int marks[]={3,4,5,6,7,8,9,10,15,20,25,30,40,50,60,70,80,90,100,150,200,250,300,400,500,600,700,800,900,1000,1500,2000,2500,3000,4000,5000,6000,7000,8000,9000,10000};
constexpr int hzSteps[]={1,10,100};
enum Field { MODE, FREQ, LEVEL, MARK, STEP, TONE, HZSTEP, REF, DUT, FIELDS };

struct UiState {
  Hertz hz=DC,last_hz=50;
  int hz_step=0;
  double target_v=0, ref=NAN, dut=NAN, monitor=NAN, monitor_raw=NAN;
  int step_idx=2, field=LEVEL;
  bool editing=false, target_valid=true, dirty_signal=false, toggle_output_req=false;
  char status_banner[24]="OFF";

  void clearReadings(){ ref=dut=monitor=monitor_raw=NAN; }
  double error() const {
    return std::isfinite(ref) && std::isfinite(dut) && ref!=0 ? 100.*(dut-ref)/ref : NAN;
  }
  void press(bool active){
    if(field>=REF && !active){editing=false;return;}
    editing=!editing;
    if(editing && field>=REF){
      double &v=field==REF?ref:dut;
      if(!std::isfinite(v))v=target_v; // draft only; operator must confirm
    }
  }
  void rotate(int dir) {
    if (!editing) {field=(field+dir+FIELDS)%FIELDS; return;}
    if (field==HZSTEP) {hz_step=(hz_step+dir+3)%3;return;}
    if (field==STEP) {step_idx=(step_idx+dir+6)%6;return;}
    if (field==REF || field==DUT) {
      double &v=field==REF?ref:dut;
      double next=std::isfinite(v)?v+dir*steps[step_idx]:target_v;
      v=std::max(hz==DC?-12.:0.,std::min(12.,std::round(next*1e6)/1e6));
      return;
    }
    if (field==MODE || field==FREQ || field==TONE) {
      if(field==MODE) hz=(hz==DC)?last_hz:DC;
      else {
        if(field==FREQ){
          int requested=last_hz+dir*hzSteps[hz_step];
          last_hz=std::max(int(FREQ_MIN),std::min(int(FREQ_MAX),requested));
        }else{
          Hertz best=dir>0?FREQ_MAX:FREQ_MIN;
          for(Hertz h:TONES)
            if((int(h)-last_hz)*dir>0 && (int(best)-h)*dir>0)best=h;
          last_hz=best;
        }
        hz=last_hz;
      }
      if(hz!=DC) target_v=std::max(.003,std::fabs(target_v));
    } else if (field==LEVEL) {
      target_v=std::round((target_v+dir*steps[step_idx])*1e6)/1e6;
    } else {
      // Signed sorted list, plus zero on DC. Saturate at either end.
      double best=dir>0?10.:(hz==DC?-10.:.003);
      auto visit=[&](double v){
        if ((v-target_v)*dir>1e-10 && (best-v)*dir>0) best=v;
      };
      if(hz==DC) visit(0);
      for(int m:marks){visit(m/1000.); if(hz==DC)visit(-m/1000.);}
      target_v=best;
    }
    target_v=std::min(10.,std::max(hz==DC?-10.:.003,target_v));
    dirty_signal=true;
    clearReadings();
  }
};

// A stuck key at power-up must be released before a fresh hold can enable K3.
class OutputKey {
  bool ready=false, down=false, used=false, releasing=false;
  uint32_t start=0, released=0;
public:
  bool event(bool pressed,bool active,uint32_t now){
    if (!pressed) {
      if(!releasing){ releasing=true; released=now; }
      if(now-released>=30){ready=true;down=used=false;}
      return false;
    }
    releasing=false;
    if(!ready || used)return false;
    if(!down){down=true; start=now;}
    if(active || now-start>=800){used=true;return true;}
    return false;
  }
};

class Panel {
  OutputKey key;
  volatile uint8_t last_ab=0;
  volatile int accum=0;
  bool raw=false, pressed=false;
  uint32_t changed=0;
#ifdef ARDUINO_ARCH_ESP32
  portMUX_TYPE encMux=portMUX_INITIALIZER_UNLOCKED;
  static void encoderEdge(void* context);
  SPIClass spi{HSPI};
  Adafruit_ILI9341 tft{&spi,TFT_DC,TFT_CS,-1};
  GFXcanvas16 row{320,40};
  char previous[6][48]{};
  uint16_t colors[6]{};
  void draw(int y,const char* text,uint16_t ink,int size) {
    if (!strcmp(previous[y],text) && colors[y]==ink) return;
    snprintf(previous[y],48,"%s",text);
    colors[y]=ink;
    row.fillScreen(y==0?0x1269:0x08e5);
    row.setTextColor(ink);
    row.setTextSize(size);
    row.setCursor(7,(40-8*size)/2);
    row.print(text);
    tft.drawRGBBitmap(0,y*40,row.getBuffer(),320,40);
  }
#endif
public:
  bool begin(){
    pinMode(PIN_ENC_A,INPUT); pinMode(PIN_ENC_B,INPUT);
    pinMode(PIN_ENC_SW,INPUT); pinMode(PIN_OUTPUT_KEY,INPUT);
    last_ab=(digitalRead(PIN_ENC_A)<<1)|digitalRead(PIN_ENC_B);
#ifdef ARDUINO_ARCH_ESP32
    if(!row.getBuffer()) return false;
    attachInterruptArg(PIN_ENC_A,encoderEdge,this,CHANGE);
    attachInterruptArg(PIN_ENC_B,encoderEdge,this,CHANGE);
    spi.begin(TFT_SCK,-1,TFT_MOSI,TFT_CS);
    tft.begin(20000000);
    tft.setRotation(1);
    row.setTextWrap(false);
#endif
    return true;
  }
  void poll(UiState &ui,bool active) {
    uint32_t now=millis();
    if(key.event(digitalRead(PIN_OUTPUT_KEY)==LOW,active,now))ui.toggle_output_req=true;
#ifdef ARDUINO_ARCH_ESP32
    portENTER_CRITICAL(&encMux);
    int detents=accum/4;
    accum-=4*detents;
    portEXIT_CRITICAL(&encMux);
    for(int i=0;i<std::abs(detents);++i)ui.rotate(detents>0?1:-1);
#endif
    bool sw=digitalRead(PIN_ENC_SW)==LOW;
    if(sw!=raw){raw=sw;changed=now;}
    if(now-changed>=25 && pressed!=raw){
      pressed=raw;
      if(pressed)ui.press(active);
    }
  }
  void render(const UiState &u,OutputState state,RangeId rng) {
#ifdef ARDUINO_ARCH_ESP32
    if(!row.getBuffer())return;
    bool on=state==OutputState::ACTIVE, fault=state==OutputState::FAULT_LOCKOUT;
    bool dc=u.hz==DC;
    auto sel=[&](int f){return u.field==f?(u.editing?'*':'>'):' ';};
    char s[48],m[12],a[18],b[18],ad[10]="--",e[14]="--";
    if(dc) strcpy(m,"  --");
    else snprintf(m,sizeof m,"%4u",unsigned(u.hz));
    snprintf(s,sizeof s,"%c%s %c%s Hz  %-4s  %s",sel(MODE),dc?"DC":"AC",sel(FREQ),m,range_label(on?rng:select_auto_range(u.target_v)),on?"ON":"OFF");
    if(fault)snprintf(s,sizeof s,"FAULT   OUTPUT INHIBITED");
    else if(!u.target_valid)snprintf(s,sizeof s,"INVALID SET  OUTPUT OFF");
    draw(0,s,(fault || !u.target_valid)?0xfa28:on?0x57f0:0xffff,2);
    snprintf(s,sizeof s,"%c%+.6f V",sel(LEVEL),u.target_v);
    draw(1,s,u.target_valid?0x67fb:0xfba0,4);
    snprintf(s,sizeof s,"%cMARK   %cSTEP   %-6s",sel(MARK),sel(STEP),stepNames[u.step_idx]);
    draw(2,s,0xff67,2);
    snprintf(s,sizeof s,"%cTONE   %cHzSTEP %dHz",sel(TONE),sel(HZSTEP),hzSteps[u.hz_step]);
    if(fault)snprintf(s,sizeof s,"SAFE  CHECK K3 / ARM");
    draw(3,s,0x9e59,2);
    if(on && std::isfinite(u.ref))snprintf(a,sizeof a,"%+.5f",u.ref);else strcpy(a,"--");
    if(on && std::isfinite(u.dut))snprintf(b,sizeof b,"%+.5f",u.dut);else strcpy(b,"--");
    if(dc && on && std::isfinite(u.monitor))snprintf(ad,sizeof ad,"%+.3f",u.monitor);
    snprintf(s,sizeof s,"%cREF %-9s MON %s",sel(REF),a,ad);
    draw(4,s,0xffff,2);
    if(on && !(u.editing && u.field>=REF) && std::isfinite(u.error()) && std::fabs(u.error())<1000)
      snprintf(e,sizeof e,"%+.3f%%",u.error());
    if(on && u.editing && u.field>=REF) strcpy(e,"PUSH OK");
    snprintf(s,sizeof s,"%cDUT %-9s  %s",sel(DUT),b,e);
    draw(5,s,0xff67,2);
#else
    (void)u;(void)state;(void)rng;
#endif
  }
};
} // namespace lv10

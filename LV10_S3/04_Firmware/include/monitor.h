#pragma once
#include "panel.h"
#include <Wire.h>
namespace lv10 {
// Optional ADS1115. DC only, no control authority over DAC, relays or calibration.
// Two matched 20k/2k/2k networks, a buffered signal and an LO reference.
inline double senseVolts(int16_t raw){
  return std::abs(int(raw))>=32760 ? NAN : raw*21.*1.024/32768.;
}
inline double monitor_corrected(double raw_v, const CalEntry& trim) {
  return valid_monitor(trim) ? (raw_v-trim.offset_mv*.001)/trim.gain : NAN;
}
class DcMonitor {
#ifdef ARDUINO_ARCH_ESP32
  uint32_t last=0;
  bool started=false;
  static constexpr uint8_t addr=0x48;
  bool start(){
    Wire.beginTransmission(addr);
    Wire.write(1); Wire.write(0x86); Wire.write(0x83); // continuous AIN0-AIN1, +/-1.024 V, 128 SPS
    return Wire.endTransmission()==0;
  }
  bool read16(uint8_t reg,uint16_t &data){
    Wire.beginTransmission(addr);Wire.write(reg);
    if(Wire.endTransmission(false)!=0 || Wire.requestFrom(addr,(uint8_t)2)!=(uint8_t)2)return false;
    uint16_t hi=Wire.read();
    data=(hi<<8)|Wire.read();
    return true;
  }
#endif
public:
  void begin(){
#ifdef ARDUINO_ARCH_ESP32
    Wire.begin(PIN_I2C_SDA,PIN_I2C_SCL,100000);
    Wire.setTimeOut(8);
#endif
  }
  void poll(UiState &u,bool active,const CalEntry& trim){
    if(!active || u.hz!=DC){u.monitor=u.monitor_raw=NAN;return;}
#ifdef ARDUINO_ARCH_ESP32
    uint32_t now=millis();
    if(now-last<250)return;
    last=now;
    uint16_t cfg=0,raw=0;
    u.monitor=u.monitor_raw=NAN;
    if(!started){started=start();return;}
    if(!read16(1,cfg) || (cfg&0x7fff)!=0x0683 || !read16(0,raw)){started=false;return;}
    u.monitor_raw=senseVolts(static_cast<int16_t>(raw));
    u.monitor=monitor_corrected(u.monitor_raw,trim);
#else
    (void)trim;
#endif
  }
};
}

#pragma once
#include <cstdio>
#include <cstdint>
#include <string>
#include <cmath>
#include <cstring>
#include <cstdlib>
#include <algorithm>
#include <cstdarg>
#define IRAM_ATTR
#define INPUT 0
#define OUTPUT 1
#define HIGH 1
#define LOW 0
#define WIFI_OFF 0
unsigned int tm=0;
bool pins[49]={},stuck=false,arm=true;
double closed_at=0;
int close_count=0;
int a=2048,b=2048;
double estimate(){
 return (12.*2.5*(10.*a+b)/(11.*4096.)-15.)*(pins[14]?1.:pins[15]?.1:.01);
}
void pinMode(int,int){}
void digitalWrite(int pin,int state){
 if(pin==16||pin==14||pin==15)std::printf("t=%u  GPIO%d=%d  (before command: DAC A=%d B=%d, ideal selected %.6f V)\n",tm,pin,state,a,b,estimate());
 if(pin==16 && state){closed_at=estimate(); ++close_count;}
 pins[pin]=state;
}
int digitalRead(int pin){return pin==17?!(stuck||(arm&&pins[16])):1;}
void delay(unsigned int ms){tm+=ms;}
void delayMicroseconds(int){}
unsigned int millis(){return tm;}
void btStop(){}
struct hw_timer_t{};
hw_timer_t* timerBegin(int,int,bool){static hw_timer_t t;return &t;}
void timerAttachInterrupt(hw_timer_t*,void(*)(),bool){}
void timerAlarmWrite(hw_timer_t*,int,bool){}
void timerAlarmEnable(hw_timer_t*){}
struct {
 std::string rx;
 void begin(int){}
 void println(const char* p){puts(p);}
 int available(){return rx.size();}
 char read(){auto c=rx.front();rx.erase(0,1);return c;}
 template<typename... Ts>void printf(const char* f,Ts... ts){std::printf(f,ts...);}
} Serial;
struct { void mode(int){} } WiFi;

struct Preferences{
 inline static uint8_t data[768]={};
 inline static size_t size=0;
 bool begin(const char*,bool readonly){return !readonly || size>0;}
 void end(){}
 size_t getBytesLength(const char*){return size;}
 size_t getBytes(const char*,void* out,size_t n){if(n!=size)return 0;memcpy(out,data,n);return n;}
 size_t putBytes(const char*,const void* in,size_t n){if(n>sizeof data)return 0;memcpy(data,in,n);size=n;return n;}
};
#define SPI_MODE0 0
#define MSBFIRST 0
struct SPISettings{SPISettings(int,int,int){}};
struct {
 void begin(int,int,int,int){}
 void beginTransaction(SPISettings){}
 void transfer16(unsigned int w){if(w&0x8000)b=w&0xfff;else a=w&0xfff;}
 void endTransaction(){std::printf("t=%u  DAC command A=%d B=%d, ideal selected %.6f V, GPIO16=%d\n",tm,a,b,estimate(),pins[16]);}
} SPI;

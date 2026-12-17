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
#define SSD1306_SWITCHCAPVCC 0
#define SSD1306_WHITE 1
unsigned int tm=0;
bool pins[40]={},stuck=false,arm=true;
double closed_at=0;
int close_count=0;
int a=2048,b=2048;
double estimate(){
 return (12.*2.5*(10.*a+b)/(11.*4096.)-15.)*(pins[26]?1.:pins[27]?.1:.01);
}
void pinMode(int,int){}
void digitalWrite(int pin,int state){
 if(pin==17||pin==26||pin==27)std::printf("t=%u  GPIO%d=%d  (before command: DAC A=%d B=%d, ideal selected %.6f V)\n",tm,pin,state,a,b,estimate());
 if(pin==17 && state){closed_at=estimate(); ++close_count;}
 pins[pin]=state;
}
int digitalRead(int pin){return pin==34?!(stuck||(arm&&pins[17])):1;}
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
struct { void begin(int,int,int){} void beginTransmission(int){} int endTransmission(){return 1;} } Wire;
struct Preferences{
 bool begin(const char*,bool){return false;}
 void end(){}
 size_t getBytesLength(const char*){return 0;}
 size_t getBytes(const char*,void*,size_t){return 0;}
 size_t putBytes(const char*,const void*,size_t n){return n;}
};
struct Adafruit_SSD1306{
 Adafruit_SSD1306(int,int,void*,int){}
 bool begin(int,int,bool,bool){return false;}
 void clearDisplay(){} void setTextColor(int){} void setTextSize(int){} void setCursor(int,int){}
 template<class... Ts>void print(Ts...){}
 void display(){}
};
#define SPI_MODE0 0
#define MSBFIRST 0
struct SPISettings{SPISettings(int,int,int){}};
struct {
 void begin(int,int,int,int){}
 void beginTransaction(SPISettings){}
 void transfer16(unsigned int w){if(w&0x8000)b=w&0xfff;else a=w&0xfff;}
 void endTransaction(){std::printf("t=%u  DAC command A=%d B=%d, ideal selected %.6f V, GPIO17=%d\n",tm,a,b,estimate(),pins[17]);}
} SPI;

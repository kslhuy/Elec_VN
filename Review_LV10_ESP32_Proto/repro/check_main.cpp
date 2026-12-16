#include "../../LV10_ESP32_Proto/04_Firmware/src/main.cpp"
void submit(std::string s){
  std::printf("\n>>> %s",s.c_str());
  Serial.rx=s;
  loop();
  printf("Fault=%d, command at selected range=%.6f V, banner='%s'\n",g_rly.state()==OutputState::FAULT_LOCKOUT,estimate(),g_ui.status_banner);
}
int main(int argc,char**){
  puts("Mock Arduino GPIO, SPI, serial and delay. No relay, analog dynamics, ISR or hardware. Time is accumulated delay(ms).");
  setup();
  submit("SET DC 5\n");
  if(argc==1){
    puts("\n1. Two lines in one serial buffer while output disabled. Previous setpoint +5 V.");
    submit("SET DC 0.003\nOUT ON\n");
  }else{
    submit("OUT ON\n");
    stuck=true;
    puts("\n2. Force feedback LOW even with GPIO14 off (contact did not open or feedback stuck).");
    submit("SET DC 0.030\n");
    submit("OUT OFF\n");
    submit("STATUS\n");
  }
}

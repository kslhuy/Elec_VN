#include <cassert>
#include "../src/main.cpp"
static void submit(const std::string& s) {
  Serial.rx=s;
  do { loop(); } while (!Serial.rx.empty());
}
static void off() { assert(!pins[16] && a==2048 && b==2048 && !g_ac_running); }
static void locked() {
  off();
  assert(g_rly.state()==OutputState::FAULT_LOCKOUT && !strcmp(g_ui.status_banner,"FAULT"));
  int n=close_count;
  submit("OUT OFF\nSET DC 5\nOUT ON\nSTATUS\n");
  assert(close_count==n && g_rly.state()==OutputState::FAULT_LOCKOUT);
  off();
}
int main(int argc,char** argv) {
  assert(argc==2);
  std::string test=argv[1];
  stuck=test=="boot";
  setup();
  off();
  if (stuck) locked();
  else if(test=="arm") {
    arm=false;
    submit("SET AC 0.003 50\nOUT ON\n");
    locked();
  } else if(test=="batch") {
    submit("SET DC 5\n");
    off();
    submit("SET DC 0.003\r\nOUT ON\n");
    assert(close_count==1 && pins[16] && !pins[14] && !pins[15]);
    assert(std::fabs(closed_at-.003)<.000004);
    submit("SET DC -1\n");
    assert(pins[15] && !pins[14] && std::fabs(closed_at+1.)<.00004);
    submit("SET DC -10\n");
    assert(pins[14] && !pins[15] && std::fabs(closed_at+10.)<.0004);
    submit("OUT OFF\n");
    off();
  } else if(test=="stuck") {
    submit("SET DC 5\nOUT ON\n");
    assert(pins[16] && pins[14]);
    stuck=true;
    submit("SET DC 0.030\n");
    assert(pins[14] && !pins[15]);
    locked();
  } else if(test=="ac") {
    submit("SET AC 10 1000\nOUT ON\nCAL RESET\nCAL SET 2 3 1.05 0\n");
    assert(g_cal.entries[2][3].gain==1.0f);
    assert(g_ac_running && g_frequency==1000);
    for(int i=0;i<50;++i) on_dac_timer();
    assert(g_phase==10000 && estimate()>13.9 && pins[16]);
    arm=false;
    loop();
    on_dac_timer();
    locked();
  } else if(test=="parse") {
    for(auto s:{"SET DC nan","SET DC 3abc","SET DC -11","SET AC 1 50.9","SET AC -1 400","SET DC 1e309","SET AC 0.002 50"}) {
      submit(std::string(s)+"\nOUT ON\n");
      off();
    }
    submit("SET DC 5"+std::string(160,' ')+"\nOUT ON\nCAL SET 2 3 nan 0\nCAL SET 2 3 1 inf\n");
    off();
    assert(close_count==0 && validate_cal(g_cal));
    submit("CAL SET 2 3 0.95 0\nSET AC 10 1000\nOUT ON\n");
    assert(g_cal.entries[2][3].gain==.95f && close_count==0);
    off();
    submit("SET DC 0.003\nOUT ON\n");
    assert(close_count==1);
  } else if(test=="ui") {
    g_ui.target_v=.030;
    g_ui.dirty_signal=g_ui.toggle_output_req=true;
    loop();
    assert(pins[16] && std::fabs(closed_at-.030)<.000004);
    g_ui.toggle_output_req=true;
    loop();
    off();
    stuck=true;
    loop();
    locked();
  } else if(test=="panel"){
    UiState manual;manual.field=REF;manual.press(false);
    assert(!manual.editing && std::isnan(manual.ref));
    manual.target_v=3;manual.press(true);manual.rotate(-1);manual.press(true);
    manual.field=DUT;manual.press(true);manual.press(true);
    assert(std::fabs(manual.error()-100*.001/2.999)<1e-8);
    OutputKey key;
    assert(!key.event(true,false,2000));
    key.event(false,false,2100);key.event(false,false,2200);
    assert(!key.event(true,false,2300) && !key.event(true,false,3099));
    assert(key.event(true,false,3100) && !key.event(true,true,3200));
    key.event(false,true,3300);key.event(false,true,3340);
    assert(key.event(true,true,3350));
    UiState u;
    u.editing=true; u.field=MARK; u.rotate(-1);assert(u.target_v==-.003);
    u.field=MODE;u.rotate(1);assert(u.hz==50 && u.target_v==.003);
    u.field=MARK;
    for(int m:marks){assert(u.target_v==m/1000.);u.rotate(1);}
    assert(u.target_v==10.);
    u.field=LEVEL; u.rotate(1);assert(u.target_v==10.);
    assert(senseVolts(0)==0 && senseVolts(-16000)==-10.5 && std::isnan(senseVolts(32767)));
    submit("SET AC 10 45\nOUT ON\nCHECK 2.985 3.0\n");
    assert(g_ac_running && g_frequency==45 && std::fabs(g_ui.error()-.50251256)<1e-6);
    submit("CHECK 0 1\n");assert(std::isnan(g_ui.error()));
    submit("SET DC -10\nCHECK -10 -9.9\n");assert(std::fabs(g_ui.error()+1)<1e-6);
    g_ui.editing=true;g_ui.rotate(1);loop();off();
    assert(std::isnan(g_ui.error()));
    submit("CAL SET 2 4 1.01 0\nCAL SAVE\n");assert(validate_cal(g_cal) && g_cal.entries[2][4].gain==1.01f);
    CalStorage saved;CalTable restored{};
    assert(saved.load(restored) && restored.entries[2][4].gain==1.01f);
    Preferences::data[10]^=1;assert(!saved.load(restored) && restored.entries[2][4].gain==1.f);
    for(auto s:{"SET AC 10.000001 45","SET DC 10.000001","SET DC -10.001","SET AC 1 0","SET AC 1 1","SET AC 1 -1","SET AC 1 9","SET AC 1 2001",
                "SET AC 1 400.5","SET AC 1 +50","SET AC 1 99999999999","SET AC 1 0x10"}){
      submit(std::string(s)+"\nOUT ON\n");off();
    }
  } else if(test=="sweep"){
    for(int hz=FREQ_MIN; hz<=FREQ_MAX; ++hz){
      submit("SET AC 10 "+std::to_string(hz)+"\n");
      assert(g_ui.hz==hz && g_ui.target_valid && !g_ac_running);
      off();
    }
    submit("SET AC 0.030 1234\nOUT ON\n");assert(g_ac_running && g_frequency==1234);
    g_ui.field=FREQ;g_ui.editing=true;g_ui.rotate(1);loop();off();
    assert(g_ui.hz==1235);
    g_ui.field=HZSTEP;g_ui.rotate(-1);assert(g_ui.hz_step==2);
    g_ui.field=FREQ;g_ui.rotate(1);assert(g_ui.hz==1335);
    g_ui.field=TONE;g_ui.rotate(1);assert(g_ui.hz==1500);
    g_ui.rotate(1);g_ui.rotate(1);assert(g_ui.hz==2000);
    g_ui.field=MODE;g_ui.rotate(1);assert(g_ui.hz==DC);
    g_ui.rotate(-1);assert(g_ui.hz==2000);
    g_ui.field=FREQ;for(int i=0;i<30;i++)g_ui.rotate(-1);
    assert(g_ui.hz==10);g_ui.field=TONE;g_ui.rotate(-1);assert(g_ui.hz==10);
    loop();off();
    submit("CAL MON 1.005 -64.5\nCAL MON 0.8 0\nCAL MON 1 151\n");
    assert(std::fabs(monitor_corrected(4.9605,g_cal.monitor)-5)<1e-6);
    assert(std::isnan(monitor_corrected(1,{1.2f,0})));
    submit("CAL SET 1 11 1.04 0\nCAL SET 1 12 0.95 0\nCAL SAVE\n");
    assert(validate_cal(g_cal) && g_cal.entries[1][11].gain==1.04f);
    assert(std::fabs(correction_at(g_cal,1,1750).gain-1.02)<1e-6);
    submit("CAL RESET\nSET AC 10 2000\nOUT ON\n");assert(g_ac_running && g_frequency==2000);
    submit("CAL MON 1.01 25\n");assert(g_cal.monitor.gain==1 && g_cal.monitor.offset_mv==0);
    submit("SET AC 10 2001\nOUT ON\n");off();
  } else return 2;
  std::printf("PASS %s\n",test.c_str());
}

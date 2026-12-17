#include <cassert>
#include "../src/main.cpp"
static void submit(const std::string& s) {
  Serial.rx=s;
  do { loop(); } while (!Serial.rx.empty());
}
static void off() { assert(!pins[17] && a==2048 && b==2048 && !g_ac_running); }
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
    assert(close_count==1 && pins[17] && !pins[26] && !pins[27]);
    assert(std::fabs(closed_at-.003)<.000004);
    submit("SET DC -1\n");
    assert(pins[27] && !pins[26] && std::fabs(closed_at+1.)<.00004);
    submit("SET DC -10\n");
    assert(pins[26] && !pins[27] && std::fabs(closed_at+10.)<.0004);
    submit("OUT OFF\n");
    off();
  } else if(test=="stuck") {
    submit("SET DC 5\nOUT ON\n");
    assert(pins[17] && pins[26]);
    stuck=true;
    submit("SET DC 0.030\n");
    assert(pins[26] && !pins[27]);
    locked();
  } else if(test=="ac") {
    submit("SET AC 10 1000\nOUT ON\nCAL RESET\nCAL SET 2 3 1.05 0\n");
    assert(g_cal.entries[2][3].gain==1.0f);
    assert(g_ac_running && g_len==40);
    for(int i=0;i<50;++i) on_dac_timer();
    assert(g_idx==10 && estimate()>13.9 && pins[17]);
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
    assert(pins[17] && std::fabs(closed_at-.030)<.000004);
    g_ui.toggle_output_req=true;
    loop();
    off();
    stuck=true;
    loop();
    locked();
  } else return 2;
  std::printf("PASS %s\n",test.c_str());
}

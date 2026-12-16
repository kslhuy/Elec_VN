#include "core.h"
/* Board and host test implement the same interface. play(NULL) stops timer and centres DAC. */
static Wave wave;
enum Mode {IDLE, READY, ACTIVE, FAULT};
static enum Mode mode;
static uint32_t last;
static void mute(int fault){
    relay(0); play(NULL); delay_ms(15);
    if(!closed()) select_range(0);
    mode=(fault||closed())?FAULT:IDLE;
}
static const char *state_name(void){
    return mode==ACTIVE?"ACTIVE":mode==READY?"READY":mode==FAULT?"FAULT":"OFF";
}
static void tick(void){
    if((mode==ACTIVE||mode==READY)&&!rails_ok()){mute(1);return;}
    if(mode==ACTIVE&&( !closed() || (uint32_t)(now_ms()-last)>=TIMEOUT_MS))mute(1);
    if((mode==IDLE||mode==READY)&&closed())mute(1);
}
static const char* command(const char*s){
    tick();
    if(same(s,"OFF")){mute(0);return state_name();}
    if(same(s,"STATUS")||same(s,"PING")){last=now_ms();return state_name();}
    if(mode==FAULT)return "FAULT: CHECK THEN OFF";
    if(same(s,"ON")){
        if(mode!=READY||closed()||!rails_ok()){mute(1);return "FAULT: NOT READY";}
        relay(1);delay_ms(15);
        if(!closed()||!rails_ok()){mute(1);return "FAULT: RELAY";}
        play(&wave);mode=ACTIVE;last=now_ms();return "ACTIVE";
    }
    mute(0);
    if(mode==FAULT||!rails_ok()||!parse(&wave,s)){mode=FAULT;return "FAULT: INVALID OR CONTACT";}
    select_range(wave.range);delay_ms(5);
    if(closed()){mute(1);return "FAULT: CONTACT";}
    mode=READY;return "READY";
}

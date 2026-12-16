/* Front panel policy. Host tests use the same button and rail code as the board. */
enum Key { MODE_KEY, STEP_KEY, DOWN_KEY, UP_KEY, OUT_KEY };
static unsigned function, digit=2;
static int magnitude=100000;
static const int increments[]={1,10,100,1000,10000,100000,1000000};
static const int freq[]={0,0,50,400,1000};
static const char *const names[]={"DC +","DC -","AC 50 HZ","AC 400 HZ","AC 1000 HZ"};
static unsigned rail_good(unsigned a,unsigned b){
    /* 12-bit ADC referenced to VDDA. Both dividers use a 10:1 resistor ratio.
       Require ~14.55 to 15.85 V per side at nominal 3.3 V. */
    int negative=40950-11*(int)b;
    return a>=1642 && a<=1788 && negative>=1642*11 && negative<=1788*11;
}
static void adopt(void){
    if(mode!=READY && mode!=ACTIVE)return;
    magnitude=wave.uv<0?-wave.uv:wave.uv;
    function=wave.hz==50?2:wave.hz==400?3:wave.hz==1000?4:wave.uv<0?1:0;
}
static void keypress(enum Key key,int display_ok){
    if(mode==FAULT){ if(key==OUT_KEY)command("OFF"); return; }
    if(key==OUT_KEY && (mode==ACTIVE || mode==READY)){command("OFF");return;}
    if(mode!=IDLE)command("OFF");
    if(mode!=IDLE)return;
    if(key==MODE_KEY)function=(function+1)%5;
    if(key==STEP_KEY)digit=(digit+1)%7;
    if(key==UP_KEY || key==DOWN_KEY){
        magnitude+=(key==UP_KEY?1:-1)*increments[digit];
        if(magnitude<3000)magnitude=3000;
        if(magnitude>10000000)magnitude=10000000;
    }
    if(key!=OUT_KEY || !display_ok)return;
    if(!rails_ok() || closed() || !synth(&wave,function==1?-magnitude:magnitude,freq[function],-1)){
        mute(1);return;
    }
    select_range(wave.range);delay_ms(5);
    mode=READY;command("ON");
}
static int debounced(unsigned keys,uint32_t ms_now){
    /* Require complete release at boot and between keypresses. Reject chords. */
    static uint32_t since;
    static unsigned prev=0xff,armed;
    if(prev!=keys){prev=keys;since=ms_now;return -1;}
    if((uint32_t)(ms_now-since)<35)return -1;
    if(!keys){armed=1;return -1;}
    if(!armed)return -1;
    armed=0;
    for(unsigned i=0;i<5;i++)if(keys==(1u<<i))return (int)i;
    return -1;
}

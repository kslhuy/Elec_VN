#include <stdio.h>
#include <assert.h>
#include <math.h>
#include "core.h"
static int welded,failed,coil,run;
static unsigned range;
static uint32_t t;
static uint32_t now_ms(void){return t;}
static int closed(void){return welded||(!failed&&coil);}
static void relay(int v){coil=v;}
static void select_range(unsigned r){assert(!closed());range=r;}
static void delay_ms(uint32_t d){t+=d;}
static void play(Wave*w){if(w){assert(closed()&&range==w->range);}run=w!=NULL;}
static int power_valid=1;
static int rails_ok(void){return power_valid;}
#include "state.h"
#include "panel.h"
int main(void){
    assert(frame(0)==0x300000&&frame(32768)==0x380000&&frame(65535)==0x3ffff0);
    mute(0);assert(!run&&!coil&&mode==IDLE);
    command("ON");assert(mode==FAULT&&!coil);
    const char *bad[]={"AC 100 5000","AC 50 -5000","AC 0 4000","DC 0","DC 2999","DC -10000001","DC 10000001","DC 3.2","DC +50000","DC 3333 3","DC 3000 5","AC 50 999999999999","DC 5000X","DC","AC 400","BAD"};
    for(unsigned j=0;j<sizeof bad/sizeof *bad;j++){
        command("OFF");command("DC 3000");command("ON");assert(run&&coil);
        command(bad[j]);assert(!coil&&!run&&mode==FAULT);
    }
    command("OFF");command("DC -3000");failed=1;command("ON");assert(mode==FAULT&&!run&&!coil);
    failed=0;command("OFF");command("AC 400 1000000");command("ON");assert(run&&coil);
    command("AC 1000 5000");assert(mode==READY&&!run&&!coil);
    command("ON");failed=1;tick();assert(mode==FAULT&&!run&&!coil);
    failed=0;welded=1;command("OFF");assert(mode==FAULT&&!run&&!coil);
    welded=0;command("OFF");assert(mode==IDLE);
    t=0xfffffff0u;command("AC 50 10000000");command("ON");t+=29000;tick();assert(run);
    command("PING");t+=29999;tick();assert(run);t++;tick();assert(!run&&!coil&&mode==FAULT);
    command("OFF");
    const int hz[]={0,0,50,400,1000},uv[]={3000,10000,30000,100000,300000,1000000,3000000,5000000,10000000};
    int cases=0;
    printf("kind,hz,uV,range,samples,min_code,max_code,dc_codes,fundamental_peak_codes\n");
    for(int j=0;j<5;j++)for(int k=0;k<9;k++){
        int v=uv[k]*(j==1?-1:1);char buf[50];
        if(j<2)snprintf(buf,sizeof buf,"DC %d",v);else snprintf(buf,sizeof buf,"AC %d %d",hz[j],v);
        command(buf);assert(mode==READY&&!coil);command("ON");assert(mode==ACTIVE&&run);
        double avg=0,ampl=0;int mn=65535,mx=0;
        for(unsigned n=0;n<wave.len;n++){
            int val=wave.code[n];if(val<mn)mn=val;if(val>mx)mx=val;
            avg+=val-32768;
            ampl+=2*(val-32768)*sin(6.283185307179586*n/wave.len);
        }
        assert(mn>255&&mx<65280);
        if(j>1)assert(wave.len*wave.hz==FS&&fabs(avg/wave.len)<.01);
        printf("%s,%d,%d,%u,%u,%d,%d,%.10f,%.10f\n",j<2?"DC":"AC",hz[j],v,wave.range,wave.len,mn,mx,avg/wave.len,ampl/wave.len);
        command("OFF");assert(!run&&!coil);cases++;
    }
    for(int j=0;j<5;j++)for(int k=0;k<3;k++){
        int v=(10000*(k==0?1:k==1?10:100))*(j==1?-1:1);
        for(int n=k;n<=k+1;n++)assert(synth(&wave,v,hz[j],n)&&wave.range==(unsigned)n);
    }
    fprintf(stderr,"PASS: %d setpoints + 30 overlap calls, 16 rejected inputs, 3 SPI words, arm/off, break before range change, relay failed open, feedback loss, welded indicator, timeout, ping, tick rollover.\n",cases);
    command("OFF");
    assert(rail_good(1692,2031)&&!rail_good(0,2031)&&!rail_good(1692,3723));
    assert(!rail_good(1810,2031)&&!rail_good(1692,1780));
    assert(debounced(16,20)<0&&debounced(16,80)<0);
    assert(debounced(0,90)<0&&debounced(0,130)<0);
    assert(debounced(16,140)<0&&debounced(16,180)==4&&debounced(16,220)<0);
    keypress(OUT_KEY,0);assert(!coil);
    keypress(OUT_KEY,1);assert(coil&&wave.uv==100000);
    keypress(UP_KEY,1);assert(!coil&&magnitude==100100);
    keypress(MODE_KEY,1);keypress(OUT_KEY,1);assert(wave.uv==-100100&&coil);
    power_valid=0;tick();assert(!coil&&mode==FAULT);
    keypress(OUT_KEY,1);assert(!coil);keypress(OUT_KEY,1);assert(!coil&&mode==FAULT);
    power_valid=1;command("OFF");command("AC 400 30000");adopt();assert(function==3&&magnitude==30000);
    command("OFF");for(int j=0;j<7;j++)keypress(STEP_KEY,1);
    assert(digit==2);magnitude=3000;keypress(DOWN_KEY,1);assert(magnitude==3000);
    magnitude=10000000;keypress(UP_KEY,1);assert(magnitude==10000000);
    fprintf(stderr,"PASS: local controls, inhibit without display, simulated loss of rails, limits and debounce.\n");
    return 0;
}

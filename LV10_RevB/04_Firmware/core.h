#ifndef LV10_CORE
#define LV10_CORE
#include <stdint.h>
#include <stddef.h>
#include "calibration.h"
#include "sine.h"
#define FS 80000u
#define MAXN 1600u
#define TIMEOUT_MS 30000u
typedef struct { int uv,hz; unsigned range,len; uint16_t code[MAXN]; } Wave;
static const double ratio[4]={10.0/10099.9,100.9/10099.9,1009.9/10099.9,1.0};
static const double peak[4]={1.0,1.4142370601162575,1.4157168107477347,1.4235887604449624};
static int synth(Wave *w,int uv,int hz,int forced){
    int fi=hz==0?0:hz==50?1:hz==400?2:hz==1000?3:-1;
    if(fi<0||uv>10000000||uv< -10000000||(hz&&uv<0)||forced>3||forced< -1)return 0;
    int a=uv<0?-uv:uv;
    if(a<3000)return 0;
    int r=forced>=0?forced:(a<=10000?0:a<=100000?1:a<=1000000?2:3);
    const int lo[4]={3000,9000,90000,900000},hi[4]={10200,102000,1020000,10000000};
    if(a<lo[r]||a>hi[r])return 0;
    int ppm=trim_ppm[r][fi],bias=trim_counts[r];
    if(ppm>20000||ppm< -20000||bias>512||bias< -512)return 0;
    double amp=uv*(65536.0/30000000.0)*peak[fi]*(1.0+470.1/1000000.0)*(1+ppm/1e6)/ratio[r];
    w->uv=uv;w->hz=hz;w->range=r;w->len=hz?FS/hz:1;
    for(unsigned j=0;j<w->len;j++){
        double v=32768.0+bias+amp*(hz?sintab[j*(MAXN/w->len)]/32767.0:1.0);
        if(v<256||v>65279)return 0;
        w->code[j]=(uint16_t)(v+0.5);
    }
    return 1;
}
static inline uint32_t frame(uint16_t c){return 0x300000u|((uint32_t)c<<4);}
static int same(const char*a,const char*b){while(*a&&*a==*b){a++;b++;}return *a==*b;}
static int number(const char **s,int *value){
    const char*p=*s; int sign=1,v=0;
    if(*p=='-'){sign=-1;p++;}
    if(*p<'0'||*p>'9')return 0;
    while(*p>='0'&&*p<='9'){
        if(v>1000000)return 0;
        v=10*v+*p++-'0';
    }
    *s=p; *value=v*sign;return 1;
}
static int parse(Wave*w,const char*p){
    int f=0,v,r=-1;
    if(p[0]=='D'&&p[1]=='C'&&p[2]==' '){p+=3;}
    else if(p[0]=='A'&&p[1]=='C'&&p[2]==' '){
        p+=3;if(!number(&p,&f)||f<=0||*p!=' ')return 0;p++;
    }else return 0;
    if(!number(&p,&v))return 0;
    if(*p==' '){p++;if(!number(&p,&r)||r<0)return 0;}
    return !*p&&synth(w,v,f,r);
}
#endif

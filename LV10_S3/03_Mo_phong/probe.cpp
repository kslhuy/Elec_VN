// Extract the exact code pairs built by the S3 host firmware into an ngspice stimulus.
#include "../04_Firmware/include/dac_math.h"
#include <cassert>
#include <cstdio>
#include <numeric>
#include <utility>
using namespace lv10;

constexpr int mv_values[]={3,30,100,101,300,1000,1001,3000,10000};
constexpr std::pair<int,int> transients[]={
  {3,45},{1000,50},{300,400},{3000,997},{10000,1000},{3,2000},{1000,2000},{10000,2000}
};
constexpr int fs=SAMPLE_RATE_HZ;
static_assert(fs==40000 && FREQ_MIN==10 && FREQ_MAX==2000);
double sine[fs];
DacPair lut[SINE_LUT_SIZE];

int main(){
  CalTable cal{};
  init_default_cal(cal);
  FILE *dc=std::fopen("dc.csv","w"),*ac=std::fopen("dds.csv","w");
  assert(dc && ac);
  for(int i=0;i<fs;++i)sine[i]=std::sin(2*PI_VALUE*i/fs);
  auto set_dc=[&](int mv){
    double v=mv*.001;
    assert(fits_driver(v,DC,cal));
    auto p=compute_dc_codes(v,select_auto_range(v),cal);
    std::fprintf(dc,"%d,%u,%u\n",mv,p.code_a,p.code_b);
  };
  set_dc(0);
  for(int mv:mv_values){
    set_dc(-mv);set_dc(mv);
    const double vrms=mv*.001;
    const auto r=select_auto_range(vrms);
    for(int hz=FREQ_MIN;hz<=FREQ_MAX;++hz){
      assert(fits_driver(vrms,hz,cal));
      build_ac_lut(vrms,hz,r,cal,lut);
      double re=0,im=0;
      const int n=fs/std::gcd(hz,fs);
      uint16_t phase=0;
      for(int i=0;i<n;++i){
        const auto p=lut[sine_index(phase)];
        assert(p.code_a<=4095 && p.code_b<=4095);
        // Refer B to A through R14/R15 = 0.1. Orthogonal projections
        // over the full DDS repeat period before zero-order hold.
        const double eq=(p.code_a-2048)+.1*(p.code_b-2048);
        re+=eq*sine[phase];
        im+=eq*sine[(phase+fs/4)%fs];
        phase=next_phase(phase,hz);
      }
      assert(phase==0);
      const double z=PI_VALUE*hz/fs;
      const double scale=std::sqrt(2.)/n*(VREF_VOLTS/4096.)*std::sin(z)/z;
      std::fprintf(ac,"%d,%d,%d,%.16g,%.16g\n",mv,hz,int(r),re*scale,im*scale);
      for(auto item:transients) if(mv==item.first && hz==item.second){
        char name[40];
        snprintf(name,sizeof name,"%d_%d.csv",mv,hz);
        auto fp=std::fopen(name,"w");
        assert(fp);
        for(int i=0;i<=(3*fs+hz-1)/hz;++i){
          auto p=lut[sine_index(phase)];
          std::fprintf(fp,"%u,%u\n",p.code_a,p.code_b);
          phase=next_phase(phase,hz);
        }
        std::fclose(fp);
      }
    }
  }
  std::fclose(dc);
  std::fclose(ac);
}

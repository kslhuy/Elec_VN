"""Uncalibrated DC sensitivity study. Independent uniform illustrative tolerances.
Not a production yield model. Ignores noise, aging, TCR and INL. Python 3."""
from pathlib import Path
import random, csv
from statistics import median
d=Path(__file__).parent
rng=random.Random(7921)
def vary(x,lim=0.0005):return x*(1+rng.uniform(-lim,lim))
def pct(a,p):return sorted(a)[int(p*(len(a)-1))]
dc=[r for r in csv.DictReader((d.parent/'05_Kiem_tra'/'Wave.csv').open(encoding='utf-8-sig')) if r['kind']=='DC']
buf=[[] for r in dc]
for m in range(3000):
    ra,rb,rf,rt,rx,ry,rz,ri,ro=map(vary,[10000,15000,30000,9090,909,90.9,10,10000,10000])
    # illustrative reference, DAC offset and op amp offsets for issue screening
    ref=vary(2.5,.0002)
    vo1,vo2=[rng.uniform(-3e-6,3e-6) for _ in range(2)]
    vd=rng.uniform(-.0005,.0005)
    for j,line in enumerate(dc):
        v=int(line['uV'])*1e-6
        dac=int(line['min_code'])*ref/65536+vd
        span=(1+rf/ra+rf/rb)*(dac+vo1)-ref*rf/ra
        ratio=[rz,rz+ry,rz+ry+rx,rz+ry+rx+rt][int(line['range'])]/(rt+rx+ry+rz)
        out=(span*ratio+vo2)*(1+ro/ri)/(1+47.1e-6)
        buf[j].append(abs(100*(out-v)/v))
with (d/'Sensitivity_DC.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['uV','N','median_abs_pct','p95_abs_pct','maximum_abs_pct'])
    for r,b in zip(dc,buf):w.writerow([r['uV'],len(b),median(b),pct(b,.95),max(b)])
print('Illustrative 3 mV DC absolute error, p95 = %.6f%%'%pct(buf[0],.95))

"""Build a candidate from independent external reference readings. Never overwrites production data.
Run on the factory (zero-trim) firmware. Values in microvolts, AC is fundamental RMS.
Use a second independent measurement set for verification and decisions."""
import argparse,csv,math,re
from pathlib import Path
ratio=(10/10099.9,100.9/10099.9,1009.9/10099.9,1.)
def fit(path,serial):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,36}',serial):raise ValueError("Invalid serial")
    vals={}
    with path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            r=int(row['range']);h=int(row['freq_Hz']);u=int(row['set_uV'])
            meas=float(row['measured_uV'])
            if not math.isfinite(meas) or u==0 or abs(meas/u-1)>.03:raise ValueError("Check polarity, scale, loading or offset")
            if (r,h,u) in vals:raise ValueError('Repeated point')
            vals[r,h,u]=meas
    if len(vals)!=20:raise ValueError('Expect 20 points from the supplied template')
    gains=[];bias=[]
    for r,u in enumerate([8000,80000,800000,8000000]):
        vp,vn=vals[r,0,u],vals[r,0,-u]
        slope=(vp-vn)/(2*u)
        bias.append(round(-(vp+vn)*.5*65536/(30e6*ratio[r]*slope)))
        gains.append([round((1/slope-1)*1e6)]+[round((u/vals[r,h,u]-1)*1e6) for h in (50,400,1000)])
    if any(abs(x)>20000 for g in gains for x in g) or any(abs(x)>512 for x in bias):
        raise ValueError('Exceeds firmware guard limits')
    return ('/* Candidate only. Board '+serial+' / LV10 B. Rebuild and verify. */\n'
      +'static const int trim_ppm[4][4]={'+','.join('{'+','.join(map(str,g))+'}' for g in gains)+'};\n'
      +'static const int trim_counts[4]={'+','.join(map(str,bias))+'};\n')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('measurements',type=Path);a.add_argument('serial')
    args=a.parse_args()
    text=fit(args.measurements,args.serial)
    out=args.measurements.with_name('candidate_'+args.serial+'.h')
    with out.open('x',encoding='ascii') as f:f.write(text)
    print('Review candidate, rerun test_host, then validate on hardware:',out)

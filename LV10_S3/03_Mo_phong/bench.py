"""LV10 S3 offline calibration worksheet. Never connects to hardware or writes to NVS."""
from pathlib import Path
import argparse
import csv
import math
import re

ROOT=Path(__file__).resolve().parent
HEADER='Stage Hz Range Set_V DMM_V DC_bias_V MON_RAW_V DUT_V U95_V Load_ohm Temp_C Note'.split()
OUT='Source_uV Source_pct DUT_pct Guard_0p5pct'.split()
FACTORS=(.01,.1,1.)

def anchors():
    config=(ROOT.parent/'04_Firmware/include/config.h').read_text(encoding='utf8')
    spec=re.search(r'CAL_HZ\[\]\s*=\s*\{([^}]+)\}',config).group(1)
    values=tuple(int(x.strip().replace('DC','0'))for x in spec.split(','))
    if values[0]!=0 or len(set(values))!=len(values):raise ValueError('CAL_HZ')
    return values

def select(v):return 0 if abs(v)<=.1 else 1 if abs(v)<=1. else 2

def template():
    pattern=[]
    for hz in sorted(anchors()):
        for scale in FACTORS:
            for level in ([-8,8] if not hz else [3,8]):
                pattern.append(('CAL',hz,scale*level))
    for v in [0,.003,.030,.099,.1,.101,.3,.999,1.,1.001,3.,10.]:
        pattern.append(('TEST',0,v))
        if v:pattern.append(('TEST',0,-v))
    for hz in sorted(set(anchors()[1:])|{20,47,55,120,333,440,799,997,1200,1650,1999}):
        for v in [.003,.03,.1,.101,.3,1.,1.001,3.,10.]:pattern.append(('TEST',hz,v))
    return [dict(zip(HEADER,[stage,hz,select(v),f'{v:.6g}']+['']*8))for stage,hz,v in pattern]

def write(path,fields,rows):
    with Path(path).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def number(x):
    if x is None or not str(x).strip():return None
    v=float(str(x).strip().replace(',','.'))
    if not math.isfinite(v):raise ValueError('NaN/Inf')
    return v

def limits(hz):
    w=2*math.pi*hz
    z=w/80000
    r=1e4*10/11
    x=1-w*w*r*1e4*3.3e-9*1.5e-9
    y=w*(r+1e4)*1.5e-9
    t=w*120000*10e-12
    return z/math.sin(z)*math.sqrt((x*x+y*y)*(1+t*t)/(1+t*t/144))

def recommendation(r,hz,gain,offset):
    if not (.95<=gain<=1.05 and abs(offset)<=.05*FACTORS[r]):
        return 'Recheck outside trim limits'
    # Conservative across the band, including unnamed frequencies.
    if hz and (10*math.sqrt(2)*MAX_PATH+abs(offset)/FACTORS[r])>14.599*gain:
        return 'Recheck full-scale headroom'
    return f'CAL SET {r} {anchors().index(hz)} {gain:.8f} {offset*1000:.6f}'

MAX_PATH=max(limits(f) for f in range(10,2001))

def reduce(rows):
    """Only the two default-calibration points on each anchor are used for a fit."""
    required={(r['Hz'],r['Range'],float(r['Set_V'])) for r in template() if r['Stage']=='CAL'}
    measured={}
    report=[]
    for line,row in enumerate(rows,2):
        try:
            hz=int(row['Hz'])
            r=int(row['Range'])
            v,ref,bias,mon,dut,u,load,temp=[number(row[k]) for k in HEADER[3:11]]
            if row['Stage'] not in ('CAL','TEST') or v is None or abs(v)>10 or r!=select(v):
                raise ValueError('Stage / range / setpoint')
            if hz and (not 10<=hz<=2000 or v<.003 or any(x is not None and x<0 for x in [ref,dut])):
                raise ValueError('AC frequency or RMS sign')
            if u is not None and u<0:raise ValueError('U95')
            if load is not None and load<=0:raise ValueError('Load')
            if row['Stage']=='CAL':
                key=(hz,r,v)
                if key not in required or key in measured:raise ValueError('Duplicate / unsupported CAL point')
                measured[key]=(ref,bias,mon,load)
            verdict='Missing DMM'
            if ref is not None:
                verdict='Check offset' if not v else 'Missing U95'
                if v and u is not None:
                    diff=abs(ref-v)
                    limit=.005*abs(v)
                    verdict='Inside' if diff+u<=limit else ('Outside' if diff-u>limit else 'Overlap')
            vals=[1e6*(ref-v) if ref is not None else None,
                  100*(ref-v)/v if v and ref is not None else None,
                  100*(dut-ref)/ref if ref and dut is not None else None,verdict]
            report.append(dict(row,**dict(zip(OUT,vals))))
        except (ValueError,TypeError,KeyError) as e:
            raise ValueError(f'CSV line {line}: {e}') from e
    fits=[]
    for hz in sorted(anchors()):
        for r,scale in enumerate(FACTORS):
            lo,hi=round((3 if hz else -8)*scale,6),round(8*scale,6)
            p,q=(measured.get((hz,r,v),(None,)*4)for v in (lo,hi))
            a,b=p[0],q[0]
            gain=offset=None
            status='Need both DMM values'
            if a is not None and b is not None:
                if not p[3] or p[3]!=q[3]:
                    status='Check equal load'
                elif hz and (None in (p[1],q[1])):
                    status='Need both DC bias values'
                else:
                    if hz:
                        gain=(lo*a+hi*b)/(lo*lo+hi*hi)
                        offset=(p[1]+q[1])*.5
                    else:
                        gain=(b-a)/(hi-lo)
                        offset=a-gain*lo
                    status=recommendation(r,hz,gain,offset)
                    if hz and max(abs(a/lo-gain),abs(b/hi-gain))>.005:
                        status='Check AC linearity'
            fits.append([r,hz,gain,None if offset is None else offset*1000,status])
            if hz==0 and r==2 and a is not None and b is not None and b-a>14 and p[3] and p[3]==q[3]:
                if p[2] is not None and q[2] is not None:
                    k=(q[2]-p[2])/(b-a)
                    z=p[2]-k*a
                    cmd=f'CAL MON {k:.8f} {z*1000:.6f}' if .95<=k<=1.05 and abs(z)<=.15 else 'Check MON'
                    fits.append(['MON',0,k,z*1000,cmd])
    return report,fits

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--template',type=Path)
    p.add_argument('input',type=Path,nargs='?')
    p.add_argument('output_dir',type=Path,nargs='?')
    args=p.parse_args()
    if args.template:
        write(args.template,HEADER,template())
        return
    if not args.input or not args.output_dir:p.error('input.csv new_output_dir')
    with args.input.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=HEADER:raise ValueError('Keep original header and comma separator')
        result,fits=reduce(reader)
    args.output_dir.mkdir(exist_ok=False)
    write(args.output_dir/'Readings.csv',HEADER+OUT,result)
    fields='Range Hz Gain Offset_mV Review_only'.split()
    write(args.output_dir/'Trim.csv',fields,[dict(zip(fields,o)) for o in fits])
    print('Review only. No commands were sent.')
if __name__=='__main__':main()

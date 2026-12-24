"""Reproduce S3 analog tests on Windows with KiCad 10, Python 3.11, NumPy, Pillow, g++."""
from pathlib import Path
import csv
import math
import itertools
import re
import subprocess
import tempfile
import numpy as np
from spice import run
from plot import make_plot

ROOT=Path(__file__).resolve().parent
NET=(ROOT/'analog.cir').read_text(encoding='ascii')
LOADS=[(1_000_000,100),(10_000_000,100),(100_000,100),(1_000_000,1000)]
RANGES=('div100','div10','x1')
TAPS=('div100','div10','drv')
ATT=(.01,.1,1.)
FS=40000
FREQ=np.arange(10,2001)
MV=(3,30,100,101,300,1000,1001,3000,10000)
TRACES=((3,45),(1000,50),(300,400),(3000,997),(10000,1000),(3,2000),(1000,2000),(10000,2000))

def fmt(v):
    if isinstance(v,(float,np.floating)):return f'{v:.9g}'
    return v

def save(name,header,rows):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        for row in rows:w.writerow([fmt(v) for v in row])

def rng(mv):
    return 0 if abs(mv)<=100 else 1 if abs(mv)<=1000 else 2

def deck(r,load=LOADS[0],src=None,analysis=None,overrides=None):
    spec=dict(Rload=load[0],Cload=f'{load[1]}p')
    spec.update(overrides or {})
    d=NET.replace('Rsel drv sel 0.1',f'Rsel {TAPS[r]} sel {0.1 if r==2 else 0.2}')
    for ref,val in spec.items():
        d,n=re.subn(rf'^({ref} \S+ \S+) \S+$',rf'\g<1> {val}',d,flags=re.M)
        assert n==1,ref
    if src:
        for key,data in zip('ab',src):
            d=d.replace(f'V{key} {key} 0 DC 1.25 AC {1 if key=="a" else 0}',f'V{key} {key} 0 {data}')
    if analysis:d=d.replace('.ac lin 1991 10 2000',analysis)
    return d

def db(v):return 20*np.log10(np.abs(v))

def ac(r,load=LOADS[0],overrides=None):
    # A and B meet at a passive summing node. With R14/R15 fixed, H_B = H_A/10.
    freq,vout=run(deck(r,load=load,overrides=overrides),'frequency','v(out)')
    assert np.allclose(FREQ,freq)
    return vout

def dc(mv,va,vb,load=LOADS[0],overrides=None):
    result,=run(deck(rng(mv),load=load,src=[f'DC {v:.14g}' for v in (va,vb)],
                     analysis='.op',overrides=overrides),'v(out)')
    return result[0]

def probe(tmp):
    # Host-build the firmware's production DAC math. Never synthesize measurement data.
    exe=tmp/'probe.exe'
    subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-O2',
                    str(ROOT/'probe.cpp'),'-o',str(exe)],check=True)
    subprocess.run([exe],cwd=tmp,check=True)
    d=np.loadtxt(tmp/'dds.csv',delimiter=',')
    assert d.shape==(len(MV)*len(FREQ),5)
    d=d.reshape((len(MV),len(FREQ),5))
    assert np.all(d[:,:,0]==np.array(MV)[:,None]) and np.all(d[:,:,1]==FREQ)
    assert np.all(d[:,:,2]==np.array([rng(mv) for mv in MV])[:,None])
    dc_codes=np.loadtxt(tmp/'dc.csv',delimiter=',',dtype=int)
    assert len(dc_codes)==1+len(MV)*2
    return d[:,:,3]+1j*d[:,:,4],dc_codes

def sweep(excitation):
    results={}
    summary=[]
    for load in LOADS:
        H=np.array([ac(r,load) for r in range(3)])
        ratios=np.abs(excitation*H[[rng(mv) for mv in MV]])/(np.array(MV)[:,None]*.001)
        err=(ratios-1)*100
        results[load]=err
        for mv,values in zip(MV,err):
            i=int(np.argmax(abs(values)))
            summary.append([*load,mv,RANGES[rng(mv)],values.min(),values.max(),FREQ[i],values[i],sum(abs(values)>.5)])
    save('Sweep.csv','Hz '+' '.join(f'error_pct_{mv}mV' for mv in MV),
         zip(FREQ,*results[LOADS[0]]))
    save('Loads.csv','load_ohm load_pF set_mVrms range min_pct max_pct max_abs_at_Hz error_there_pct over_0.5pct_count',summary)
    base=results[LOADS[0]]
    # Independent capacitor extremes, no post-trim. NOT a manufacturing yield model.
    corners=[]
    traces=[]
    for tol in (1,5):
        for i in (-1,1):
            for j in (-1,1):
                cap={'C19':f'{3.3*(1+i*tol/100):.6f}n','C20':f'{1.5*(1+j*tol/100):.6f}n'}
                for r in range(3):
                    h=ac(r,overrides=cap)
                    mv=MV[3*r+2]
                    e=(np.abs(excitation[3*r+2]*h)/(mv*.001)-1)*100
                    traces.append(e)
                    idx=int(np.argmax(abs(e)))
                    corners.append([i*tol,j*tol,mv,e[40],e[390],e[990],e[-1],FREQ[idx],e[idx]])
    save('CapCorners.csv','dC19_pct dC20_pct set_mVrms error_50_pct error_400_pct error_1000_pct error_2000_pct max_abs_at_Hz error_there_pct',corners)
    print('Worst nominal error at 1M || 100pF',np.amax(np.abs(base)))
    print('Worst all load cases',max(abs(t[-2]) for t in summary))
    for tol in (1,5):
        print(f'Worst C ±{tol}%:',max(abs(t[-1])for t in corners if abs(t[0])==tol))
    envelope=np.abs(traces).reshape((2,12,-1)).max(axis=1)
    save('CapEnvelope.csv','Hz abs_max_pct_1 abs_max_pct_5',zip(FREQ,*envelope))
    for tol,E in zip((1,5),envelope):
        print('Cap tolerance',tol,'first error exceeding 0.5%',next(iter(FREQ[E>.5]),'none'))
    return base,summary,envelope

def dc_test(dc_codes):
    rows=[]
    for mv,ca,cb in dc_codes:
        va,vb=ca*2.5/4096,cb*2.5/4096
        nominal=dc(mv,va,vb)
        # Independent extremes for the three resistors that determine bipolar zero.
        row=[mv,ca,cb,nominal*1000,(nominal-mv/1000)*1e6]
        for tol in (.0005,.001):
            combos=[dc(mv,va,vb,overrides={'R18':20000*i,'R19':24000*j,'R20':120000*k})
                    for i,j,k in itertools.product((1-tol,1+tol),repeat=3)]
            row.extend([1e6*(min(combos)-mv/1000),1e6*(max(combos)-mv/1000)])
        rows.append(row)
    save('DC.csv','set_mV code_A code_B nominal_mV nominal_error_uV min_0.05pct_uV max_0.05pct_uV min_0.1pct_uV max_0.1pct_uV',rows)
    print('3mV DC:',next(t for t in rows if t[0]==3))

def monitor_test():
    # Ideal HI test points independent of DAC errors. Force OUT, isolate K3.
    points=[-14.2,-10,-1,-.1,-.003,0,.003,.1,1,10,14.2]
    d=deck(2,analysis='.op').replace('Rk3 prot out 0.1','Vpoint out 0 0')
    rows=[]
    combos=np.array(list(itertools.product((.999,1.001),repeat=6)))
    for v in points:
        v0,v1=run(d.replace('Vpoint out 0 0',f'Vpoint out 0 {v}'),'v(a0)','v(a1)')
        # Solve static nodal equations for all 64 independent resistor corners.
        gains=(1./(combos*np.array([20000,20000,2000,2000,2000,2000]))).T
        a,b,c,u,e,g=gains
        q=1./2.4e6
        m=a+c+u+1./3e6+q
        n=b+e+g+1./3e6+q
        x=a*v+c*3.3
        y=e*3.3
        pin0=(x*n+y*q)/(m*n-q*q)
        pin1=(y*m+x*q)/(m*n-q*q)
        assert min(pin0.min(),pin1.min())>0 and max(pin0.max(),pin1.max())<3.3
        estimates=21*(pin0-pin1)
        reported=21*np.rint((v0[0]-v1[0])*32768/1.024)*1.024/32768
        rows.append([v,v0[0],v1[0],reported,estimates.min(),estimates.max()])
    save('Monitor.csv','HI_forced_V AIN0_V AIN1_V raw_nominal_V min_unquantized_V max_unquantized_V',rows)
    print('Monitor zero, simulated:',rows[len(rows)//2])

def pwl(codes):
    v=codes*2.5/4096
    lines=[f'PWL(0 {v[0]:.14g}']
    lines.extend(f'+ {i/FS-1e-8:.12g} {v[i-1]:.14g} {i/FS:.12g} {v[i]:.14g}'for i in range(1,len(v)))
    return '\n'.join(lines)+')'

def transient(tmp,base):
    data=[]
    for mv,f in TRACES:
        codes=np.loadtxt(tmp/f'{mv}_{f}.csv',dtype=int,delimiter=',')
        stop=3/f
        assert len(codes)-1>=stop*FS-1e-7
        step=min(1e-6,1/(f*2000))
        cir=deck(rng(mv),src=[pwl(c) for c in codes.T],analysis=f'.tran {step:.12g} {stop:.12g} 0 {step:.12g}')
        if (mv,f)==(10000,2000):
            (ROOT/'Peak_2kHz.cir').write_text(cir,encoding='ascii')
        t,v,drv=run(cir,'time','v(out)','v(drv)')
        assert t[-1]>=stop-1e-10
        n=max(4096,math.ceil(4e5/f))
        window=2/f+np.arange(n)/(n*f)
        y=np.interp(window,t,v)
        spectrum=np.abs(np.fft.rfft(y))*np.sqrt(2)/n
        thd=100*np.linalg.norm(spectrum[2:10])/spectrum[1]
        err=100*(np.std(y)*1000/mv-1)
        actual=100*(spectrum[1]*1000/mv-1)
        # 997 Hz traces are not coherent with Fs in a single period.
        expected=base[MV.index(mv),f-10]
        if FS%f==0:assert abs(actual-expected)<.005,(mv,f,actual,expected)
        data.append([mv,f,np.std(y),spectrum[1],err,max(abs(y)),max(abs(drv[t>=2/f])),y.mean()*1e6,thd,
                     db(spectrum[FS//f-1]/spectrum[1]) if FS%f==0 else None])
    save('Transient.csv','set_mVrms Hz ac_rms_V fundamental_Vrms error_rms_pct peak_out_V peak_driver_V dc_uV thd_2to9_pct image_fs_minus_f_dBc',data)
    print('10V @ 2kHz:',data[-1])

def main():
    with tempfile.TemporaryDirectory() as tmp:
        excitation,dc_codes=probe(Path(tmp))
        base,summary,envelope=sweep(excitation)
        dc_test(dc_codes)
        monitor_test()
        transient(Path(tmp),base)
        make_plot(FREQ,MV,base,summary,envelope,ROOT/'Response.png')
if __name__=='__main__':main()

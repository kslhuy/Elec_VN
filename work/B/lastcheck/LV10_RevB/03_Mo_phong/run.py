"""Windows x64 Python 3, KiCad 10 ngspice DLL. No external package required.
Reads the host firmware output Wave.csv. Circuit parameters = Rev B nominal.
AC is small-signal at the fundamental, with exact zero-order hold correction.
"""
from pathlib import Path
import math, csv, re, os, ctypes as c, statistics
root=Path(__file__).resolve().parent
ki=Path(os.environ.get('KICAD_ROOT',r'C:\Program Files\KiCad\10.0'))
models=ki/'lib'/'ngspice'
def short(p):
    buf=c.create_unicode_buffer(1024)
    if not c.windll.kernel32.GetShortPathNameW(str(p),buf,len(buf)):raise OSError(str(p))
    return buf.value.replace(chr(92),'/')
ini=root/'init'
ini.mkdir(exist_ok=True)
(ini/'spinit').write_text(''.join('codemodel '+short(f)+'\n' for f in models.glob('*.cm')),encoding='ascii')
os.environ['SPICE_SCRIPTS']=str(ini)
h=os.add_dll_directory(str(ki/'bin'))
dll=c.CDLL(str(ki/'bin'/'ngspice.dll'))
logs=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def log(s,i,u):
    m=s.decode('utf8','replace')
    if 'stderr' in m or 'ngspice-' in m:logs.append(m)
    return 0
class Comp(c.Structure):
    _fields_=[('re',c.c_double),('im',c.c_double)]
class Vec(c.Structure):
    _fields_=[('name',c.c_char_p),('type',c.c_int),('flags',c.c_short),('real',c.POINTER(c.c_double)),('complex',c.POINTER(Comp)),('length',c.c_int)]
dll.ngGet_Vec_Info.restype=c.POINTER(Vec)
dll.ngGet_Vec_Info.argtypes=[c.c_char_p]
dll.ngSpice_Init.argtypes=[c.c_void_p]*7
dll.ngSpice_Command.argtypes=[c.c_char_p]
dll.ngSpice_Circ.argtypes=[c.POINTER(c.c_char_p)]
assert dll.ngSpice_Init(log,None,None,None,None,None,None)==0
def cmd(s):assert dll.ngSpice_Command(s.encode('ascii'))==0,s
def vec(s):
    v=dll.ngGet_Vec_Info(s.encode()).contents
    return list(v.real[:v.length]) if v.real else [complex(a.re,a.im) for a in v.complex[:v.length]]
def load(content):
    rows=[s.encode('ascii') for s in content.strip().splitlines()]+[None]
    assert dll.ngSpice_Circ((c.c_char_p*len(rows))(*rows))==0
def deck(r,src='DC 1.25 AC 1',rl=1e6,cl=100,analysis='.ac dec 100 10 1Meg',off=0):
    tap=['div1k','div100','div10','span'][r]
    return f"""LV10 B / selected range {r} / illustrative linear op amps
* Shared gain-bandwidth model. Does not simulate clipping, noise or device limits.
.subckt OA plus minus out
Ggain 0 pole plus minus 1
Rdom pole 0 1Meg
Cdom pole 0 11.36821n
Ebuf b 0 pole 0 1
Rout b out 1
.ends OA
Vref ref 0 2.5
Vdac dac 0 {src}
R2 dac lp1 1k
R3 lp1 filt 1k
C5 lp1 0 6.8n
C6 filt 0 6.8n
R4 ref sum 10k
R5 sum 0 15k
R6 sum span 30k
XU2 filt sum span OA
R7 span div10 9090
R8 div10 div100 909
R9 div100 div1k 90.9
R10 div1k 0 10
Rmux {tap} sel 130
Cmux sel 0 15p
Voff plus sel {off}
XU4 plus nfb drv OA
R14 nfb 0 10k
R15 nfb drv 10k
R16 drv iso 470
Rrelay iso out 0.1
Rload out 0 {rl}
Cload out 0 {cl}p
.options reltol=1e-7 vntol=1e-10
{analysis}
.end
"""
def save(name,rows):
    with (root/name).open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp);w.writerows(rows)
cmd('set nomoremode')
points=list(csv.DictReader((root.parent/'05_Kiem_tra'/'Wave.csv').open(encoding='utf-8-sig')))
assert len(points)==45
results=[['mode','freq_Hz','target_uV','range','load_ohm','load_pF','model_V','error_percent_of_abs_target','within_0.1pct_model_only']]
for r in range(4):
    (root/f'LV10_R{r}.cir').write_text(deck(r),encoding='ascii')
for row in points:
    f=int(row['hz']);r=int(row['range']);uv=int(row['uV'])
    v=uv*1e-6
    if f:
        z=math.pi*f/80000
        vpk=float(row['fundamental_peak_codes'])*2.5/65536
        src=f"DC 1.25 AC {vpk*math.sin(z)/z}"
        analysis='ac lin 1 %s %s'%(f,f)
    else:
        src='DC '+str(1.25+float(row['dc_codes'])*2.5/65536)
        analysis='op'
    for rl,cl in ((1000000,100),(10000000,100),(1000000,1000)):
        load(deck(r,src,rl,cl,'.'+analysis));cmd(analysis)
        x=vec('v(out)')[0]
        eff=abs(x)/math.sqrt(2) if f else x
        err=100*(eff-v)/abs(v)
        results.append([row['kind'],f,uv,r,rl,cl,'%.11g'%eff,'%.7f'%err,abs(err)<=.1])
        cmd('destroy all');cmd('remcirc')
save('Transfer.csv',results)
loads=[['target_V','equivalent_load_mA_ideal','load_ohm','model_V','drop_percent']]
for ma in (1,5,10):
    rl=10000/ma
    load(deck(3,'DC '+str(1.25+10/12),rl,100,'.op'));cmd('op')
    val=vec('v(out)')[0];loads.append([10,ma,rl,val,(10-val)*10])
    cmd('destroy all');cmd('remcirc')
save('Load.csv',loads)
# Stairs from firmware sine values, 10 V RMS at 1 kHz. Three full periods.
codes=[int(z) for z in re.findall(r'-?\d+',(root.parent/'04_Firmware'/'sine.h').read_text().split('{')[1])]
assert len(codes)==1600
amp=10*65536/30*1.4235887604449624*1.0004701
steps=[int(32768.5+amp*codes[(i%80)*20]/32767)*2.5/65536 for i in range(241)]
s='PWL(0 1.25'
for i in range(1,len(steps)):
    s+='\n+ %.10g %.12g %.10g %.12g'%(i/80000-1e-8,steps[i-1],i/80000,steps[i])
s+=')'
trans=deck(3,s,analysis='.tran 0.5u 3m 0 0.5u')
(root/'Wave_1k.cir').write_text(trans,encoding='ascii')
load(trans);cmd('tran 0.5u 3m 0 0.5u')
arr=list(zip(vec('time'),vec('v(out)')))
arr=[(x,y) for x,y in arr if x>=.002-1e-12]
rms=math.sqrt(sum((y*y+v*v)*(x-t)*.5 for (t,v),(x,y) in zip(arr,arr[1:]))/(arr[-1][0]-arr[0][0]))
save('Period_1k.csv',[('t_s','out_V')]+arr)
errors=[abs(float(a[7])) for a in results[1:]]
assert len(errors)==135 and max(errors)<.1 and abs(rms-10)<.02
assert not [m for m in logs if 'error' in m.lower()],logs[:5]
report=f"""ngspice / LV10 B. Model only. No metrology or hardware acceptance.
Cases: {len(errors)}. Max absolute amplitude error: {max(errors):.7f}%.
Transient 1000 Hz / 10 Vrms: {rms:.7f} Vrms. Peak {max(abs(y) for x,y in arr):.7f} V.
10 V DC load sweep (ideal source setting, no line compensation): {loads[1:]}
"""
print(report);(root/'Run.txt').write_text(report+'\n'.join(dict.fromkeys(logs)),encoding='utf-8')

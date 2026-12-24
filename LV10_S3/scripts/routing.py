from pathlib import Path
import subprocess,tempfile

def route(groups,ids):
    def key(name):
        s=name.lstrip('/')
        if s in ('AIN0','AIN1','BUF_HI','BUF_LO','CLK_SRC','SDI_SRC','LCD_CLK','LCD_DATA','RESET_N'):return -.5
        if 'U3-' in s or 'C19-' in s or s in ('V_FILT','DAC_A','DAC_B'):return 0
        if s=='DAC_SCK':return .5
        if s in ('DAC_CS_N','DAC_MOSI'):return 1
        if s=='DAC_LDAC_N':return 2.5
        if s=='VREF_2V5':return 2
        if s=='+3V3A':return 2
        if s=='SCL':return 2.7
        if s=='SDA':return 2.65
        if s=='+3V3':return 2.8
        if s=='GND':return 3
        if 'U4-' in s or 'U5-' in s or 'Q' in s or s in ('IN_P','IN_N'):return 4
        if s.startswith(('TAP','ATT','V_DRV','OUT_HI','Net-(K')):return 5
        if s in ('+16V5','-16V5'):return 6
        if 'COIL' in s:return 7
        if s=='RLY_OUT_EN':return 6.5
        if s.startswith('RLY'):return 10.5
        if s in ('+3V3','+5V'):return 9
        if s.startswith(('RLY','OUT_FB','ENC','OLED')):return 11
        return 8
    def width(name):
        s=name.lstrip('/')
        if s in ('SCL','SDA','AIN0','AIN1'):return .2
        if s.startswith(('TFT','LCD','CLK','SDI','BOOT','RESET','RXD','TXD','OUT_KEY')):return .25
        if s in ('DEV_VIN','+5V','Net-(D4-K)','Net-(D4-A)','Net-(F2-Pad1)'):return .65
        if s in ('+16V5','-16V5','IN_P','IN_N','EXT_P','EXT_N','RAW_P','RAW_N','+3V3') or 'COIL' in s:return .4
        if s.startswith(('DAC_','ENC_','OLED_','RLY_','OUT_FB')):return .25
        return .3
    allpads=[p for group in groups.values() for p in group]
    lines=[str(len(allpads))]
    for p in allpads:
        lines.append(' '.join(map(str,[p['net_id'],p['wx'],p['wy'],p['w'],p['h'],int(p['tht']),p['ref']+'.'+p['num']])))
    for n in sorted(ids,key=key):
        if len(groups[ids[n]])<2:continue
        logic=n.startswith(('/RLY_','/OUT_FB'))
        lines.append(f'{ids[n]} {width(n)} {int(n=="GND")} {640 if logic else 990} {280 if logic else 185} {2 if n=="/DAC_LDAC_N" else int(logic)}')
    cpp=Path(__file__).with_name('router.cpp')
    exe=cpp.parents[2]/'work'/'s3-router.exe'
    exe.parent.mkdir(exist_ok=True)
    if not exe.exists() or exe.stat().st_mtime<cpp.stat().st_mtime:
        subprocess.run(['g++','-std=c++17','-Wall','-O3',str(cpp),'-o',str(exe)],check=True)
    r=subprocess.run([str(exe)],input='\n'.join(lines)+'\n',capture_output=True,text=True,check=True)
    if r.stderr: raise RuntimeError(r.stderr)
    vias=[];tr=[]
    for line in r.stdout.splitlines():
        typ,n,x,y,*other=line.split()
        a,b=int(x)/8,int(y)/8
        if typ=='V':vias.append((a,b,int(n)))
        else:
            u,v,l,w=other
            narrow=any(52<x<64 and 79.25<y<82.75 for x,y in ((a,b),(int(u)/8,int(v)/8)))
            tr.append((a,b,int(u)/8,int(v)/8,.2 if narrow else float(w),['F.Cu','B.Cu'][int(l)],int(n)))
    # Give the editor a real junction at every branch, including T-joints on diagonals.
    ends={}
    for x,y,u,v,w,l,n in tr:
        ends.setdefault((l,n),set()).update([(x,y),(u,v)])
    split=[]
    for x,y,u,v,w,l,n in tr:
        pts=sorted((a,b) for a,b in ends[l,n] if min(x,u)<=a<=max(x,u) and min(y,v)<=b<=max(y,v)
                   and (a-x)*(v-y)==(b-y)*(u-x))
        for a,b in zip(pts,pts[1:]):split.append((*a,*b,w,l,n))
    return list(dict.fromkeys(split)),vias # a pre-routed escape may also appear in the tree

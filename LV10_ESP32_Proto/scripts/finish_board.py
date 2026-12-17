"""Place reference labels in free space, then persist copper before any export."""
from pathlib import Path
import sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
board=ROOT/'01_KiCad/LV10_ESP32_Proto.kicad_pcb'
bin_dir=Path(r'C:\Program Files\KiCad\10.0\bin')

def legends():
    import pcbnew as k
    b=k.LoadBoard(str(board))
    vec=lambda x,y:k.VECTOR2I(round(x*1e6),round(y*1e6))
    def bounds(box):
        return [v/1e6 for v in [box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()]]
    keep=[]; refs={}
    def free(x,y,w,h):
        if x-w<.55 or x+w>139.45 or y-h<.55 or y+h>89.45:return False
        return not any(x+w>l and x-w<r and y+h>t and y-h<u for l,t,r,u in keep)
    for f in b.GetFootprints():
        boxes=[bounds(o.GetBoundingBox()) for o in [*f.GraphicalItems(),*f.Pads()] if isinstance(o,k.PAD) or o.GetLayer() in [k.F_CrtYd,k.F_SilkS]]
        l,t,r,u=bb=[func(v) for func,v in zip([min,min,max,max],zip(*boxes))]
        keep.append(bb)
        refs[f.GetReference()]=(f,bb)
    def style(o,x,y,a,s):
        o.SetTextSize(vec(s,s))
        o.SetTextThickness(round(s*.16e6))
        o.SetTextAngleDegrees(a)
        o.SetPosition(vec(x,y))
    def note(txt,x,y,s=.85,angle=0):
        o=k.PCB_TEXT(b)
        o.SetLayer(k.F_SilkS)
        o.SetText(txt)
        style(o,x,y,angle,s)
        b.Add(o);keep.append(bounds(o.GetBoundingBox()))
    for t,x,y,s in [
      ('LV10   /   ESP32     REV 1.1',107,6,1.5),
      ('3 mV - 10 V   AC / DC',107,10,1.05),
      ('COMMON GND    |    NO MAINS',107,14,.86),
      ('G   V  CL DA',17.8,2.9,.82),('OLED  3V3',28.8,6,.82),
      ('GND     +5V',44,12.95,.87),('-24    0    +24',73,12.85,.85),
      ('J2 ONLY WITHOUT PS1',100,18,.75),
      ('ARM',126.25,19,1.05),('HI',104,83.5,1.05),('LO',119.1,83.5,1.05),
      ('DEVKIT V1   30P',23.7,57,1.05),('USB',23.7,85.7,1.15),
      ('ANT',23.7,44,1.05),('EN',14.2,47.5,.8),('23',33.3,47.5,.8),
      ('VIN',14.4,83,.78),('3V3',32.8,83,.78),
      ('TP1  GND      TP2  2V5      TP3  LPF',62,83.7,.87),
      ('TP4  DRV      TP5  HI',62,86.25,.87),
      ('10 V RMS MAX',93,84,1.04),('HIGH Z LOAD',93,87,.78)]:
        note(t,x,y,s)
    for msg,y in [('LV10 / REV 1.1     COMMON GND',77),('J6 ARM OFF DURING SETUP',80),('J8 OPEN WITH USB + J1',83)]:
        o=k.PCB_TEXT(b)
        o.SetLayer(k.B_SilkS)
        o.SetText(msg)
        o.SetMirrored(True)
        style(o,75,y,0,1)
        b.Add(o)
    note('VIN LINK',7.4,72,.82,90)
    note('J8 OPEN FOR USB + J1',3,49,.82,90)
    for key in sorted(refs,key=lambda key:(key[0] not in 'UJPK',len(key),key)):
        f,(l,t,r,u)=refs[key]
        cx=(l+r)/2;cy=(t+u)/2
        o=f.Reference()
        s=.85 if key[0] in 'UJPK' else .75
        candidates=[]
        for a in [0,90]:
            style(o,cx,cy,a,s)
            g=bounds(o.GetBoundingBox())
            w=(g[2]-g[0])/2+.19;h=(g[3]-g[1])/2+.19
            for jitter in [0,.45,-.45,.95,-.95,1.45,-1.45,1.95,-1.95]:
                for sep in [.05,.65,1.25,2.1,3.2,4.5,6]:
                    d=abs(jitter)+sep*1.5+(.32 if a else 0)
                    for x,y,c in [(cx+jitter,t-h-sep,d+(1 if a else 0)),(cx+jitter,u+h+sep,d+.15+(1 if a else 0)),
                                  (l-w-sep,cy+jitter,d+(.15 if a else .55)),(r+w+sep,cy+jitter,d+(.15 if a else .55))]:
                        candidates.append((c,x,y,a,w,h))
        for cost,x,y,a,w,h in sorted(candidates):
            if free(x,y,w,h):
                style(o,x,y,a,s)
                keep.append(bounds(o.GetBoundingBox()))
                break
        else:raise ValueError('No room for '+key)
    k.SaveBoard(str(board),b)

def finish():
    subprocess.run([str(bin_dir/'python.exe'),__file__],check=True)
    subprocess.run([str(bin_dir/'kicad-cli.exe'),'pcb','drc',str(board),'--refill-zones','--save-board',
                   '--schematic-parity','--all-track-errors','-o',str(ROOT/'05_Kiem_tra/DRC_fill.rpt')],check=True)
    subprocess.run([str(bin_dir/'kicad-cli.exe'),'pcb','drc',str(board),'--exit-code-violations',
                   '--schematic-parity','--all-track-errors','-o',str(ROOT/'05_Kiem_tra/DRC.rpt')],check=True)
if __name__=='__main__':
    legends()

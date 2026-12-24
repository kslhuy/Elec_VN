"""Run with KiCad Python via release.py. Compare the saved board, XML, CPL, drill and two exports."""
from pathlib import Path
from collections import Counter
import pcbnew as k
import csv,sys,hashlib,zipfile,json,re
import xml.etree.ElementTree as ET
from release import base,name,pcb,tests,fab,gb
import math
if not __debug__:raise RuntimeError('Assertions required')
other=Path(sys.argv[1])
b=k.LoadBoard(str(pcb))
xml=ET.parse(tests/'nets.xml')
comp={c.get('ref'):c for c in xml.findall('./components/comp')}
signals={(n.get('ref'),n.get('pin')):net.get('name') for net in xml.findall('./nets/net') for n in net}
fmap={f.GetReference():f for f in b.GetFootprints()}
assert set(comp)==set(fmap) and len(comp)==144
coords=[]
holes={'PTH':[],'NPTH':[]}
def pos(p):
    z=p.GetPosition()
    return [z.x/1e6,-z.y/1e6]
for ref,f in fmap.items():
    assert comp[ref].findtext('value')==f.GetValue(),ref
    assert comp[ref].findtext('footprint')==f.GetFPID().GetUniStringLibId(),ref
    for p in f.Pads():
        num=p.GetNumber()
        if not num and ref=="U6":continue # paste-only
        net=signals.get((ref,num),'')
        assert net==p.GetNetname() and (net or ref.startswith('H')),(ref,num,net,p.GetNetname())
        x,y=pos(p)
        dim=p.GetDrillSize()
        dx,dy=dim.x/1e6,dim.y/1e6
        if dx:
            if abs(round(p.GetOrientationDegrees()/90))%2:dx,dy=dy,dx
            holes['NPTH' if p.GetAttribute()==k.PAD_ATTRIB_NPTH else 'PTH'].append([x,y,dx,dy])
        coords.append([ref,num,net,x,y,dx,dy])
assert set(signals)=={(ref,p) for ref,p,n,*_ in coords if n}
vias=[]
for v in b.GetTracks():
    if v.Type()==k.PCB_VIA_T:
        d=v.GetDrillValue()/1e6
        assert abs(d-.30)<1e-8
        holes['PTH'].append(pos(v)+[d,d])
        vias.append([*pos(v),v.GetNetname()])
assert len(vias)>0
assert len(holes['NPTH'])==4 and all(x[2:]==[3.2,3.2] for x in holes['NPTH'])
assert all(p[5:]==[1.,1.] for p in coords if p[0].startswith('K'))
for items in ['J1.1 D4.2','J1.2 PS1.2 PS1.5 J2.2 J7.2 C2.1 C4.1 K3.13 R23.1 U2.12',
 'U6.2 U7.2 C31.1 C11.1 J4.1 J4.8 U9.8','J8.1 J8.6 U6.41 U6.40 U6.1 U7.1 J3.1','U7.3 F1.2 J6.1 PS1.1','J6.2 K3.1 D3.1',
 'J2.1 D14.2','J2.3 D15.1','PS1.6 D5.2','PS1.4 D6.1','D5.1 D14.1 L1.1','D6.2 D15.2 L2.1',
 'U4.1 R28.1 R29.2','U5.1 R30.1 R31.2','U4.2 U3.8 C3.1 C23.1 D16.2 R28.2','U4.3 L1.2 D16.1 C1.1',
 'U5.2 L2.2 D17.2 C2.2','U5.3 U3.4 C4.2 C25.2 D17.1 R30.2','U1.1 R13.2 U2.11 U2.13 R18.1 TP2.1',
 'R13.1 FB1.2 U2.1 U2.9 R32.1','R32.2 U2.3 U6.18','U2.5 R36.2','U2.4 R35.2','U2.8 U6.21','R36.1 U6.19','R35.1 U6.20','U2.14 R14.1','U2.10 R15.1',
 'R14.2 R15.2 C19.1 R16.1','R16.2 C20.1 U3.3','U3.1 U3.2 R17.1 C19.2 TP3.1','U3.5 R17.2',
 'U3.6 R18.2 R19.2 R20.1 C21.1','U3.7 R20.2 C21.2 R21.2 K1.8 K1.9 TP4.1',
 'K1.6 K1.11 K2.4 K2.13','K1.4 K1.13 R24.1','K2.6 K2.11 R22.1 R23.2','K2.8 K2.9 R21.1 R22.2',
 'K3.4 J7.1 TP5.1 D11.1','K3.6 R27.1','K3.8 R24.2','K3.9 R26.1 U6.10','U6.9 R9.1','U6.22 R7.1','U6.8 R8.1','U6.27 SW2.1 R34.2','U6.3 SW1.1 R33.2 C33.1']:
    assert len({signals[tuple(t.split('.'))] for t in items.split()})==1,items
cpl=list(csv.DictReader((fab/(name+'_CPL.csv')).open(encoding='utf-8-sig')))
refs={r for r in comp if not r.startswith(('H','TP'))}
assert {r['Ref'] for r in cpl}==refs and len(cpl)==len(refs)
for row in cpl:
    f=fmap[row['Ref']]
    assert row['Val']==f.GetValue() and row['Package']==f.GetFPID().GetLibItemName().c_str()
    assert row['Side']=='top' and pos(f)==[float(row['PosX']),float(row['PosY'])]
    assert not (float(row['Rot'])-f.GetOrientationDegrees())%360
job=json.loads((gb/(name+'-job.gbrjob')).read_text())
spec=job['GeneralSpecs']
assert spec['BoardThickness']==1.6 and spec['LayerNumber']==4 and spec['ProjectId']['Revision']=='2.0'
files=[a['Path'] for a in job['FilesAttributes']]+[name+'-'+kind+'.drl' for kind in holes]
assert len(files)==11 and {Path(f).suffix for f in files}=={'.gbl','.g1','.g2','.gtl','.gto','.gbo','.gbs','.gts','.gm1','.drl'}
assert set(p.name for p in gb.iterdir() if p.suffix not in ['.gbrjob','.pdf'])==set(files)
def nometa(data):
    return [s for s in data.splitlines() if not s.startswith((b'%TF.CreationDate,',b'G04 Created by KiCad',b'; DRILL file KiCad',b'; #@! TF.CreationDate,'))]
for f in files:
    data=(gb/f).read_bytes()
    assert nometa(data)==nometa((other/f).read_bytes()),f
    if f.endswith('drl'):
        assert b'METRIC' in data and data.strip().endswith(b'M30')
    else:
        assert b'%MOMM*%' in data and data.strip().endswith(b'M02*')
    if f.endswith(('.g1','.g2')):
        assert data.count(b'G36*')==data.count(b'G37*') and re.search(rb'%TO.N,GND\*%\s*G36\*',data)
    if f.endswith('gm1'):
        assert re.findall(rb'X(-?\d+)Y(-?\d+)D0[12]\*',data)==[(b'0',b'0'),(b'140000000',b'0'),(b'140000000',b'-90000000'),(b'0',b'-90000000'),(b'0',b'0')]
def fmt(v):return tuple(round(x*1000) for x in v)
for kind,expected in holes.items():
    raw=(gb/(name+'-'+kind+'.drl')).read_text()
    tools={t:float(d) for t,d in re.findall(r'^(T\d+)C([\d.]+)',raw,re.M)}
    found=[]
    for line in raw.splitlines():
        if line in tools:d=tools[line]
        if 'X' not in line:continue
        m=re.fullmatch(r'(G0[01])?X([-\d.]+)Y([-\d.]+)',line)
        assert m,line
        x,y=float(m[2]),float(m[3])
        if m[1]=='G00':x0,y0=x,y
        elif m[1]=='G01':found.append([(x+x0)/2,(y+y0)/2,d+abs(x-x0),d+abs(y-y0)])
        else:found.append([x,y,d,d])
    assert Counter(map(fmt,expected))==Counter(map(fmt,found)),kind
    print(kind,len(found),'CAD coordinates and dimensions OK, um',Counter(fmt(x[2:]) for x in found))
(tests/'pad_map.json').write_text(json.dumps(dict(pads=coords,vias=vias),indent=1))
target=fab/(name+'_Gerber_Drill.zip')
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(files):z.write(gb/f,f)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and sorted(z.namelist())==sorted(files)
    assert all(z.read(f)==(gb/f).read_bytes() for f in files)
print('PASS saved board vs schematic',len(signals),'logical pins',len(coords),'pads,',len(vias),'vias,',len(cpl),'CPL positions')
print('PASS two independent KiCad exports, nine Gerbers + two Excellons, ZIP CRC. SHA256',hashlib.sha256(target.read_bytes()).hexdigest())

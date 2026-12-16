"""Audit KiCad exports, BOM, 3D placements and active firmware. Run after export."""
from parts import *
import math, zipfile, struct, collections, xml.etree.ElementTree as ET
def read(p):return p.read_text(encoding='utf-8-sig')
def load(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def write(path,head,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
def check(ok,label):
    if not ok:raise ValueError(label)
    log.append('PASS   '+label)
log=['LV10 Rev B / digital checks. Physical measurements pending.']
t=ET.parse(QA/'LV10.xml')
comps={c.get('ref'):(c.findtext('value'),c.findtext('footprint')) for c in t.iter('comp')}
wanted={r:(c['val'],c['fp']) for r,c in parts.items()}
check(wanted==comps,f'{len(parts)} references, values and footprints vs XML')
actual={(n.get('ref'),n.get('pin')):('-' if net.get('name').startswith('unconnected-') else net.get('name').lstrip('/')) for net in t.iter('net') for n in net.findall('node')}
pins={(r,k):v for r,c in parts.items() for k,v in c['nets'].items()}
if pins!=actual:print('diff',[(k,v,actual.get(k)) for k,v in pins.items() if actual.get(k)!=v][:12])
check(pins==actual,f'{len(pins)} pin numbers, {len(set(pins.values())-{"-"})} named nets, {list(pins.values()).count("-")} intentional no-connects')
write(DOC/'Pinout.csv',['Ref','Pin','Function','Net','Value'],[[r,k,c['pins'][i],v,c['val']] for r,c in parts.items() for i,(k,v) in enumerate(c['nets'].items())])
check('Errors 0  Warnings 0' in read(QA/'ERC.rpt'),'KiCad 10 ERC')
for rpt in ['Parity.rpt','As_saved.rpt']:
    check(all('Found 0 '+k in read(QA/rpt) for k in ['DRC violations','unconnected pads','Footprint errors']),'KiCad DRC and schematic parity '+rpt)
pos=load(FAB/'LV10_B_All.csv')
population={r for r in parts if not r.startswith(('TP','H'))}
check({r['Ref'] for r in pos}==population and len(population)==len(pos),f'{len(pos)} populated parts')
def kind(r):return 'Hybrid' if r=='J1' else 'THT' if r.startswith(('PS','SW','J','K')) else 'SMD'
def placement(r):
    x,y,*a=parts[r]['xy'];return (round(80+x,4),round(-64-y,4),(a or [0])[0]%360)
for item in pos:
    ref=item['Ref']
    assert placement(ref)==(float(item['PosX']),float(item['PosY']),float(item['Rot'])%360) and item['Side']=='top',ref
for what in ['SMD','Hybrid','THT']:
    group=[list(item.values()) for item in pos if kind(item['Ref'])==what]
    write(FAB/('LV10_B_'+what+'.csv'),list(pos[0]),group)
    log.append('       '+what+' '+str(len(group)))
bom=collections.defaultdict(list)
research=load(Path(__file__).with_name('candidates.csv'))
candidates={r:row['Maker']+' '+row['MPN'] for row in research for r in row['Refs'].split()}
check(set(candidates)=={r for r in population if not parts[r]['mpn']} and len(candidates)==sum(len(row['Refs'].split()) for row in research),'27 passive candidate codes cover all 66 open R/C positions, see Sources.csv')
write(FAB/'Sources.csv',['References','Manufacturer','Candidate MPN','Reference URL'],[[row['Refs'],row['Maker'],row['MPN'],row['Source']] for row in research])
for r in sorted(population):
    c=parts[r]
    mpn=candidates.get(r,c['mpn'])
    if r=='D1':mpn='Diodes Inc 1N4148W-7-F'
    if r=='J4':mpn='Samtec TSW-102-07-G-S'
    bom[c['val'],c['fp'],c['spec'],mpn,kind(r)].append(r)
write(FAB/'BOM.csv',['References','Qty','Value','Footprint','Specification','Candidate MPN or family','Assembly'],[[', '.join(rs),len(rs),v,f,sp,m or 'Select exact MPN to spec before PCBA',k] for (v,f,sp,m,k),rs in bom.items()])
check(all(m for (_,_,_,m,_) in bom) and sum(len(rs) for rs in bom.values())==91,'91 positions have candidate parts. Display, jumper cap and accessories are separate.')
log.append('OPEN   Vendor review of candidate MPN, stock, rotations, height, effective capacitance and mechanical samples.')
# Match top-level OpenCascade placements, not only the model count.
data={int(i):v for i,v in re.findall(r'#(\d+)\s*=\s*(.*?);',(MECH/'LV10_B.step').read_text(encoding='latin1'),flags=re.S)}
def vec(x):return list(map(float,x.split(',(')[1].split(')')[0].split(',')))
def refs(x):return list(map(int,re.findall(r'#(\d+)',x)))
steps={}
for i,v in data.items():
    if not v.startswith('NEXT_ASSEMBLY_USAGE_OCCURRENCE') or refs(v)[0]!=5:continue
    name=v.split("'")[3]
    if name not in population:continue
    assert 'ITEM_DEFINED_TRANSFORMATION' in data[i-2]
    point,_,axis=refs(data[refs(data[i-2])[-1]])
    x,y,_=vec(data[point]);u,w,_=vec(data[axis])
    steps[name]=(round(x,4),round(y,4),round(math.degrees(math.atan2(w,u)),4)%360)
check(steps=={r:placement(r) for r in population},f'{len(steps)} STEP placements match PCB positions and rotations. Y1 uses a package proxy.')
gb=FAB/'Gerber';board=read(CAD/'LV10_B.kicad_pcb')
layers={p.suffix for p in gb.iterdir()}
check({'.gbl','.gtl','.g1','.g2','.gts','.gbs','.gbo','.gto','.gtp','.gm1','.drl'}<=layers,'Four copper layers, masks, outlines, legends, top paste, drill')
def xy(v):return tuple(round(float(a),4) for a in v)
via=[xy(v) for v in re.findall(r'\(via\s+\(at ([\d.]+) ([\d.]+)\)',board)]
plated=read(gb/'LV10_B-PTH.drl')
drills=collections.defaultdict(list)
for row in plated.splitlines():
    if re.fullmatch(r'T\d+',row):tool=row
    if row.startswith('X'):
        pts=[xy(v) for v in re.findall(r'X([\d.]+)Y-([\d.]+)',row)]
        drills[tool].append(tuple(round(sum(a)/len(a),4) for a in zip(*pts)))
check(collections.Counter(via)==collections.Counter(drills['T1']),f'{len(via)} via locations')
pth=[pair for k,ls in drills.items() if k!='T1' for pair in ls]
padlog=Path(__file__).with_name('pads.txt')
expected=[(round(80+float(line[2]),4),round(64+float(line[3]),4)) for line in (l.split() for l in read(padlog).splitlines()) if line[6]=='0' and not line[1].startswith('H')]
check(sorted(pth)==sorted(expected) and plated.count('G85')==4,f'{len(pth)} plated pin / shell locations, including 4 USB-C slots')
npth=[xy(v) for v in re.findall(r'X([\d.]+)Y-([\d.]+)',read(gb/'LV10_B-NPTH.drl'))]
check(sorted(npth)==sorted(placement(r)[:1]+(-placement(r)[1],) for r in parts if r.startswith('H')),'4 non-plated mounting holes')
fw=(FW/'LV10_B.bin').read_bytes()
addr=0;image={}
for row in read(FW/'LV10_B.hex').splitlines():
    record=bytes.fromhex(row[1:]);assert sum(record)%256==0
    if record[3]==4:addr=int.from_bytes(record[4:6],'big')<<16
    if record[3]==0:
        n=addr+int.from_bytes(record[1:3],'big')-0x08000000
        for j,v in enumerate(record[4:-1]):image[n+j]=v
sp,entry=struct.unpack_from('<II',fw)
check(len(fw)==len(image) and all(image.get(i)==v for i,v in enumerate(fw)) and sp==0x20018000 and entry%2==1 and 0x08000000<entry<0x08000000+len(fw),f'{len(fw)} bytes BIN/HEX comparison and vector table')
check(len(load(QA/'Wave.csv'))==45 and 'PASS: local controls' in read(QA/'Host_test.txt'),'45 firmware setpoints plus host policy tests')
rows=load(SIM/'Transfer.csv')
check(len(rows)==135 and all(r['within_0.1pct_model_only']=='True' for r in rows),'135 linear model cases within 0.1%, simulation only')
if not (QA/'Bench_pending.csv').exists():
    write(QA/'Bench_pending.csv',['mode','freq_Hz','target_uV','load_ohm','load_pF','measured_uV','VP_V','VN_V','notes'],[[r[k] for k in ('mode','freq_Hz','target_uV','load_ohm','load_pF')]+['','','',''] for r in rows])
with zipfile.ZipFile(FAB/'LV10_B_Gerber_Drill.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(gb.iterdir()):z.write(f,f.name)
with zipfile.ZipFile(FAB/'LV10_B_Gerber_Drill.zip') as z:check(z.testzip() is None and len(z.namelist())==13,'13 archive entries and CRC')
log+=['OPEN   First power-up, panel, actual waveform and load, transient faults, rail ripple, calibration and case fit.','No hardware qualification. Do not release for production.']
(QA/'Verification.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
print('\n'.join(log))

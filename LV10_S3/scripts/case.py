"""LV10 S3, all units mm. CadQuery 2.6.1. X right, Y back, Z up."""
import argparse
import collections
import struct
import csv
import hashlib
import math
from pathlib import Path

import cadquery as cq
import ezdxf

root = Path(__file__).resolve().parents[1]
out = root / '07_3D' / 'Case'
out.mkdir(exist_ok=True, parents=True)
source = root / '07_3D' / 'LV10_S3.step'
args = argparse.ArgumentParser()
args.add_argument('--blank', action='store_true', help='Fit check using bare rectangular PCB for layout only.')
args.add_argument('--pcb', type=Path, default=source, help='Mechanical KiCad STEP export')
options=args.parse_args()
blank, source = options.blank, options.pcb
if not blank and not source.is_file():
    raise FileNotFoundError(f'Export board STEP from KiCad first: {source}')

W,D,H,T = 210,146,82,3
bx,by,bz = 35,131,16     # PCB upper left in KiCad relative frame, bottom Z=0
sx,sz = 59,41           # display centre
pitch = 80,44           # check real module before cutting
wx,wz = 60,45
px,py,pz = 1.8,2.2,3   # removable panel bottom left, outside face
pw,ph = W-2*px,H-T-pz-.3
mounts = [(x,y) for x in [bx+5,bx+135] for y in [by-5,by-85]]
lid_screws = [(x,y) for x in (8,W-8) for y in (17,D-8)]
tft_holes = [(sx+i*pitch[0]/2,sz+j*pitch[1]/2,3.3,'TFT') for i in (-1,1) for j in (-1,1)]
controls = [(125,46,7.3,'EC11'),(174,57,12.3,'OUTPUT'),(163,24,8.3,'HI'),
            (185,24,8.3,'LO'),(125,16,6.5,'ARM')]
front_holes = tft_holes+controls
jack_x,jack_z = 80,49

def rect(x,y,z,w,d,h,r=0):
    b = cq.Workplane('XY').box(w,d,h,centered=(False,False,False))
    if r:
        b=b.edges('|Z').fillet(r)
    return b.translate((x,y,z))

def post(x,y,z,d,h):
    return cq.Workplane('XY').center(x,y).circle(d/2).extrude(h).translate((0,0,z))

def axis(x,y,z,d,h):
    return cq.Workplane('XZ').center(x,z).circle(d/2).extrude(-h).translate((0,y,0))

# Three flat-printable parts. Insertion channel for front panel is open at the top.
base=rect(0,0,0,W,D,H-T,2).cut(rect(T,8,T,W-2*T,D-T-8,H))
base=base.cut(rect(6,-1,6,W-12,10,H))
base=base.cut(rect(1.5,2,T,W-3,3.4,H))
lid=rect(0,0,H-T,W,D,T,2)
front=rect(px,py,pz,pw,T,ph)
for x,z,d,name in front_holes:
    front=front.cut(axis(x,py-1,z,d,T+2))
front=front.cut(rect(sx-wx/2,py-1,sz-wz/2,wx,T+2,wz))

for x,y in mounts:
    base=base.union(post(x,y,T,8,bz-T)).cut(post(x,y,-1,3.5,bz+2))
for x,y in lid_screws:
    base=base.union(post(x,y,T,11,H-2*T)).cut(post(x,y,H-14,4.1,14))
    lid=lid.cut(post(x,y,H-T-1,3.5,5))

base=base.cut(axis(jack_x,D-5,jack_z,8.3,7))
for i in range(12):
    x=66+i*6
    lid=lid.cut(rect(x,92,H-5,3,32,6,1.45))
    base=base.cut(rect(x,54,-1,3,20,6,1.45))

# Normalize by the PCB substrate, not the extremities of an overhanging module.
if blank:
    pcb=rect(bx,by-90,bz,140,90,1.6)
    for x,y in mounts: pcb=pcb.cut(post(x,y,bz-1,3.2,4))
    source_desc='LAYOUT ONLY: bare 140 x 90 mm board, no electronics'
else:
    pcb=cq.importers.importStep(str(source))
    boxes=[s.BoundingBox() for s in pcb.solids().vals()]
    candidates=[b for b in boxes if abs(b.xlen-140)<.05 and abs(b.ylen-90)<.05 and 1.25<b.zlen<2.1]
    if not candidates: raise ValueError('No 140 x 90 mm substrate in STEP export')
    sub=candidates[0]
    pcb_top=bz+sub.zlen
    pcb=pcb.translate((bx-sub.xmin,by-sub.ymax,bz-sub.zmin))
    source_desc=f'{source.name} SHA256 {hashlib.sha256(source.read_bytes()).hexdigest()}'

if blank: pcb_top=bz+1.6
bb=pcb.val().BoundingBox()
board_pieces=[(s,s.BoundingBox()) for s in pcb.solids().vals()]
def may_intersect(b1,b2):
    return all(min(getattr(b1,a+'max'),getattr(b2,a+'max')) -
               max(getattr(b1,a+'min'),getattr(b2,a+'min'))>1e-5 for a in 'xyz')
def board_interference(shape):
    box=shape.val().BoundingBox()
    return sum(s.intersect(shape.val()).Volume() for s,b in board_pieces if may_intersect(b,box))
def add_pcb(assembly):
    # Group KiCad solids by approximate appearance. Coordinates and boundaries unchanged.
    groups={}
    for solid,b in board_pieces:
        key='Substrate' if b.xlen>139 and b.ylen>89 else (
            'Metal' if min(b.xlen,b.ylen)<.6 or b.zlen<.35 else
            'Shield' if b.xlen>15 and b.ylen>15 else
            'Body' if b.zlen>2 else 'SMD')
        groups.setdefault(key,[]).append(solid)
    colors=dict(Substrate='#197962',Metal='#d3d4cc',Shield='#c0ced0',Body='#262b34',SMD='#594642')
    for label,parts in groups.items():
        assembly.add(cq.Compound.makeCompound(parts),name='PCB_'+label,color=paint(colors[label]))
def paint(color):
    return cq.Color(*(int(color[k:k+2],16)/255 for k in (1,3,5)))
report=[source_desc,
        f'PCB extents XYZ mm: {bb.xmin:.3f}..{bb.xmax:.3f}, {bb.ymin:.3f}..{bb.ymax:.3f}, {bb.zmin:.3f}..{bb.zmax:.3f}',
        f'PCB extents to floor {bb.zmin-T:.3f}, to lid {H-T-bb.zmax:.3f}, to back wall {D-T-bb.ymax:.3f} mm.',
        f'Module extending 6.5 mm left of PCB has {bx-6.5-T:.1f} mm to inner side wall.',
        'Faceplate channel 3.40 mm / plate 3.00 mm. Side clearance 0.30 mm each, top 0.30 mm.',
        'Through-hole test with 3.0 mm cylindrical gauges at PCB supports.']
def overlap(a,b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())
issues=[]
for x,y in mounts:
    gauge=post(x,y,0,3,bz+4)
    v=board_interference(gauge)
    report.append(f'  ({x}, {y}) interference {v:.6f} mm3')
    if v>=.001: issues.append(report[-1])
    nut=post(x,y,pcb_top,6.4,3)
    nut_v=board_interference(nut)
    report.append(f'  Nut envelope D6.4 H3 at ({x}, {y}): {nut_v:.6f} mm3')
    if nut_v>=.001: issues.append(report[-1])

items=[('Tray',base,'#23394c'),('Cover',lid,'#30495c'),('Front',front,'#1a3042'),('PCB',pcb,'#128374')]
# Simplified vendor component envelopes include depth for pins but not wiring.
tft=rect(sx-43,5.5,sz-25,86,12,50)
for x,z,d,_ in tft_holes: tft=tft.cut(axis(x,4,z,d,16))
items.extend([('TFT',tft,'#0e1d28'),('LCD',rect(sx-28.8,2.5,sz-21.6,57.6,3,43.2),'#07333d'),
              ('EC11',rect(117,5.4,38,16,15,16),'#82959f'),
              ('EncoderShaft',axis(125,-1,46,6,6.4),'#b9c6d1'),
              ('Dial',axis(125,-17,46,30,16).edges().fillet(1),'#aebcc6'),
              ('DialIndex',rect(124.4,-17.2,53,1.2,.2,5),'#0a4656'),
              ('Output',axis(174,-2,57,16,4.2).edges().fillet(.6),'#b1bcc6'),
              ('OutputKey',axis(174,-3.5,57,12,1.5),'#15ceac'),
              ('OutputBody',axis(174,5.4,57,16,25),'#3b4d57'),
              ('Arm',axis(125,5.4,16,15,23),'#566676'),
              ('ArmNut',axis(125,-1,16,9,3.2),'#bbc9cd'),
              ('Lever',axis(125,-12,16,4,11),'#e1ebef'),
              ('Power',axis(jack_x,D-23,jack_z,15,19.9),'#3d4850'),
              ('PowerNut',axis(jack_x,D,jack_z,13,2).cut(axis(jack_x,D-1,jack_z,5.5,4)),'#b6c5ce')])
for x,c,name in [(163,'#e85544','HI'),(185,'#101a26','LO')]:
    items.extend([(name,axis(x,-10,24,13,12.2).cut(axis(x,-11,24,4.1,15)),c),
                  (name+'Body',axis(x,5.4,24,13,23),'#b2a886')])
for i,(x,z,d,_) in enumerate(tft_holes):
    screw=axis(x,.5,z,5.5,1.7).union(axis(x,2.2,z,3,16))
    items.append((f'ScreenScrew{i}',screw,'#a1b6be'))
# Mounting parts are envelope references only. Do not print the assembly.
asm=cq.Assembly(name='LV10_S3_Enclosure')
pair_count=0
report.append('Narrow-phase boolean checks after axis-aligned bounding-box filtering:')
for i,(name,part,color) in enumerate(items):
    if name!='PCB':
        assert part.val().isValid() and part.solids().size()==1,name
    if name=='PCB': add_pcb(asm)
    else: asm.add(part,name=name,color=paint(color))
    b1=bb if name=='PCB' else part.val().BoundingBox()
    for n2,p2,c2 in items[:i]:
        pair_count+=1
        b2=bb if n2=='PCB' else p2.val().BoundingBox()
        if may_intersect(b1,b2):
            if name=='PCB': v=board_interference(p2)
            elif n2=='PCB': v=board_interference(part)
            else: v=overlap(part,p2)
            report.append(f'  {name} / {n2}: {v:.6f} mm3')
            if v>=.001: issues.append(report[-1])
if issues:
    raise ValueError('Clearance failed, mm3: '+' / '.join(issues))
report.extend([f'{pair_count} assembly pairs checked. No rigid intersection above 0.001 mm3.',
              'Excluded: tolerances, wires and strain relief, actual vendor dimensions, nuts, threads, insertion path, thermal behavior and RF performance.'])
if blank:
    report.append('NOT A POPULATED BOARD FIT TEST. Regenerate without --blank before release.')
print(*report,sep='\n',flush=True)

for name,part in [('Tray',base),('Cover',lid.translate((0,0,T-H))),
                  ('Front',front.translate((-px,-py,-pz)).rotate((0,0,0),(1,0,0),90).translate((0,ph,0)))]:
    assert abs(part.val().BoundingBox().zmin)<1e-4
    cq.exporters.export(part,str(out/(name+'.stl')),tolerance=.04,angularTolerance=.1)
    cq.exporters.export(part,str(out/(name+'.step')))
    # A closed, oriented mesh has exactly two oppositely directed occurrences of each edge.
    raw=(out/(name+'.stl')).read_bytes()
    count=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+50*count
    edges=collections.Counter()
    for tri in struct.iter_unpack('<12fH',raw[84:]):
        points=[tri[i:i+3] for i in (3,6,9)]
        edges.update(zip(points,points[1:]+points[:1]))
    assert all(a!=b and n==1 and edges[(b,a)]==1 for (a,b),n in edges.items()),name
    report.append(f'{name}.stl: {count} triangles, all {len(edges)//2} edges paired with opposite orientation.')
asm.export(str(out/'LV10_S3_Case.step'))
asm.export(str(out/'LV10_S3_Case.glb'),tolerance=.08,angularTolerance=.18)
(out/'Fit.txt').write_text('\n'.join(report)+'\n',encoding='utf-8')

# Flat front panel for cutting, viewed from outside. DXF only has cut lines.
doc=ezdxf.new('R2010')
doc.units=ezdxf.units.MM
ms=doc.modelspace()
for x,z,w,h in [(0,0,pw,ph),(sx-px-wx/2,sz-pz-wz/2,wx,wz)]:
    ms.add_lwpolyline([(x,z),(x+w,z),(x+w,z+h),(x,z+h)],close=True)
for x,z,d,_ in front_holes:
    ms.add_circle((x-px,z-pz),d/2)
doc.saveas(out/'Front.dxf')
assert not ezdxf.readfile(out/'Front.dxf').audit().has_errors
with (out/'Drill.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Chi tiết','X từ mép trái (mm)','Z từ mép dưới (mm)','Đường kính (mm)'])
    for x,z,d,label in front_holes:
        w.writerow([label,round(x-px,3),round(z-pz,3),d])

# Printable 1:1 front template on A4 landscape, with actual control outlines.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">',
     '<rect width="297" height="210" fill="#fff"/><g font-family="Arial" fill="#183249">',
     '<text x="20" y="22" font-size="7" font-weight="bold">LV10 S3   /   MẶT TRƯỚC</text>',
     f'<text x="20" y="32" font-size="4">Kích thước {pw:.1f} × {ph:.1f} mm    •    Dày 3,0 mm    •    Nhìn từ ngoài    •    Tỉ lệ 1:1</text>',
     '<g transform="translate(45.3 52)" stroke="#102a3b" stroke-width=".18" fill="none">',
     f'<rect width="{pw}" height="{ph}"/><rect x="{sx-px-wx/2}" y="{ph+pz-sz-wz/2}" width="{wx}" height="{wz}"/>',
     f'<rect x="{sx-px-43}" y="{ph+pz-sz-25}" width="86" height="50" stroke="#678" stroke-dasharray="1 1"/>']
for x,z,d,_ in front_holes:
    u,v=x-px,ph+pz-z
    svg.append(f'<circle cx="{u}" cy="{v}" r="{d/2}"/><path d="M{u-2} {v}h4 M{u} {v-2}v4"/>')
svg+=['</g><g transform="translate(45.3 52)" font-size="3.4" text-anchor="middle">',
      f'<text x="{sx-px}" y="38">TFT 60 × 45 mm</text>',
      f'<text x="{sx-px}" y="9">4 × Ø3,3    •    Bước 80 × 44 mm</text>']
for x,z,d,label in controls:
    svg.append(f'<text x="{x-px}" y="{ph+pz-z-d/2-3}">{label} Ø{d}</text>')
svg+=['</g><path d="M45.3 147v6m0 -3h50m0 -3v6" stroke="#183249" stroke-width=".35" fill="none"/>',
      '<text x="70.3" y="159" text-anchor="middle" font-size="4">50 mm</text>',
      '<g font-size="4"><text x="115" y="150">In ngang khổ A4 ở 100%. Tắt co giãn theo trang.</text>',
      '<text x="115" y="159">Đo lại thước 50 mm và các linh kiện thực trước khi cắt.</text>',
      '<text x="20" y="188">Nét đứt là biên module TFT 86 × 50 mm. Dùng Front.dxf cho đường cắt, Drill.csv cho tâm lỗ.</text>',
      '</g></g></svg>']
(out/'Front.svg').write_text(''.join(svg),encoding='utf-8')

# Thin front label trimmed to the visible area to avoid fouling the edge rails.
lw,lh,lx,lz=197,71,6.5,6.5
label=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw}mm" height="{lh}mm" viewBox="0 0 {lw} {lh}">',
       f'<rect width="{lw}" height="{lh}" fill="#182f41"/>',
       f'<g transform="translate({-lx} {lz+lh}) scale(1 -1)">',
       f'<rect x="{sx-33}" y="{sz-24.8}" width="66" height="49.6" rx="2" fill="#081f30"/>',
       '<rect x="153" y="8" width="42" height="31" rx="2.5" fill="#122738" stroke="#527485" stroke-width=".23"/>',
       '<path d="M148 10 V73" stroke="#7293a0" stroke-width=".24"/>',
       f'<rect x="{sx-wx/2}" y="{sz-wz/2}" width="{wx}" height="{wz}" fill="white"/>']
for x,z,d,_ in front_holes:
    label.append(f'<circle cx="{x}" cy="{z}" r="{d/2}" fill="#fff"/>')
for i in range(-13,14):
    label.append(f'<path d="M125 63v{2.5 if i%3==0 else 1}" transform="rotate({i*10} 125 46)" stroke="#b2cad4" stroke-width=".33"/>')
label+=['</g>',f'<g transform="translate({-lx} {lz+lh})" font-family="Arial" font-weight="bold" text-anchor="middle" fill="#ebf3fa">']
for x,z,txt,size in [(28,70,'LV10  S3',5.2),(72,70,'VOLTAGE  SOURCE',3.1),
                      (59,11,'DC  ±10 V     /     AC  10 V RMS',3.1),(125,70,'ADJUST',3.2),
                      (125,24,'PUSH TO SELECT',2.4),(112,15,'SAFE',3),(137,15,'ARM',3),
                      (174,70,'OUTPUT',3.2),(174,43,'HOLD ON    /    TAP OFF',2.5),
                      (163,33,'HI',3.1),(185,33,'LO',3.1),(174,10,'HIGH Z    ≥ 1 MΩ',2.6)]:
    label.append(f'<text x="{x}" y="{-z}" font-size="{size}" fill="{"#65f1d6" if x==28 else "#ebf3fa"}">{txt}</text>')
(out/'Legend.svg').write_text(''.join(label)+'</g></svg>',encoding='utf-8')

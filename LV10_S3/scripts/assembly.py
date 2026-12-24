"""Prepare two distinct assembly subsets and verify every plotted paste flash."""
from pathlib import Path
import csv, re, json, zipfile, os
from gerbonara import GerberFile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
if not __debug__: raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parents[1]
fab=root/'06_San_xuat'
tests=root/'05_Kiem_tra'
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
pos=rows(fab/'LV10_S3_CPL.csv')
boxes=json.loads((tests/'courtyards.json').read_text())
source=next((fab/'Stencil').glob('*.gtp'))
raw=source.read_text(encoding='utf8')
def flashes(p):
    return [(o.attrs['.C'][0],o.x,o.y,repr(o.aperture),o.polarity_dark) for o in GerberFile.open(p).objects]
master=flashes(source)
assert len(master)==315
fm.registerFont(TTFont('B',str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/arialbd.ttf')))
w,h=landscape(A3)
c=canvas.Canvas(str(root/'02_Ho_so/Lap-bo.pdf'),pagesize=(w,h))
c.setTitle('LV10 S3  /  Lắp linh kiện')
ink='#132E43'
teal='#007776'
orange='#BA3F10'
def text(x,y,s,size,color=ink,center=False):
    c.setFillColor(HexColor(color))
    c.setFont('B',size)
    (c.drawCentredString if center else c.drawString)(x,y,s)
def draw(variant,n,groups):
    c.bookmarkPage(variant)
    c.addOutlineEntry(variant,variant)
    text(40,h-40,'LV10    /    S3      +      VỊ TRÍ LINH KIỆN NHÌN TỪ TRÊN',13,teal)
    text(40,h-80,'Bản cơ bản' if variant=='Core' else 'Bản có giám sát DC',29)
    text(615,h-65,f'{n} SMD     /     19 xuyên lỗ     /     Chấm đỏ chỉ pad 1 của linh kiện có hướng',14)
    c.saveState()
    c.translate(125,81)
    c.scale(7.28,7.28)
    c.setFillColor(HexColor('#F2F6F6'))
    c.setStrokeColor(HexColor(ink))
    c.setLineWidth(.18)
    c.rect(0,0,140,90,fill=1,stroke=1)
    for ref,x,y,a,b,*pin in boxes:
        if ref=='U6':x,y,a,b=-6,44,25.5,18 # Actual module, excluding the antenna keepout.
        if ref.startswith('H'):
            c.setFillColor(HexColor('#FFFFFF'))
            c.setStrokeColor(HexColor('#ADC2C8'))
            c.circle(x+a/2,90-y-b/2,1.6,fill=1,stroke=1)
            continue
        style=groups.get(ref,'TP' if ref.startswith('TP') else 'DNP')
        bg,fg={'SMD':('#D4EDE9','#085A59'),'THT':('#D9E6F3','#18476D'),'DNP':('#FFFFFF','#A2A7AD'),'TP':('#FFE5AE','#75460D')}[style]
        c.setFillColor(HexColor(bg))
        c.setStrokeColor(HexColor(fg))
        c.setLineWidth(.08)
        c.roundRect(x+.06,90-y-b+.06,a-.12,b-.12,min(.25,a/10,b/10),fill=1,stroke=1)
        c.saveState()
        c.translate(x+a/2,90-y-b/2)
        if a<b:c.rotate(90)
        sz=min(1.75 if ref[0] in 'JUKP' else 1.19,min(a,b)*.57,(max(a,b)-.29)/fm.stringWidth(ref,'B',1))
        offset=0
        if ref in ('D12','D13','D1','D2','D3'):
            sz=min(sz,.94)
            offset=.31 if (pin[0][0]<x+a/2 if a>=b else pin[0][1]>y+b/2) else -.31
        text(offset,-sz*.35,ref,sz,fg,True)
        c.restoreState()
        if style=='DNP':
            c.line(x,90-y,x+a,90-y-b)
        elif pin and (ref[0] in 'UJDKPQ' or ref in ['C1','C2','C3','C4']):
            px,py=pin[0]
            c.setFillColor(HexColor(orange))
            c.circle(px,90-py,.29,fill=1,stroke=0)
    c.restoreState()
    text(40,46,'SMD',13,teal)
    text(115,46,'Xuyên lỗ',13,'#18476D')
    text(215,46,'Điểm đo',13,'#905914')
    text(315,46,'Gạch chéo   /   để trống',13,'#636B73')
    text(540,46,'Vùng bao chỉ vị trí. Đối chiếu chiều theo datasheet và ký hiệu thật trên PCB.',13)
    text(40,22,'Bo 140 × 90 mm    /    Sơ đồ phóng to    /    J2 để trống khi có PS1    /    Chừa khoảng trống dưới và quanh anten U6.',12)
    c.showPage()
log=[]
for variant,count,total in [('Core',103,277),('With_MON',115,315)]:
    bom=fab/('BOM_'+variant+'.csv')
    chosen={r.strip():row['Assembly'] for row in rows(bom) for r in row['Refs'].split(',')}
    smd={r for r,v in chosen.items() if v=='SMD'}
    assert 'J2' not in chosen and len(chosen)==count+19 and len(smd)==count
    subset=[r for r in pos if r['Ref'] in smd]
    assert len(subset)==count and all(r['Side']=='top' for r in subset)
    cpl=fab/('CPL_SMD_'+variant+'.csv')
    with cpl.open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(pos[0]))
        writer.writeheader()
        writer.writerows(subset)
    assert rows(cpl)==subset
    if variant=='Core':
        # Retain all D-code selection commands. Skip only explicitly attributed XY flashes.
        active=None
        lines=[]
        for line in raw.splitlines():
            header=re.fullmatch(r'%TO.C,(\w+)\*%',line)
            if header: active=header[1]
            if line=='%TD*%':active=None
            if line.endswith('D03*'):
                assert active and re.fullmatch(r'X-?\d+Y-?\d+D03\*',line)
                if active not in smd:continue
            lines.append(line)
        target=fab/'Stencil_Core'
        target.mkdir(exist_ok=True)
        paste=target/'LV10_S3_Core-F_Paste.gtp'
        paste.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    else:paste=source
    data=flashes(paste)
    assert data==[x for x in master if x[0] in smd] and len(data)==total
    assert {x[0] for x in data}==smd
    draw(variant,count,chosen)
    log.append(f'PASS {variant}, {count} front SMD, 19 THT, {total} stencil apertures, exact X/Y and aperture match. J2 excluded.')
    pack=fab/f'Assembly_{variant}.zip'
    objects=[bom,cpl,paste,fab/'Gerber/LV10_S3-Edge_Cuts.gm1']
    with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
        for obj in objects:z.write(obj,obj.name)
    with zipfile.ZipFile(pack) as z:
        assert z.testzip() is None and all(z.read(p.name)==p.read_bytes() for p in objects)
c.save()
(tests/'Assembly.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
print(*log,sep='\n')

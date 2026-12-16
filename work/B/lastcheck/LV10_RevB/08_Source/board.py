from parts import *
import pcbnew as p,sys
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x+80),mm(y+64))
board=p.BOARD()
board.SetCopperLayerCount(4)
nets={k:p.NETINFO_ITEM(board,"/"+k) for k in sorted(set(n for c in parts.values() for n in c['nets'].values() if n!='-'))}
for v in nets.values():board.Add(v)
def line(x,y,X,Y,layer=p.Edge_Cuts,width=.1):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT)
    l.SetLayer(layer);l.SetStart(pt(x,y));l.SetEnd(pt(X,Y));l.SetWidth(mm(width));board.Add(l)
for a in [(0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0)]:line(*a)
def txt(x,y,s,h=.9,l=p.F_SilkS):
    t=p.PCB_TEXT(board);t.SetText(s);t.SetLayer(l);t.SetPosition(pt(x,y));t.SetTextSize(p.VECTOR2I(mm(h),mm(h)));t.SetTextThickness(mm(max(.13,h*.16)));t.SetMirrored(l==p.B_SilkS);board.Add(t)
padinfo=[]
lib=Path('C:/Program Files/KiCad/10.0/share/kicad/footprints')
refs={}
for ref,c in parts.items():
    short,name=c['fp'].split(':');fp=p.FootprintLoad(str(lib/(short+'.pretty')),name)
    fp.SetFPIDAsString(c['fp']); fp.SetReference(ref);fp.SetValue(c['val'])
    path=p.KIID_PATH();path.append(p.KIID(uid(ref)));fp.SetPath(path)
    fp.SetSheetfile('LV10_B.kicad_sch');fp.SetSheetname('')
    board.Add(fp)
    x,y,*ang=c['xy']
    fp.SetPosition(pt(x,y))
    if ang:fp.SetOrientationDegrees(ang[0])
    fp.Value().SetVisible(False)
    refs[ref]=fp
    assert set(d.GetNumber() for d in fp.Pads() if d.GetNumber())==set(c['nets']),ref
    for pad in fp.Pads():
        n=c['nets'].get(pad.GetNumber(),'-')
        if n!='-':pad.SetNet(nets[n])
        elif pad.GetNumber():
            nc=p.NETINFO_ITEM(board,'unconnected-('+ref+'-'+c['pins'][list(c['nets']).index(pad.GetNumber())]+'-Pad'+pad.GetNumber()+')')
            board.Add(nc);pad.SetNet(nc)
        pos=pad.GetPosition(); px=round(p.ToMM(pos.x)-80,5);py=round(p.ToMM(pos.y)-64,5)
        box=pad.GetBoundingBox()
        dx=p.ToMM(box.GetWidth())/2;dy=p.ToMM(box.GetHeight())/2
        smd=int(pad.GetAttribute()==p.PAD_ATTRIB_SMD)
        padinfo.append([n,ref+'.'+pad.GetNumber(),px,py,round(dx,4),round(dy,4),smd])
    t=fp.Reference()
    t.SetTextSize(p.VECTOR2I(mm(.80),mm(.80)));t.SetTextThickness(mm(.13));t.SetTextAngleDegrees(0)
    if ref.startswith('H'):t.SetVisible(False)
    elif ref.startswith('TP'):t.SetPosition(pt(x,y-1.9))
    elif ref[0] in 'RC':
        t.SetPosition(pt(x+2.2,y) if ang and abs(ang[0])==90 else pt(x,y-1.83))
    else:t.SetPosition(pt(x,y-3.5))
    if ref.startswith('SW'):t.SetPosition(pt(x+3.25,y+7))
    alt=dict(R6=(85,15),C7=(91,18),R8=(96,27.2),R15=(118,27),C12=(117.4,41),C8=(84.4,29),R11=(91,45),C13=(49,59.5),C14=(50,71.5),C15=(124,11.7),C1=(60,24.2),C2=(60.5,30.9),R5=(82.3,13),C9=(109.3,28.1),R14=(111.2,33.5),C10=(100.5,24),R1=(63.3,35),R18=(52,39),R20=(128,24),J1=(6.5,87),J2=(48.3,15),J3=(127,86),J4=(131.25,10.2),J5=(14,14),J6=(7,39),K1=(138.54,33.5),Q1=(135,20),D1=(135,27.8),U1=(66,31.6),U2=(85,27),U3=(103,36),U4=(118,39),PS1=(37,73),Y1=(22,30),U7=(34,34),R16=(127.5,34),U5=(18,71.5),U6=(16,53.4),C22=(17.5,30),C27=(25,43),C28=(34,46),C23=(28,46),C24=(39,46),C29=(36,22),C26=(30,22),C32=(10,23),C33=(29,51),C34=(29,59),C31=(24,35.4),TP13=(15,51),R27=(18,35),R32=(41,55),R33=(35,55))
    if ref in alt:t.SetPosition(pt(*alt[ref]))
(WORK/'pads.txt').write_text('\n'.join(' '.join(map(str,a)) for a in padinfo)+'\n')
for x,y,s,h in [
(26,5,'LV10   /   REV B',1.65),(83,5,'3 mV - 10 V     |     AC + DC',1.20),(124,5,'PROTOTYPE',1.05),
(136.5,14,'ENABLE',.84),(134.5,79.2,'HI     LO',1.1),(133,74,'HIGH Z ONLY',1),(133,77,'NO EXT VOLTAGE',.8),
(32,83,'USB-C     5V IN',1.14),(32,86,'POWER ONLY',.85),(10,10.5,'OLED   /   3V3',.9),
(39,11.6,'SWD   /   RST CLK G DIO VT',.81),(12,42,'GND',.8),(12,44.54,'TX',.8),(12,47.08,'RX',.8),
(34,18,'F401RE',.92),(37,76,'DC/DC    +/-15 V',.9),(89,70,'SET VOLTAGE   /   OUTPUT',1.19),
(89,64,'50   /   400   /   1000 Hz',.98),(88,58,'LOW VOLTAGE   |   COMMON GROUND',.85)]:txt(x,y,s,h)
txt(7,17.5,'D  C  +  G',.8)
for i,s in enumerate(['MODE','STEP','-','+','OUTPUT']):txt(60.25+14*i,77,s,1.12)
for x1,y1,x2,y2 in [(9,8,139,8),(56,73,121,73),(60,61,119,61)]:line(x1,y1,x2,y2,p.F_SilkS,.18)
txt(7,17.5,'G  +  C  D',1,p.B_SilkS)
txt(134.5,78,'LO    HI',1.2,p.B_SilkS)
txt(73,11,'LV10   /   SIGNAL SOURCE   /   REV B',1.45,p.B_SilkS)
txt(73,15,'USB-C 5 V ONLY   |   NOT ISOLATED   |   NO MAINS',1,p.B_SilkS)
if 'route' in sys.argv:
    path = WORK/'routes.txt' if 'new-routes' in sys.argv else Path(__file__).with_name('routes.txt')
    for s in path.read_text().splitlines():
        n,lay,a,b,d,e,width=s.split()
        if lay=='V':
            via=p.PCB_VIA(board);via.SetPosition(pt(float(a),float(b)));via.SetWidth(mm(.62));via.SetDrill(mm(.30));via.SetLayerPair(p.F_Cu,p.B_Cu);via.SetNet(nets[n]);board.Add(via)
        else:
            t=p.PCB_TRACK(board);t.SetLayer(p.F_Cu if lay=='0' else p.B_Cu)
            t.SetStart(pt(float(a),float(b)));t.SetEnd(pt(float(d),float(e)));t.SetWidth(mm(float(width)));t.SetNet(nets[n]);board.Add(t)
for l in (p.In1_Cu,p.In2_Cu):
    zone=p.ZONE(board);zone.SetLayer(l);zone.SetNet(nets['GND'])
    zone.SetLocalClearance(mm(.25));zone.SetMinThickness(mm(.2))
    zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    zone.Outline().NewOutline()
    for x,y in [(.4,.4),(W-.4,.4),(W-.4,H-.4),(.4,H-.4)]:zone.Outline().Append(pt(x,y))
    board.Add(zone)
board.BuildListOfNets()
board.BuildConnectivity()
fill=p.ZONE_FILLER(board);fill.Fill(board.Zones())
p.SaveBoard(str(CAD/'LV10_B.kicad_pcb'),board)
# Body proxy for Y1 only. The actual component is an active 8 MHz oscillator.
pcb=CAD/'LV10_B.kicad_pcb'
pcb.write_bytes(pcb.read_bytes().replace(b'Oscillator.3dshapes/Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm.step',b'Crystal.3dshapes/Crystal_SMD_3225-4Pin_3.2x2.5mm.step'))
print('PCB',len(refs),'parts',len(padinfo),'pads',flush=True)
os._exit(0)

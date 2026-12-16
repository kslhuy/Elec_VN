from project import *
for i in range(7,11):parts['R'+str(i)]['typ']='RV'
for i in (5,6):parts['C'+str(i)]['typ']='CV'
parts['U3']['pins'][2]='VSS(-15)'
for i in (23,24):parts['R'+str(i)]['typ']='RailFilter'
def m(x):return round(1.27*x,4)
def pts(x,y):return f'{m(x)} {m(y)}'
def fx(size=1.27,align='',bold=False,hide=False):
    return f'(effects (font (size {size} {size}) '+('(bold yes)' if bold else '')+')'+(f'(justify {align})' if align else '')+('(hide yes)' if hide else '')+')'
def prop(n,v,x,y,sz=1.27,hide=False):return f'(property "{n}" "{v}" (at {pts(x,y)} 0) {fx(sz,hide=hide)})'
def stroke(w=.254):return f'(stroke (width {w}) (type default))'
def rectangle(a,b,c,d,fill='none',w=.254):return f'(rectangle (start {pts(a,b)}) (end {pts(c,d)}) {stroke(w)} (fill (type {fill})))'
def poly(xy,w=.254):return '(polyline (pts '+''.join('(xy '+pts(x,y)+')' for x,y in xy)+f') {stroke(w)} (fill (type none)))'
def shape(c):
    k=c['typ'];ref=c['ref']; ids=list(c['nets']);n=len(ids)
    pins=[];gfx='';hh=0
    if k=='KEY':
        pins=[(-6,0,0,3),(6,0,180,3)]
        gfx=poly([(-3,0),(3,1.8)])+poly([(0,1),(0,2.4)])+poly([(-1.5,2.4),(1.5,2.4)])
        hh=1.3
    elif k=='OPA189':
        pins=[(-7,10,270,3),(-15,5,0,6),(-15,-5,0,6),(-3,-14,90,8),(0,-10,90,5),(15,0,180,5),(-3,14,270,8),(0,10,270,5)]
        gfx=poly([(-9,10),(-9,-10),(10,0),(-9,10)])+poly([(-8,5),(-6,5)])+poly([(-8,-5),(-6,-5)])+poly([(-7,-4),(-7,-6)])
        hh=10
    elif k in ('RV','CV'):
        pins=[(0,5,270,3 if k=='RV' else 4),(0,-5,90,3 if k=='RV' else 4)]
        gfx=rectangle(-1,2,1,-2) if k=='RV' else poly([(-1.7,1),(1.7,1)],.5)+poly([(-1.7,-1),(1.7,-1)],.5)
    elif k in ('R','RailFilter','C','Diode'):
        pins=[(-5,0,0,3 if k in ('R','RailFilter') else 4),(5,0,180,3 if k in ('R','RailFilter') else 4)]
        if k in ('R','RailFilter'):gfx=rectangle(-2,1,2,-1)
        if k=='C':gfx=poly([(-1,1.7),(-1,-1.7)],.5)+poly([(1,1.7),(1,-1.7)],.5)
        if k=='Diode':gfx=poly([(-1,-1.5),(-1,1.5)])+poly([(1,1.5),(-1,0),(1,-1.5),(1,1.5)])
        hh=1
    elif k=='TP':
        pins=[(-2,0,0,1)]
        gfx=f'(circle (center 0 0) (radius 1.27) {stroke()} (fill (type none)))'
    elif k=='Mount':
        gfx=f'(circle (center 0 0) (radius 1.7) {stroke()} (fill (type none)))'
    else:
        w={'Header2x06':11,'OPA189':10,'AD5683R':11,'G6K':11,'TMUX6104':10}.get(k,12 if k=='STM32F401RE' else 7)
        left=(n+1)//2
        hh=2*(left-1)+3
        gfx=rectangle(-w,hh,w,-hh,'background')
        for j in range(n):
            column=j>=left
            idx=j if not column else (j-left if k in ('G6K','Header2x06') else n-1-j)
            pins.append(((w+4)*(1 if column else -1),2*(left-1)-4*idx,180 if column else 0,4))
    return pins,gfx,hh
def library(c,full):
    k=c['typ'];prefix=re.match('[A-Z]+',c['ref'])[0]
    pins,gfx,hh=shape(c)
    tiny=k in ('KEY','R','RailFilter','C','Diode','TP','Mount','RV','CV')
    ns='LV10:' if full else ''
    sym=f'(symbol "{ns}{k}" '+('(pin_numbers (hide yes))(pin_names (offset 0) (hide yes))' if tiny else '(pin_names (offset 1.016)(hide yes))' if k=='OPA189' else '(pin_names (offset 1.016))')+' (exclude_from_sim no)(in_bom yes)(on_board yes)'
    sym+=prop('Reference',prefix,0,hh+3)+prop('Value',k,0,-hh-3)+prop('Footprint',c['fp'],0,0,hide=True)+prop('Datasheet','',0,0,hide=True)
    sym+=f'(symbol "{k}_0_1" {gfx})(symbol "{k}_1_1" '
    for j,(num,(x,y,orient,length)) in enumerate(zip(c['nets'],pins)):
        name=c['pins'][j] if not tiny else '~'
        et='passive'
        if k=='AD5683R':et=['power_in','power_in','input','input','power_in','input','input','input','output','output'][j]
        if k=='OPA189':et=['no_connect','input','input','power_in','no_connect','output','power_in','no_connect'][j]
        if k=='TMUX6104':et=['input','input','power_in','passive','passive','passive','no_connect','no_connect','no_connect','passive','passive','power_in','power_in','input'][j]
        if k=='TypeC' and num=='A12':et='power_out'
        if k=='LDO' and num=='5':et='power_out'
        if k=='LDO' and num=='4':et='no_connect'
        if k=='STM32F401RE':
            et='power_in' if name in ('VBAT','VDD','VSS','VSSA') else 'bidirectional'
            if name=='PH0':et='input'
            if name=='VCAP1':et='power_out'
        if k=='CLK' and num=='3':et='output'
        if k=='LoadSwitch' and num=='6':et='power_out'
        if k=='TMR' and num in ('4','6'):et='power_out'
        if k=='RailFilter' and num=='2':et='power_out' 
        if k=='Terminal3' and num in ['1','3']:et='power_out'
        sym+=f'(pin {et} line (at {pts(x,y)} {orient})(length {m(length)})(name "{name}" {fx(1.1)})(number "{num}" {fx(1.0)}))'
    return sym+'))'
lib={c['typ']:c for c in parts.values()}
(CAD/'LV10_B.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'+'\n'.join(library(c,False) for c in lib.values())+')')
sheet=uid('sheet')
a=[f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{sheet}")(paper "A1") (title_block (title "LV10    |    Four-range AC / DC source")(rev "B")(date "2026-12-16")(company "MachNguonDaNang")(comment 1 "PROTOTYPE    /    LOW VOLTAGE ONLY    /    DO NOT CONNECT TO MAINS")) (lib_symbols '+'\n'.join(library(c,True) for c in lib.values())+')']
def note(x,y,s,size=1.45,b=False):
    a.append(f'(text "{s}" (exclude_from_sim no)(at {pts(x,y)} 0) {fx(size,"left",b)} (uuid "{uid(s+str(x)+str(y))}"))')
def frame(x,y,x2,y2,t):
    a.append(rectangle(x,y,x2,y2,w=.3)[:-1]+f'(uuid "{uid(t)}"))')
    note(x+3,y+5,t,1.94,True)
note(14,13,'LV10   /   REV B      +      STANDALONE AC / DC SOURCE',3,True)
note(398,13,'3 mV ... 10 V     |     50 / 400 / 1000 Hz     |     DC +/-',1.95,True)
note(14,20,'POWER    USB-C 5 V  >  U5  >  PS1 and U6      /      CONTROL    U7  >  U1, U3, K1      /      OUTPUT    J3 to high impedance input only.   LO = GND.',1.61)
for loc in [(12,26,228,203,'01    /    ONE 5 V INPUT + SPLIT ANALOG SUPPLY'),(231,26,439,203,'02    /    CONTROLLER + SERVICE'),(442,26,649,125,'03    /    FRONT PANEL'),(442,128,649,203,'04    /    RAIL MONITOR'),
(12,208,113,384,'05    /    DAC'),(116,208,277,384,'06    /    LOW PASS + BIPOLAR SHIFT'),(280,208,449,384,'07    /    RANGE SELECTION'),(452,208,649,384,'08    /    BUFFER + OUTPUT RELAY'),(12,389,491,454,'09    /    INSPECTION POINTS')]:frame(*loc)
positions={}
def pos(rows):
    for ref,x,y in rows:positions[ref]=(x,y)
pos([('J1',48,54),('U5',128,52),('C16',191,51),('R21',42,80),('R22',42,96),('C17',127,79),('C18',190,79),
('F1',43,121),('PS1',112,121),('C19',185,116),('R23',43,142),('R24',43,157),('C13',104,142),('C14',104,157),('U6',181,150),('C20',46,180),('C21',107,180),
('U7',281,114),('Y1',362,49),('C22',413,49),('C23',358,70),('C24',414,70),('C25',358,85),('C26',414,85),
('C27',358,100),('C28',414,100),('C29',358,115),('C30',414,115),('R25',358,130),('R26',414,130),('C31',358,145),('R27',414,145),('J2',359,174),('J6',414,174),
('J5',478,51),('R28',548,46),('R29',548,62),('C32',612,51),
('R30',478,152),('R31',549,152),('C33',614,152),('R32',478,177),('R33',549,177),('C34',614,177)])
for i in range(5): positions['SW'+str(i+1)]=(479+(i%3)*65,80+(i//3)*21)
for x,y,s in [(17,36,'CC1 / CC2 each use 5k1 to GND. No USB data or PD.'),(139,177,'PS1 common is grounded.'),(139,184,'Not isolated. 33 mA per rail.'),(139,191,'VP / VN nominal +/-15 V.'),
(237,37,'HSE bypass   /   8 MHz CMOS'),(237,193,'SWD: VTREF sense only.   UART: 3V3 logic, 115200 8N1.'),
(447,118,'J5   SSD1306 128x64, addr 0x3C.   SW1 ... SW5 pull low.'),(447,193,'PA0 = VP / 11.   PA1 = (10 x V3V3 + VN) / 11.   Status only.'),
(17,222,'SPI1   /   24 bits   /   mode 1'),(17,356,'AD5683R, VLOGIC option.'),(17,364,'Midscale is 1.250 V.'),(17,372,'Hold K1 open at reset.'),
(120,222,'DAC   >   LP1   >   FILT   >   SPAN'),(120,366,'SPAN = 6 x FILT - 3 x VREF.   Nominal span +/-7.5 V.'),
(285,222,'A1:A0 selects S1 ... S4.    00 = minimum range.'),(285,370,'Switch only with output off. EN is pulled down at reset.'),
(457,222,'SEL   >   x2   >   R16   >   K1   >   J3'),(457,372,'J4 open for first power-up.   FB_N senses auxiliary contact only.'),
(17,447,'TP1 = GND.   TP8 follows the output contact.   No voltage injection at J3.')]:note(x,y,s,1.52)
pos([('U1',56,251),('C1',39,291),('C2',87,291),('C3',39,309),('C4',87,309),('R1',63,333),
('R2',133,243),('R3',177,243),('C5',155,255),('C6',199,255),('U2',233,238),
('R4',146,290),('R5',203,290),('R6',250,290),('C7',160,322),('C8',232,322),
('U3',393,267),('C9',374,311),('C10',425,311),('R11',313,332),('R12',373,332),('R13',420,350),
('U4',486,252),('R14',480,293),('R15',536,293),('R16',537,252),('C11',482,313),('C12',537,313),
('K1',598,254),('J3',607,292),('J4',607,314),('Q1',554,342),('D1',610,342),('R17',483,350),('R18',483,331),('R19',537,362),('R20',604,362),('C15',526,231)])
for j in range(15):positions['TP'+str(j+1)]=(40+45*(j%8),406+18*(j//8))
for j in range(4):positions['H'+str(j+1)]=(386+28*j,426)
def wire(u,v):
    a.append(f'(wire (pts (xy {pts(*u)})(xy {pts(*v)})){stroke(0)}(uuid "{uid(str(u)+str(v))}"))')
def label(u,s,d=1):
    a.append(f'(label "{s}" (at {pts(*u)} {180 if d<0 else 0}) {fx(1.23,"right bottom" if d<0 else "left bottom")}(uuid "{uid("F"+str(u))}"))')
def dot(u):
    a.append(f'(junction (at {pts(*u)})(diameter 0)(color 0 0 0 0)(uuid "{uid("J"+str(u))}"))')
for i in range(4):positions['R'+str(7+i)]=(309,240+18*i)
wire((309,231),(309,235));label((309,231),'SPAN',-1)
for j,net in enumerate(['DIV10','DIV100','DIV1K','GND']):
    y=245+18*j
    wire((309,y),(309,y+3));wire((309,y+3),(329,y+3));label((329,y+3),net)
    if j<3:dot((309,y+3));wire((309,y+3),(309,y+8))
wire((71,243),(128,243));label((86,243),'DAC')
wire((138,243),(155,243));wire((155,243),(172,243));dot((155,243));label((145,243),'LP1')
wire((182,243),(199,243));wire((199,243),(218,243));dot((199,243));label((202,243),'FILT')
for xx in (155,199):
    wire((xx,243),(xx,250));wire((xx,260),(xx,266));label((xx,266),'GND')
wire((501,252),(532,252));label((512,252),'DRV')
wire((542,252),(563,252));wire((563,252),(563,232));wire((563,232),(625,232));wire((625,232),(625,248));wire((625,248),(613,248));label((551,252),'ISO')
wire((54,121),(101,121));label((66,121),'DC_IN')
for y,net in ((142,'VP'),(157,'VN')):
    wire((48,y),(99,y));label((61,y),net)
for y,net in ((152,'S_MONP'),(177,'S_MONN')):
    wire((483,y),(544,y));label((509,y),net)
# Clock and control lines are label-connected. Analog nodes above have explicit segments.
for ref,c in parts.items():
    x,y=positions[ref];k=c['typ'];pins,gfx,h=shape(c)
    sym=f'(symbol (lib_id "LV10:{k}")(at {pts(x,y)} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(ref)}")'
    sym+=prop('Reference',ref,x-7 if k in ('RV','CV') else x+10 if k=='OPA189' else x,y-1.4 if k in ('RV','CV') else y-h-2.6,1.35)+prop('Value',c['val'],x-7 if k in ('RV','CV') else x+10 if k=='OPA189' else x,y+1.5 if k in ('RV','CV') else y+h+2.65,1.23)+prop('Footprint',c['fp'],x,y,hide=True)+prop('Datasheet','',x,y,hide=True)
    for num,(u,v,orient,ll) in zip(c['nets'],pins):
        net=c['nets'][num];pos=pts(x+u,y-v)
        sym+=f'(pin "{num}" (uuid "{uid(ref+"."+num)}"))'
        if k in ('RV','CV') or (ref,num) in [('F1','2'),('PS1','2'),('R23','2'),('R24','2'),('C13','1'),('C14','1'),('R30','2'),('R31','1'),('R32','2'),('R33','1'),('U1','10'),('R2','1'),('R2','2'),('R3','1'),('R3','2'),('U2','3'),('U4','6'),('R16','1'),('R16','2'),('K1','14')]:continue
        if net=='-':
            a.append(f'(no_connect (at {pos})(uuid "{uid("NC"+ref+num)}"))')
        else:
            d=-1 if u<0 else 1
            end=pts(x+u+d*4,y-v)
            a.append(f'(wire (pts (xy {pos})(xy {end})){stroke(0)}(uuid "{uid("W"+ref+num)}"))')
            a.append(f'(label "{net}" (at {end} {180 if d<0 else 0}) {fx(1.23,"right bottom" if d<0 else "left bottom")}(uuid "{uid("L"+ref+num)}"))')
    if k in ('RV','CV','TP','Mount'):sym=sym.replace('(in_bom yes)','(in_bom no)') if k in ('TP','Mount') else sym
    sym+=f'(instances (project "LV10_B" (path "/{sheet}" (reference "{ref}")(unit 1)))))'
    a.append(sym)
a.append('(sheet_instances (path "/" (page "1"))))')
(CAD/'LV10_B.kicad_sch').write_text('\n'.join(a),encoding='utf8')

"""S3, local power, field connectors and optional high-impedance DC readback."""
RF="LV10:ESP32-S3-WROOM-1-Edge"
LDO="Package_TO_SOT_SMD:SOT-223-3_TabPin2"
SO="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
MS="LV10:DGS10_0.5"
KEY="Button_Switch_THT:SW_PUSH_6mm_H4.3mm"
R="Resistor_SMD:R_0805_2012Metric"
C="Capacitor_SMD:C_0805_2012Metric"
def con(n):return f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"
# pin numbers from ESP32-S3-WROOM-1 & 1U module datasheet, section 3
pins={1:'GND',2:'+3V3',3:'RESET_N',4:'TFT_DC',5:'TFT_CS_N',6:'LCD_CLK',7:'LCD_DATA',8:'RLY_DIV10',9:'RLY_OUT_EN',10:'OUT_FB_N',11:'ENC_SW',12:'SDA',17:'SCL',18:'DAC_CS_N',19:'SDI_SRC',20:'CLK_SRC',21:'DAC_LDAC_N',22:'RLY_X1',23:'OUT_KEY',27:'BOOT_N',36:'RXD',37:'TXD',38:'ENC_B',39:'ENC_A',40:'GND',41:'GND'}
pin_names="GND 3V3 EN IO4 IO5 IO6 IO7 IO15 IO16 IO17 IO18 IO8 IO19 IO20 IO3 IO46 IO9 IO10 IO11 IO12 IO13 IO14 IO21 IO47 IO48 IO45 IO0 IO35 IO36 IO37 IO38 IO39 IO40 IO41 IO42 RXD0 TXD0 IO2 IO1 GND EP_GND".split()
left=[2,3,27,36,37,39,38,11,23,10,12,17,13,14,15,16,24,25,26,1,41]
right=[20,19,18,21,6,7,5,4,22,8,9,28,29,30,31,32,33,34,35,40]
def pin(i,row):
    typ=('power_in' if i in (1,2,40,41) else 'input' if i in (3,10,11,23,27,38,39)
         else 'output' if i in (4,5,6,7,8,9,18,19,20,21,22,37) else 'bidirectional')
    return (str(i),pin_names[i-1],typ,38.10-row*3.81)
def types(s,m):
    s['WROOM_S3']=m('WROOM_S3','U',RF,15.24,41.91,
        [pin(i,j) for j,i in enumerate(left)],[pin(i,j) for j,i in enumerate(right)])
    s['TLV1117LV']=m('TLV1117LV','U',LDO,10.16,6.35,[('3','IN','power_in',0)],[('2','OUT','power_out',0)],bot_pins=[('1','GND','power_in',0)])
    s['ADS1115']=m('ADS1115','U',MS,12.7,15.24,
        [('4','AIN0','input',10.16),('5','AIN1','input',5.08),('6','AIN2','input',0),('7','AIN3','input',-5.08),('1','ADDR','input',-10.16)],
        [('8','VDD','power_in',10.16),('10','SCL','input',5.08),('9','SDA','bidirectional',0),('2','ALERT','open_collector',-5.08),('3','GND','power_in',-10.16)])
    s['PUSH']=m('PUSH','SW',KEY,5.08,3.81,[('1','A','passive',0)],[('2','B','passive',0)])
    for n in (3,4,6,8):
        name='PORT'+str(n)
        s[name]=m(name,'J',con(n),6.35,n*2.54,[(str(i+1),str(i+1),'passive',(n-1-2*i)*2.54) for i in range(n)],[],hide_pin_names=True)

def draw(s,D):
    u=1.27
    def comp(ref,sym,val,fp,x,y,nums,h=3.2):
        s.add_comp(D(ref,sym,val,fp,x*u,y*u),[str(i) for i in nums],(0,-h),(0,h))
    def end(x,y,net,d=-1):
        if not net:
            s.nc(x*u,y*u);return
        xx=x+4*d
        s.wire(x*u,y*u,xx*u,y*u)
        if net in ('+3V3','+5V','-16V5','+16V5','GND'):
            yy=y+(2 if net=='GND' else -2)
            s.wire(xx*u,y*u,xx*u,yy*u)
            s.place_power(net,xx*u,yy*u)
        else:s.label(net,xx*u,y*u,180 if d<0 else 0)
    def resistor(i,x,y,a,b,value='10k'):
        comp('R'+str(i),'R',value,R,x,y,[1,2])
        end(x-4,y,a);end(x+4,y,b,1)
    def cap(i,x,y,net,value='100nF',gnd='GND'):
        comp('C'+str(i),'C',value,C,x,y,[1,2])
        for d,n in [(-1,net),(1,gnd)]:
            s.wire(x*u,(y+4*d)*u,x*u,(y+6*d)*u)
            if n in ('GND','+3V3','+5V','-16V5','+16V5'):s.place_power(n,x*u,(y+6*d)*u,180 if (d==1 and n!='GND') or (d==-1 and n=='GND') else 0)
            else:s.label(n,x*u,(y+6*d)*u,180)
    def port(i,x,y,name,nets):
        n=len(nets)
        comp('J'+str(i),'PORT'+str(n),name,con(n),x,y,range(1,n+1),n*2.54+3.2)
        for j,net in enumerate(nets):
            px,py=x-9,y-2*(n-1)+4*j
            if net in ('GND','+3V3','+5V'):
                # extend supplies to independent columns to leave a clear gap to adjacent pins
                dx=27 if net=='GND' else 32
                s.wire(px*u,py*u,(x-dx)*u,py*u)
                s.place_power(net,(x-dx)*u,py*u)
            else:end(px,py,net)
    s.add_box(15.24,185.42,294.64,386.08,"02   /   ESP32-S3    •    POWER, BOOT AND OUTPUT INTERLOCK")
    comp('U6','WROOM_S3','ESP32-S3-WROOM-1-N8',RF,51,191,range(1,42),45)
    for group,d in [(left,-1),(right,1)]:
        for j,i in enumerate(group):
            if i==1:
                s.wire(35*u,218*u,25*u,218*u);s.place_power('GND',25*u,218*u)
            else:end(51+d*16,161+j*3,pins.get(i),d)
    s.add_note(118,200,'3V3 DIGITAL    /    1 A LDO    •    check tab temperature',1.55)
    s.add_comp(D("U7","TLV1117LV","TLV1117LV33DCY",LDO,129*u,172*u),["1","2","3"],(0,-9),(0,-12))
    s.wire(98*u,172*u,117*u,172*u); s.place_power('+5V',98*u,172*u)
    s.wire(141*u,172*u,165*u,172*u); s.place_power('+3V3',165*u,172*u)
    s.place_power('GND',129*u,181*u)
    for i,x in [(29,108),(30,153)]:
        comp('C'+str(i),'C','10uF',C,x,179,[1,2])
        s.wire(x*u,172*u,x*u,175*u);s.junction(x*u,172*u);s.place_power('GND',x*u,183*u)
    cap(11,180,174,'+3V3','10uF');cap(31,196,174,'+3V3');cap(32,212,174,'+3V3','1uF')
    s.add_note(118,247,'HOLD BOOT    /    pulse RESET to enter UART download',1.55)
    for i,y,n in [(1,204,'RESET_N'),(2,218,'BOOT_N')]:
        resistor(32+i,110,y,'+3V3',n)
        comp('SW'+str(i),'PUSH',n,KEY,152,y,[1,2],6.4)
        end(144,y,n);end(160,y,'GND',1)
    cap(33,180,210,'RESET_N','1uF')
    port(3,220,210,'UART 3V3',['GND','TXD','RXD'])
    s.add_note(180,294,'J3     1 GND     2 TX → host RX     3 RX ← host TX',1.4)
    s.add_note(180,300,'UART0 at 115200 baud • no supply from adapter',1.4)
    for i,(a,b) in enumerate([('CLK_SRC','DAC_SCK'),('SDI_SRC','DAC_MOSI'),('LCD_CLK','TFT_SCK'),('LCD_DATA','TFT_MOSI')]):
        resistor(35+i,162,250+12*i,a,b,'33R')
    s.add_note(173,310,'SPI   /   source termination',1.55)
    s.add_note(173,376,'GPIO16 enables K3. Feedback uses GPIO17.',1.45)
    s.add_box(15.24,395,294.64,543,"06   /   FRONT PANEL    •    TFT, EC11, OUTPUT AND SERVICE I²C")
    port(4,53,345,'ILI9341 SPI',['+3V3','GND','TFT_CS_N','TFT_RST_N','TFT_DC','TFT_MOSI','TFT_SCK','+3V3'])
    port(5,53,392,'I2C 3V3',['GND','+3V3','SCL','SDA'])
    port(8,218,345,'CONTROLS',['GND','ENC_A','ENC_B','ENC_SW','OUT_KEY','GND'])
    for i,n in enumerate(['ENC_A','ENC_B','ENC_SW','OUT_KEY']):
        x=80+36*i
        resistor([4,5,6,39][i],x,377,'+3V3',n)
        cap([12,13,14,34][i],x,393,n)
    resistor(2,78,413,'+3V3','SCL','4k7');resistor(3,114,413,'+3V3','SDA','4k7')
    resistor(40,92,331,'+3V3','TFT_CS_N');resistor(41,92,346,'+3V3','TFT_RST_N')
    cap(35,126,339,'TFT_RST_N');cap(36,141,339,'+3V3','10uF');cap(37,155,339,'+3V3')
    s.add_note(31,468,'J4.8    Only for modules with onboard LED current limiting.    /    J8    Normally open OUTPUT key to ground.',1.48)
    s.add_note(185,524,'Rotation   A / B    •    Click   SW    •    Hold   OUT',1.5)
    s.add_box(304.8,395,637.54,543,"07   /   DC MONITOR    •    OPTIONAL GROUP    /    AIN0 − AIN1    /    HIGH IMPEDANCE")
    s.add_comp(D('U8','OPA2192_DUAL','OPA2192ID',SO,276*u,350*u),[str(i) for i in range(1,9)],(-9,-15),(9,15))
    readback(s,u,comp,end,resistor,cap)
    s.add_box(646.43,395,825.50,543,"08   /   TEST SEQUENCE    •    COMMON GROUND")
    for j,note in enumerate(['01     J6 OPEN   /   J7 unloaded   /   J1 regulated 5.2 V','02     Check 3V3, both ±16.47 V rails and TP2 at 2.500 V','03     Confirm DC zero and K3 open before fitting ARM','04     Use 1 MΩ or greater at HI / LO. Never apply mains.','05     For AC use a true RMS reference at each frequency.','06     Check clipping at 10 V RMS   /   14.14 V peak','07     MON is a DC indication only. No automatic trim.','08     Never backfeed J2 with PS1 populated.']):
        s.add_note(655,412+16*j,note,1.65)

def readback(s,u,comp,end,resistor,cap):
    def path(*pts):s.wires([(a*u,b*u) for a,b in pts])
    end(264,344,'OUT_HI')
    path((264,352),(250,352),(250,354));s.place_power('GND',250*u,354*u)
    for y,net in [(346,'BUF_HI'),(354,'BUF_LO')]:
        path((288,y),(295,y))
        s.label(net,295*u,y*u)
        path((264,y+2),(262,y+2));s.label(net,262*u,(y+2)*u,180)
    s.place_power('+16V5',276*u,336*u);s.place_power('-16V5',276*u,364*u,180)
    cap(38,263,389,'+16V5');cap(39,283,389,'GND','100nF','-16V5')
    for j in [0,1]:
        y=344+42*j
        resistor(42+j,330,y,('BUF_HI','BUF_LO')[j],('AIN0','AIN1')[j],'20k 0.1%')
        for k in [0,1]:
            resistor(44+2*j+k,367,y-8+16*k,('+3V3','GND')[k],('AIN0','AIN1')[j],'2k 0.1%')
    cap(40,397,366,'AIN0','10nF','AIN1')
    comp('U9','ADS1115','ADS1115IDGSR',MS,445,355,range(1,11),18)
    for j,n in enumerate(['AIN0','AIN1','GND','GND','GND']):
        if j<2:end(431,347+j*4,n)
        else:
            y=355+4*(j-2)
            path((431,y),(426,y))
            if j<4:path((426,y),(426,y+4))
            if j>2:s.junction(426*u,y*u)
    path((426,363),(426,368));s.place_power('GND',426*u,368*u)
    for j,n in enumerate(['+3V3','SCL','SDA',None,'GND']):end(459,347+j*4,n,1)
    cap(41,482,354,'+3V3')
    s.add_note(526,492,'0x48    /    differential    /    ±1.024 V    /    128 SPS',1.55)
    s.add_note(320,523,'MON = 21 × (AIN0 − AIN1).   Matched divider pairs share VDD bias.   Never use this channel as an AC RMS reference.',1.6)

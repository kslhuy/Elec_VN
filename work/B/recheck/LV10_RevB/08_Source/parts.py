import uuid,os,json,csv,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT
WORK=OUT.parent/'work'/'B'
WORK.mkdir(exist_ok=True,parents=True)
folders=['01_KiCad','02_Ho_so','03_Mo_phong','04_Firmware','05_Kiem_tra','06_San_xuat_thu','07_3D']
CAD,DOC,SIM,FW,QA,FAB,MECH=[OUT/x for x in folders]
for f in (CAD,DOC,SIM,FW,QA,FAB,MECH): f.mkdir(exist_ok=True,parents=True)
def uid(name):return str(uuid.uuid5(uuid.NAMESPACE_URL,'vn.lv10.B/'+name))
title='LV10'
parts={}
def part(ref,val,fp,nets,xy,typ,labels='',spec='',mpn='',sch=None):
    if isinstance(nets,str):nets=nets.split()
    if isinstance(nets,list):nets={str(i+1):n for i,n in enumerate(nets)}
    parts[ref]=dict(ref=ref,val=val,fp=fp,nets=nets,xy=xy,typ=typ,pins=labels.split() if labels else list(nets),spec=spec,mpn=mpn,sch=sch)
def r(n,v,nets,xy,sch,spec='1%'):
    part('R'+str(n),v,'Resistor_SMD:R_0805_2012Metric',nets,xy,'R',spec=spec+' / 0805 / >=0.10W',sch=sch)
def cap(n,v,net,xy,sch,spec='X7R 50V',pkg='0805_2012Metric'):
    part('C'+str(n),v,'Capacitor_SMD:C_'+pkg,net+' GND',xy,'C',spec=spec+' / '+pkg[:4],sch=sch)
def hdr(n,val,pins,xy,labels,sch,style):
    part('J'+str(n),val,'Connector_PinHeader_2.54mm:PinHeader_'+style+'_P2.54mm_Vertical',pins,xy,'Header'+style,labels,'2.54 mm vertical',sch=sch)
def term(n,val,pins,xy,labels,sch,num):
    part('J'+str(n),val,'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-'+str(num)+'-5.08_1x0'+str(num)+'_P5.08mm_Horizontal',pins,xy,'Terminal'+str(num),labels,'5.08 mm horizontal','Phoenix Contact MKDS 1,5/'+str(num)+'-5,08',sch)
# PCB dimensions in mm. Drawing coordinates in 1.27 mm.
W=106;H=68
hdr(1,'NUCLEO-F401RE','V3V3 GND SCK GND MOSI SYNC_N RNG0 RNG1 ARM FB_N V5 GND',(8,27),'3V3 GND SCK GND SDI CS_N A0 A1 ARM FB_N 5V GND',(55,68),'2x06')
term(2,'POWER','VP GND VN',(25,62),'+16V COM -16V',(55,109),3)
term(3,'OUTPUT','OUT GND',(89,62),'HI LO',(425,213),2)
hdr(4,'ARM LINK','V5 COIL_P',(88,13),'5V COIL+',(330,188),'1x02')
part('U1','AD5683RBRMZ','Package_SO:MSOP-10_3x3mm_P0.5mm','V3V3 V3V3 V3V3 GND GND SCK SYNC_N MOSI VREF DAC',(24,28),'AD5683R','VDD VLOGIC ~{RESET} ~{LDAC} GND SCLK ~{SYNC} SDI VREF VOUT','VLOGIC option only / MSOP-10','AD5683RBRMZ',(158,66))
cap(1,'100n','V3V3',(19,26,180),(140,99))
cap(2,'100n','V3V3',(19,29,180),(140,115))
cap(3,'4u7','V3V3',(19,21,180),(140,131),'X7R 16V')
cap(4,'10n','VREF',(29,29),(212,99),'C0G 25V')
r(1,'10k','V3V3 SYNC_N',(19,35,90),(135,153))
r(2,'1k','DAC LP1',(29,23),(254,53))
r(3,'1k','LP1 FILT',(35,23),(311,53))
cap(5,'6n8','LP1',(32,18,90),(254,71),'C0G 25V 2%')
cap(6,'6n8','FILT',(38,18,90),(311,71),'C0G 25V 2%')
def op(n,ms,ps,o,xy,sch):
    part('U'+str(n),'OPA189','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','- '+ms+' '+ps+' VN - '+o+' VP -',xy,'OPA189','NC IN- IN+ V- NC OUT V+ NC','SOIC-8 / 36V','OPA189ID',(sch))
op(2,'SUM','FILT','SPAN',(43,23),(396,66))
pr='0.05% / <=10ppm/K thin film'
r(4,'10k','VREF SUM',(36,28),(276,105),pr)
r(5,'15k','SUM GND',(38,13,90),(276,122),pr)
r(6,'30k','SUM SPAN',(43,17),(276,139),pr)
cap(7,'100n','VP',(48.5,20),(384,105))
cap(8,'100n','VN',(40,28.5,-90),(384,122))
r(7,'9k09','SPAN DIV10',(52,25),(50,201),pr)
r(8,'909','DIV10 DIV100',(54,29,180),(50,217),pr)
r(9,'90R9','DIV100 DIV1K',(52,33),(50,233),pr)
r(10,'10R','DIV1K GND',(52,37),(50,249),pr)
part('U3','TMUX6104','Package_SO:TSSOP-14_4.4x5mm_P0.65mm','RNG0 MUX_EN VN DIV1K DIV100 SEL - - - SPAN DIV10 VP GND RNG1',(61,32),'TMUX6104','A0 EN VSS S1 S2 D NC NC NC S4 S3 VDD GND A1','TSSOP-14 / PW','TMUX6104PWR',(163,219))
cap(9,'100n','VP',(67,30),(143,260))
cap(10,'100n','VN',(56,24,-90),(143,276))
r(11,'100k','RNG0 GND',(51,46),(54,271))
r(12,'100k','RNG1 GND',(51,50),(54,287))
r(13,'10k','V3V3 MUX_EN',(55,42),(154,295))
op(4,'NFB','SEL','DRV',(76,35),(256,213))
r(14,'10k','NFB GND',(71,31,90),(254,250),pr)
r(15,'10k','NFB DRV',(76,29),(254,267),pr)
cap(11,'100n','VP',(82,32),(258,284))
cap(12,'100n','VN',(73,41,-90),(258,300))
r(16,'47R','DRV ISO',(84,37),(331,232),'1% pulse-rated')
part('K1','G6K-2P-Y DC5','Relay_THT:Relay_DPDT_Omron_G6K-2P-Y',dict(zip('A1 A2 11 12 14 21 22 24'.split(),'COIL_P COIL_N OUT BLEED ISO GND - FB_N'.split())),(90,36),'G6K','COIL+ COIL- COM1 NC1 NO1 COM2 NC2 NO2','DPDT 5V non-latching / THT','Omron G6K-2P-Y DC5',(383,196))
r(17,'10k','BLEED GND',(85,43,180),(331,249))
r(18,'4k7','V3V3 FB_N',(14,43,-90),(407,253))
r(19,'1k','ARM GATE',(84,20),(325,156))
r(20,'47k','GATE GND',(88,24,-90),(394,166))
part('Q1','AO3400A','Package_TO_SOT_SMD:SOT-23','GATE GND COIL_N',(93,23),'NMOS','G S D','30V N-MOSFET','AO3400A',(396,142))
part('D1','1N4148W','Diode_SMD:D_SOD-123','COIL_P COIL_N',(93,30),'Diode','K A','SOD-123','1N4148W',(395,235))
cap(13,'4u7','VP',(25,52),(51,138),'X7R 50V','1210_3225Metric')
cap(14,'4u7','VN',(35,52,180),(51,155),'X7R 50V','1210_3225Metric')
cap(15,'10u','V5',(82,14,180),(393,118),'X7R 16V','1206_3216Metric')
for i,(net,x,y) in enumerate([('GND',12,12),('VREF',29,35),('DAC',25,17),('FILT',33,13),('SPAN',50,14),('SEL',65,39),('DRV',83,26),('OUT',91,51),('VP',20,52),('VN',40,52)],1):
    part('TP'+str(i),net,'TestPoint:TestPoint_Pad_D1.5mm',net,(x,y),'TP','TP','Bare copper test pad',sch=(25+26*((i-1)%5),312+8*((i-1)//5)))
for i,(x,y) in enumerate([(4,4),(W-4,4),(4,H-4),(W-4,H-4)],1):
    part('H'+str(i),'M3','MountingHole:MountingHole_3.2mm_M3',{},(x,y),'Mount',spec='3.2 mm NPTH',sch=(177+i*29,318))

# Integrated controller, power and local controls. Positions in mm from the top left.
W,H=148,92
del parts['J1'],parts['J2']
for c in parts.values():
    x,y,*a=c['xy']
    c['xy']=(x+42,y,*a)
for ref,pos in dict(H1=(4,4),H2=(144,4),H3=(4,88),H4=(144,88),J3=(132,86),K1=(136,36),
  R16=(127.5,37),R17=(130,45,180),C13=(49,62),C14=(50,69,180),TP9=(54,62),TP10=(55,69),
  TP8=(135,61),TP1=(55,12),R18=(55,39,-90),R13=(99,45),R11=(91,47),R12=(91,51)).items():
    parts[ref]['xy']=pos
parts['R16'].update(fp='Resistor_SMD:R_2512_6332Metric',val='470R',spec='1% 2512 >=1 W pulse rated',mpn='Vishay CRCW2512470RFKEG')
parts['R13'].update(nets={'1':'MUX_EN','2':'GND'},val='100k')
parts['J3']['mpn']='Phoenix Contact 1715721'
parts['J4']['mpn']='Samtec TSW-102-07-G-S + 2.54 mm shunt'
# USB-C power sink. Shell is bonded to board common.
part('J1','USB-C POWER','Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal',
 dict(zip('A5 A9 A12 B5 B9 B12 SH'.split(),'CC_A USB5 GND CC_B USB5 GND GND'.split())),(14,88.6),'TypeC','CC1 VBUS GND CC2 VBUS GND CASE','5 V power sink only','GCT USB4125-GF-A')
r(21,'5k1','CC_A GND',(10,81),None)
r(22,'5k1','CC_B GND',(18,81,180),None)
cap(16,'1u','USB5',(12,76),None,'X7R 16V')
part('U5','TPS22918DBVR','Package_TO_SOT_SMD:SOT-23-6','USB5 GND USB5 START V5 V5',(18,75),'LoadSwitch','VIN GND ON CT QOD VOUT','Inrush slew control','TPS22918DBVR')
cap(17,'4n7','START',(23,78),None,'C0G 25V')
cap(18,'10u','V5',(23,72),None,'X7R 16V','1206_3216Metric')
part('F1','T500mA','Fuse:Fuse_1206_3216Metric','V5 DC_IN',(26,64),'Fuse','IN OUT','Time lag 0.5 A 1206','Littelfuse 0468.500NRHF')
cap(19,'10u','DC_IN',(32,61),None,'X7R 16V','1206_3216Metric')
part('PS1','TMR 1-0523','Converter_DCDC:Converter_DCDC_TRACO_TMR-1-xxxx_Dual_THT',
 dict(zip('1 2 4 5 6'.split(),'GND DC_IN VP_RAW GND VN_RAW'.split())),(31,66),'TMR','VIN- VIN+ +15V COM -15V','5 V in, dual 15 V 33 mA; COM tied to GND','TRACO TMR 1-0523')
r(23,'4R7','VP_RAW VP',(39,61),None)
r(24,'4R7','VN_RAW VN',(44,61),None)
part('U6','AP2112K-3.3','Package_TO_SOT_SMD:SOT-23-5','V5 GND V5 - V3V3',(16,57),'LDO','VIN GND EN NC VOUT','3.3 V linear regulator','AP2112K-3.3TRG1')
cap(20,'4u7','V5',(11,56,180),None,'X7R 16V')
cap(21,'4u7','V3V3',(21,56),None,'X7R 16V')
part('Y1','8 MHz CMOS','Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm','V3V3 GND CLK8 V3V3',(22,33),'CLK','OE GND OUT VDD','3.3 V CMOS HSE bypass','Abracon ASE-8.000MHZ-L-C-T')
cap(22,'100n','V3V3',(17.5,32,180),None)
cpu='VBAT PC13 PC14 PC15 PH0 PH1 NRST PC0 PC1 PC2 PC3 VSSA VDDA PA0 PA1 PA2 PA3 VSS VDD PA4 PA5 PA6 PA7 PC4 PC5 PB0 PB1 PB2 PB10 VCAP1 VSS VDD PB12 PB13 PB14 PB15 PC6 PC7 PC8 PC9 PA8 PA9 PA10 PA11 PA12 PA13 VSS VDD PA14 PA15 PC10 PC11 PC12 PD2 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 VSS VDD'
assign={'VBAT':'V3V3','VSS':'GND','VDD':'V3V3','VSSA':'GND','VDDA':'VDDA','VCAP1':'VCAP','PH0':'CLK8',
 'NRST':'NRST','PA0':'S_MONP','PA1':'S_MONN','PA2':'TX','PA3':'RX','PA5':'SCK','PA6':'MUX_EN','PA7':'MOSI',
 'PB10':'FB_N','PB12':'KEY_OUT','PC6':'KEY_MODE','PC7':'KEY_STEP','PC8':'KEY_DOWN','PC9':'KEY_UP','PA8':'ARM',
 'PA13':'SWDIO','PA14':'SWCLK','PB4':'RNG0','PB5':'RNG1','PB6':'SYNC_N','BOOT0':'BOOT0','PB8':'OLED_SCL','PB9':'OLED_SDA'}
part('U7','STM32F401RET6','Package_QFP:LQFP-64_10x10mm_P0.5mm',[assign.get(k,'-') for k in cpu.split()],(34,34),'STM32F401RE',cpu,'LQFP64 / 512 KB','STM32F401RET6')
for i,xy in enumerate([(29,43,90),(38.5,43,90),(43,30),(30,25,-90),(25,41,180)],23):cap(i,'100n','V3V3' if i!=27 else 'VDDA',xy,None)
cap(28,'4u7','VCAP',(34,43,90),None,'X7R 16V low ESR','1206_3216Metric')
cap(29,'4u7','V3V3',(36,25,-90),None,'X7R 16V')
cap(30,'1u','VDDA',(20,41,180),None,'X7R 16V')
r(25,'10R','V3V3 VDDA',(22,46),None)
r(26,'10k','BOOT0 GND',(27,21),None)
cap(31,'100n','NRST',(24,37,180),None)
r(27,'10k','V3V3 NRST',(18,37),None)
hdr(2,'SWD','V3V3 SWDIO GND SWCLK NRST',(45,15,-90),'VTREF DIO GND CLK RESET',None,'1x05')
hdr(5,'OLED 3V3','GND V3V3 OLED_SCL OLED_SDA',(11,14,-90),'GND 3V3 SCL SDA',None,'1x04')
hdr(6,'UART 3V3','GND TX RX',(7,42),'GND TX RX',None,'1x03')
for i in (2,5,6):parts['J'+str(i)]['mpn']='Samtec TSW-10'+str(len(parts['J'+str(i)]['nets']))+'-07-G-S'
r(28,'4k7','V3V3 OLED_SCL',(16,21),None)
r(29,'4k7','V3V3 OLED_SDA',(21,21),None)
cap(32,'1u','V3V3',(10,21),None,'X7R 16V')
# Rail monitors: ADC0 = VP/11 ; ADC1 = (10*V3V3 + VN)/11.
for i,(v,n,xy) in enumerate([('100k','VP S_MONP',(41,53)),('10k','S_MONP GND',(35,53)),('100k','VN S_MONN',(41,57)),('10k','S_MONN V3V3',(35,57))],30):
    r(i,v,n,xy,None,'0.1% 25ppm/K')
cap(33,'10n','S_MONP',(29,53),None)
cap(34,'10n','S_MONN',(29,57),None)
for j,(s,n) in enumerate(zip(['MODE','STEP','MINUS','PLUS','OUT'],['MODE','STEP','DOWN','UP','OUT'])):
    part('SW'+str(j+1),s,'Button_Switch_THT:SW_PUSH_6mm_H4.3mm','KEY_'+n+' GND',(57+14*j,81),'KEY','KEY COM','6x6 mm 4.3 mm SPST NO pitch 6.5 by 4.5','Omron B3F-1000')
for i,(net,x,y) in enumerate([('USB5',7,74),('V5',27,72),('V3V3',14,49),('S_MONP',46,52),('S_MONN',47,56)],11):
    part('TP'+str(i),net,'TestPoint:TestPoint_Pad_D1.5mm',net,(x,y),'TP','TP','Bare copper test pad')


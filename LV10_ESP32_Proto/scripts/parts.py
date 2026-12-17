"""Build order list and pin table from the exported KiCad netlist, compare with firmware."""
import csv,re
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET
from release import base,name,fab,tests,doc
tree=ET.parse(tests/'nets.xml')
comp={c.get('ref'):c for c in tree.findall('./components/comp')}
cfg=(base/'04_Firmware/include/config.h').read_text(encoding='utf8')
pins={key:int(no) for key,no in re.findall(r'constexpr int\s+PIN_(\w+)\s*=\s*(\d+);',cfg)}
data={(n.get('ref'),n.get('pin')):(net.get('name').lstrip('/'),n.get('pinfunction','').split('_')[0])
      for net in tree.findall('./nets/net') for n in net}
def write(p,rows):
    with p.open('w',newline='',encoding='utf-8-sig') as f:
        csv.writer(f,quoting=csv.QUOTE_ALL).writerows(rows)
    with p.open(encoding='utf-8-sig') as f:
        check=list(csv.reader(f))
    assert len(check)==len(rows) and all(len(row)==len(rows[0]) for row in check)
spec={
 '5V_IN':('J1.1 positive, J1.2 GND. Input via D4 and F1','Phoenix Contact MKDS 1,5/2-5,08',3000),
 'OUT_HI_LO':('J7.1 HI, J7.2 LO (common GND)','Phoenix Contact MKDS 1,5/2-5,08',3000),
 '+/-24V_EXT':('Optional. External supply only with PS1 removed','Phoenix Contact MKDS 1,5/3-5,08',4500),
 'ESP32_LEFT':('2.54 mm female header, EN to VIN','1x15 socket',2500),
 'ESP32_RIGHT':('2.54 mm female header, GPIO23 to 3V3','1x15 socket',2500),
 'OLED_0.96_I2C':('2.54 mm GND 3V3 SCL SDA, wired display','1x4 socket',1000),
 'ARM_LINK':('2.54 mm OPEN at first power up','1x2 header plus removable shunt',1000),
 'VIN_LINK':('2.54 mm OPEN when using USB with J1','1x2 header plus removable shunt',1000),
 'EC11_ENCODER':('20 mm shaft with push switch, check MP tabs against slots','ALPS EC11E vertical with switch',12000),
 'A0524S-2WR3':('5 V to dual +/-24 V, 2 W. Omit when powering via J2','MORNSUN A0524S-2WR3',45000),
 'G5V-2 DC5':('DPDT 5 V standard coil, 1 mm holes','Omron G5V-2 DC5',18000),
 'LM4040BIM3-2.5':('Shunt 2.500 V. 1 K, 2 A, 3 NC','TI LM4040BIM3-2.5/NOPB',12000),
 'MCP4922-E/SL':('2 x 12-bit, 1x, external reference','Microchip MCP4922-E/SL',42000),
 'OPA2192ID':('Dual SOIC-8, supply 4.5 to 36 V total','TI OPA2192ID',None),
 'LM317T/NOPB':('Positive adjustable. 1 ADJ, 2 OUT/tab, 3 IN','TI LM317T/NOPB',None),
 'LM337T/NOPB':('Negative adjustable. 1 ADJ, 2 IN/tab, 3 OUT','TI LM337T/NOPB',None),
 'AO3400A':('Logic NMOS. 1 G, 2 S, 3 D','AOS AO3400A',1500),
 'B340A-13-F':('Schottky 3 A, 40 V SMA','Diodes Inc. B340A-13-F',None),
 'SS14':('Schottky 1 A 40 V','SS14 SMA',1000),
 '1N4148W':('Coil flyback','1N4148W SOD-123',500),
 'SMBJ28A':('Unidirectional TVS 28 V','SMBJ28A',None),
 'SMBJ18CA':('Bidirectional TVS 18 V, characterize leakage at low signal','SMBJ18CA',3000),
 'GREEN':('Power indicator','Green LED 0805',500),
 'RED_OUT':('K3 coil indicator','Red LED 0805',500),
 '1.1A PTC':('PPTC 1.1 A hold at room temperature, 16 V','Littelfuse 1206L110/16',None),
 '10uH':('>=200 mA, check DCR and saturation','10 uH 1210',2500),
 '600R@100MHz':('600 ohm at 100 MHz, >=200 mA','Ferrite bead 0805',1000),
 '10uF/50V':('Radial D6.3 P2.50, 105 C. C2 and C4 positive to GND','Al electrolytic 10 uF 50 V',None),
 '100nF':('50 V X7R','100 nF 0805',300),
 '10uF':('X7R/X5R >=16 V. Check capacitance under DC bias','10 uF 0805',None),
 '4.7uF':('X7R >=35 V. Check capacitance at 16.5 V','4.7 uF 0805',1000),
 '3.3nF_C0G':('C0G 50 V 5% or better','3.3 nF 0805',800),
 '1.5nF_C0G':('C0G 50 V 5% or better','1.5 nF 0805',800),
 '10pF_C0G':('C0G 50 V 5% or better','10 pF 0805',600),
 '47R_1206_0.5W':('1% pulse rated','47 ohm 0.5 W 1206',500),
 '118R 0.1%':('0.1%, <=25 ppm/K','118 ohm 0.125 W 0805',None),
 '1k43 0.1%':('0.1%, <=25 ppm/K, nominal loss 0.16 W','1.43 kohm 0.5 W 1206',None),
}
order=list(csv.DictReader((fab/(name+'_CPL.csv')).open(encoding='utf-8-sig')))
byval=defaultdict(list)
for row in order:
    ref,val=row['Ref'],row['Val']
    footprint=comp[ref].findtext('footprint')
    if ref.startswith('R') and val not in spec:
        precision='0.1%' in val
        spec[val]=('0.1% <=25 ppm/K' if precision else '1%',val.split('_')[0]+' 0.125 W 0805',2500 if precision else 300)
    mount='THT' if ref.startswith(('K','J','SW','PS')) or ref in ['U4','U5','C1','C2','C3','C4'] else 'SMD'
    byval[(val,footprint,mount)].append(ref)
rows=[['Refs','Qty','Value','Footprint','Specification','Part','Est_Unit_VND','Est_Total_VND','Assembly']]
for (val,footprint,mount),refs in byval.items():
    detail,part,unit=spec[val]
    rows.append([', '.join(refs),len(refs),val,footprint,detail,part,unit,unit*len(refs) if unit else None,mount])
assert sum(x[1] for x in rows[1:])==len(order)==103
rows.extend([
 ['ESP32_MOD',1,'ESP32 DevKit V1','J3 + J4','30P, row spacing 25.4 mm, GPIO17 available','WROOM-32 4 MB',85000,85000,'Module'],
 ['OLED_MOD',1,'SSD1306','Cable to J5','128x64 I2C 3.3 V, 0x3C or 0x3D','0.96 inch SSD1306 module with cable',45000,45000,'Module'],
 ['PCB_2L',1,'LV10 v1.1','140 x 90 mm','FR4, 1.6 mm, 2 layers','Bare PCB',30000,30000,'PCB']])
write(fab/'BOM.csv',rows)
subtotal=sum(x[7] or 0 for x in rows[1:])
missing=', '.join(x[0] for x in rows[1:] if not x[7])
smd=sum(x[1] for x in rows[1:] if x[-1]=='SMD')
(fab/'BOM_ChiPhi_VN.md').write_text(f"""# LV10 v1.1 · Vật tư cho một bo

[BOM](BOM.csv) gồm 103 vị trí trên CPL, trong đó có {smd} SMD và {103-smd} xuyên lỗ. Ngoài ra có một DevKit, một OLED nối dây và PCB. Bốn lỗ gá và năm test pad nằm trên PCB. Chọn bản lắp PS1 trong danh sách mặc định. Nếu dùng nguồn đối xứng ngoài qua J2, bỏ PS1.

**Tạm tính phần có đơn giá là {subtotal:,} đ.** Giá tham khảo lấy từ hồ sơ cũ cho các dòng cùng chủng loại, chưa có báo giá mới. Các ô trống chưa được tính vào số trên. Cần báo giá cho {missing}. Chưa tính công lắp, phí vận chuyển, nguồn bàn và hiệu chuẩn.

Cột Footprint dùng tên thư viện KiCad. Các trường có dấu phẩy được đặt trong ngoặc kép. [CPL]({name}_CPL.csv) dùng gốc góc trên trái, Y âm xuống dưới, mọi linh kiện ở mặt trên. Đây là tọa độ neo footprint của KiCad. Với lắp máy cần xác nhận tâm gắp, góc xoay, mã hàng và hướng chân 1 theo thư viện của xưởng, đặc biệt đầu nối và linh kiện THT.

U4 và U5 cùng vỏ nhưng chân khác nhau. Xác nhận đúng nhà sản xuất, biến thể và dung sai trước khi mua. Dùng đúng module hai đầu ra và đúng relay đã ghi. Xem [hướng dẫn](../02_Ho_so/HuongDan_LV10_ESP32_Proto.md).
""".replace(f'{subtotal:,}',f'{subtotal:,}'.replace(',','.')),encoding='utf8')
notes={'DEV_VIN':'J8 disconnected when USB and J1 present','RLY_OUT_EN':'GPIO17 on J4.9, K3 requires J6','OUT_FB_N':'K3 second pole, LOW when energized, R26 pull-up','DAC_CS_N':'Active LOW with R32 pull-up','DAC_LDAC_N':'Active LOW, not MISO','EXT_P':'External +24 V only when PS1 absent','EXT_N':'External -24 V only when PS1 absent','Net-(D4-A)':'J1 regulated input 5.2 V via D4 and F1','OUT_HI':'High impedance load only','GND':'Common, also USB and output LO','K3_COIL_P':'J6 normally open','Net-(F2-Pad1)':'PPTC F2 towards +5 V'}
pinrows=[['Connector','Pin','Label','Net_Name','Direction','Function_Notes']]
seen={}
for ref in ['J'+str(i) for i in range(1,9)]+['TP'+str(i) for i in range(1,6)]:
    for (r,p),(n,fn) in sorted(data.items(),key=lambda row:int(row[0][1]) if row[0][1].isdigit() else 0):
        if r!=ref:continue
        nc=n.startswith('unconnected-')
        if ref in ['J3','J4']:
            label=fn.replace('IO','GPIO')
            if n in pins:seen[n]=int(fn[2:])
        else:
            label={'J1':['VIN','GND'],'J2':['+24 V','COM','-24 V'],'J5':['GND','3V3','SCL','SDA'],'J6':['+5V','ARM'],'J7':['HI','LO'],'J8':['DEV_VIN','F2']}.get(ref,[n])[int(p)-1]
        dr='NC' if nc else 'Test' if ref.startswith('TP') else 'Link' if ref in ['J6','J8'] else 'IO' if n.startswith('OLED') else 'Input' if n.startswith(('OUT_FB','ENC')) else 'Output' if n in pins or n=='OUT_HI' else 'Power'
        pinrows.append([ref,p,label,'NC' if nc else n,dr,notes.get(n,'')])
assert seen==pins and len(pins)==13,(pins,seen)
write(doc/'Pinout.csv',pinrows)
print('PASS',len(order),'positions',smd,'SMD',len(rows)-1,'BOM groups,',subtotal,'VND partial;',len(pins),'GPIO verified')

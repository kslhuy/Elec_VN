"""Generate purchasing BOMs for S3, checking each footprint against the KiCad netlist and CPL."""
from pathlib import Path
import csv
import re
import xml.etree.ElementTree as ET
from collections import defaultdict

root=Path(__file__).resolve().parents[1]
fab=root/'06_San_xuat'
xml=ET.parse(root/'05_Kiem_tra/nets.xml')
components={p.get('ref'):(p.findtext('value'),p.findtext('footprint'))for p in xml.findall('components/comp')}
physical={k for k in components if not k.startswith(('H','TP'))}
with (fab/'LV10_S3_CPL.csv').open(encoding='utf-8-sig') as f:
    cpl=list(csv.DictReader(f))
assert len(cpl)==len(physical) and {r['Ref']for r in cpl}==physical
mon={'U8','U9'}|{f'R{i}' for i in range(42,48)}|{f'C{i}' for i in range(38,42)}
assert mon<=physical
links={
 'U2':'https://www.digikey.vn/en/products/detail/microchip-technology/MCP4922-E-SL/716258',
 'U3':'https://www.digikey.vn/en/products/detail/texas-instruments/OPA2192ID/5405192',
 'U6':'https://www.digikey.vn/en/products/detail/espressif-systems/ESP32-S3-WROOM-1-N8/15200089',
 'U7':'https://www.digikey.vn/en/products/detail/texas-instruments/TLV1117LV33DCYR/2666520',
 'U9':'https://www.mouser.vn/vi/ProductDetail/Texas-Instruments/ADS1115IDGSR?qs=IK5e5L0zOXjKCJoVMhYO%2FQ%3D%3D',
 'F1':'https://www.digikey.vn/en/products/detail/littelfuse-inc/1206L150-12SLYR/3593826',
 'K1':'https://www.digikey.vn/en/products/detail/aratas-formerly-omron-components/G5V-2-DC5/87819',
 'PS1':'https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf',
 'TFT':'https://hshop.vn/man-hinh-cam-ung-dien-tro-lcd-tft-2-8-inch-ili9341-spi-interface',
 'EC11':'https://robocon.vn/detail/bt71-cong-tac-encoder-vo-cap-ec11.html',
 'HI, LO':'https://caka.vn/jack-bap-chuoi-4mm-cai',
}
links['U8']=links['U3']
spec={
 '5V_IN':('Phoenix Contact MKDS 1,5/2-5,08','J1.1 dương, J1.2 GND'),
 'OUT_HI_LO':('Phoenix Contact MKDS 1,5/2-5,08','J7.1 HI, J7.2 LO'),
 '+/-24V_EXT':('Phoenix Contact MKDS 1,5/3-5,08','DNP. Chỉ dùng nguồn ngoài ±24 V khi bỏ PS1'),
 'UART 3V3':('Header đực 1×3','2,54 mm, UART mức 3V3'),
 'ILI9341 SPI':('Header đực 1×8','2,54 mm. Ghép đúng chân theo tên tín hiệu'),
 'I2C 3V3':('Header đực 1×4','2,54 mm, dịch vụ I²C'),
 'ARM_LINK':('Header đực 1×2','2,54 mm, dây đến công tắc ARM, không cắm jumper'),
 'CONTROLS':('Header đực 1×6','2,54 mm, EC11 và OUTPUT'),
 'RESET_N':('Nút nhấn thường hở','6 × 6 mm, H4,3'),
 'BOOT_N':('Nút nhấn thường hở','6 × 6 mm, H4,3'),
 'A0524S-2WR3':('Mornsun A0524S-2WR3','Đầu vào 5 V, hai đầu ra ±24 V, 2 W. Kiểm tra sơ đồ chân'),
 'G5V-2 DC5':('Omron G5V-2 DC5','DPDT cuộn 5 V bản thường'),
 'LM4040BIM3-2.5':('TI LM4040BIM3-2.5/NOPB','Tham chiếu 2,500 V, 1 K, 2 A, 3 NC'),
 'MCP4922-E/SL':('Microchip MCP4922-E/SL','DAC kép 12 bit SOIC-14'),
 'OPA2192ID':('TI OPA2192ID','Op-amp kép SOIC-8'),
 'LM317T/NOPB':('TI LM317T/NOPB','TO-220 dương, tab OUT'),
 'LM337T/NOPB':('TI LM337T/NOPB','TO-220 âm, tab IN'),
 'ESP32-S3-WROOM-1-N8':('Espressif ESP32-S3-WROOM-1-N8','Module anten PCB, 8 MB flash, hàn SMD cả pad GND dưới đáy'),
 'TLV1117LV33DCY':('TI TLV1117LV33DCYR','SOT-223, 3,3 V, tab OUT. Kiểm tra nhiệt'),
 'ADS1115IDGSR':('TI ADS1115IDGSR','VSSOP-10 DGS, bước 0,5 mm. IC rời'),
 'AO3400A':('AOS AO3400A','NMOS 1 G, 2 S, 3 D'),
 'B340A-13-F':('Diodes Inc. B340A-13-F','Schottky 3 A, 40 V SMA'),
 'SS14':('SS14','Schottky 1 A 40 V SMA'),
 '1N4148W':('1N4148W','Dập xung cuộn relay, SOD-123'),
 'SMBJ28A':('SMBJ28A','TVS một chiều 28 V'),
 'SMBJ18CA':('SMBJ18CA','TVS hai chiều 18 V, kiểm tra rò đầu ra'),
 'GREEN':('LED xanh lá','0805'),
 'RED_OUT':('LED đỏ','0805, báo cuộn K3'),
 '1.5A PTC':('Littelfuse 1206L150/12SLYR','PPTC 1206, Ihold 1,5 A, 12 V. Kiểm tra giảm dòng theo nhiệt độ'),
 '10uH':('Cuộn cảm 10 µH','1210, ≥200 mA, kiểm DCR và bão hòa'),
 '600R@100MHz':('Ferrite bead 600 Ω @ 100 MHz','0805, ≥200 mA'),
 '10uF/50V':('Tụ hóa 10 µF 50 V','D6,3 P2,5 mm, 105 °C. C2 và C4 cực dương về GND'),
 '100nF':('Tụ 100 nF','50 V X7R'),
 '10uF':('Tụ 10 µF','X7R/X5R ≥16 V, kiểm tra suy giảm điện dung DC'),
 '1uF':('Tụ 1 µF','X7R ≥16 V'),
 '10nF':('Tụ 10 nF','C0G 50 V'),
 '4.7uF':('Tụ 4,7 µF','X7R ≥35 V, kiểm tra điện dung tại 16,5 V'),
 '3.3nF_C0G_1%':('Tụ 3,3 nF','C0G 50 V ±1%'),
 '1.5nF_C0G_1%':('Tụ 1,5 nF','C0G 50 V ±1%'),
 '10pF_C0G':('Tụ 10 pF','C0G 50 V ±5%'),
 '47R_1206_0.5W':('Điện trở 47 Ω','1%, 1206 chịu xung, 0,5 W'),
 '1k43 0.1%':('Điện trở 1,43 kΩ','0,1%, ≤25 ppm/K, 1206 công suất 0,5 W'),
}

groups=defaultdict(list)
for pos in cpl:
    ref=pos['Ref']
    value,fp=components[ref]
    assert (value,fp.split(':')[-1])==(pos['Val'],pos['Package']),ref
    if ref.startswith('R') and value not in spec:
        tol=('0,05%, ≤25 ppm/K' if '0.05%' in value else '0,1%, ≤25 ppm/K' if '0.1%' in value else '1%')
        spec[value]=('Điện trở '+re.split('[_ ]',value)[0],tol+', 0805 0,125 W')
    style='THT' if ref.startswith(('K','J','SW','PS')) or ref in ['U4','U5','C1','C2','C3','C4'] else 'SMD'
    group='MON' if ref in mon else 'DNP' if ref=='J2' else 'CORE'
    groups[(group,style,value,fp)].append(ref)
bom=[]
for (group,style,value,fp),refs in sorted(groups.items()):
    part,note=spec[value]
    bom.append([group,style,', '.join(refs),len(refs),0 if group=='DNP' else len(refs),value,fp,part,note,links.get(refs[0],'')])
def add(ref,n,part,size,note='',group='PANEL'):
    bom.append([group,'External',ref,n,n,part,size,part,note,links.get(ref,'')])
add('PCB',1,'LV10 S3 v2.0','FR4 140 × 90 × 1,6 mm','4 lớp, chốt stack-up, stencil pad bụng U6 và Gerber với xưởng','CORE')
add('TFT',1,'TFT ILI9341 2,8 inch SPI 320×240','86 × 50 mm','VCC 3,3 V, logic 3,3 V, LED có hạn dòng. Kiểm lỗ 80 × 44 mm')
add('EC11',1,'Encoder EC11 nhấn 5 chân','M7, trục 6 mm','Dùng 4 cạnh mỗi nấc')
add('DIAL',1,'Núm cho EC11','Ø30, trục 6 mm','Chừa hành trình nhấn')
add('OUTPUT',1,'Nút nhấn nhả NO','M12','Không tự giữ')
add('ARM',1,'Công tắc gạt SPST','M6','Đóng ở ARM, mở ở SAFE')
add('HI, LO',2,'Cọc banana cách điện 4 mm','Lỗ Ø8,3 mm','1 đỏ 1 đen, dây rời, khoảng cách 22 mm')
add('JACK',1,'Jack DC tâm dương','5,5 × 2,1 mm, lỗ Ø8,3 mm','Chọn loại chịu ≥2 A')
add('CABLE',1,'Bộ dây và đầu cái 2,54 mm','2, 3, 6, 8 chân','Ghép theo tên chân, dây đầu ra xoắn đôi, bọc co nhiệt')
add('CASE',1,'Vỏ cách điện 3 phần','210 × 146 × 82 mm','Khay, nắp, tấm trước tháo rời và nhãn')
add('FEET',4,'Chân cao su','Cao hơn đầu vít đáy')
add('FIX',1,'Bộ vít M3 và đệm cách điện','4 vít khoảng 22 mm PCB, 4 vít 8 mm nắp','4 insert M3, 4 đai ốc PCB, thêm 4 vít và đệm theo TFT')
add('SUPPLY',1,'Nguồn ổn áp giới hạn dòng','5,2 V DC, dự trù 2 A','Kiểm tra điện áp đến PS1 và nhiệt','TOOLS')
add('PROGRAM',1,'USB–UART 3,3 V','GND, TX, RX','Chỉ nối 3 dây tín hiệu, không cấp nguồn qua UART','TOOLS')
def write(name,rows):
    with (fab/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,quoting=csv.QUOTE_ALL)
        w.writerow('Group Assembly Refs Qty FitQty Value Footprint Part Specification Link'.split())
        w.writerows(rows)
    with (fab/name).open(encoding='utf-8-sig')as f:
        assert sum(1 for _ in csv.DictReader(f))==len(rows)
write('BOM.csv',bom)
for variant in ['Core','With_MON']:
    subset=[r for r in bom if r[0] in (['CORE'] if variant=='Core' else ['CORE','MON']) and r[1]!='External']
    assert sum(r[3] for r in subset)==len(cpl)-1-(len(mon) if variant=='Core' else 0)
    write('BOM_'+variant+'.csv',subset)
    print(variant,[(s,sum(r[3]for r in subset if r[1]==s))for s in ('SMD','THT')])
print('PASS',len(cpl),'CPL positions,',len(bom),'purchasing groups')

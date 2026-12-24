"""Cross-check firmware constants against the S3 pin map and exported KiCad nets."""
from pathlib import Path
import re,csv,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
if not __debug__: raise RuntimeError('Run with assertions enabled')
tests=root/'05_Kiem_tra'
nets=ET.parse(tests/'nets.xml').findall('nets/net')
mapping={}
for n in nets:
    for node in n.findall('node'):
        p=node.get('ref')+'.'+node.get('pin')
        assert p not in mapping,p
        mapping[p]=(n.get('name').lstrip('/'),node.get('pinfunction',''))
cfg=(root/'04_Firmware/include/config.h').read_text(encoding='utf8')
gpio={k:int(v) for k,v in re.findall(r'\b((?:PIN_|TFT_|UART_)\w+)\s*=\s*(\d+)',cfg)}
spec="""
PIN_DAC_MOSI 11 19 SDI_SRC R36.1 DAC_MOSI R36.2 U2.5
PIN_DAC_SCK 12 20 CLK_SRC R35.1 DAC_SCK R35.2 U2.4
PIN_DAC_CS_N 10 18 DAC_CS_N U2.3
PIN_DAC_LDAC_N 13 21 DAC_LDAC_N U2.8
PIN_I2C_SDA 8 12 SDA J5.4,U9.9
PIN_I2C_SCL 9 17 SCL J5.3,U9.10
PIN_ENC_A 1 39 ENC_A J8.2
PIN_ENC_B 2 38 ENC_B J8.3
PIN_ENC_SW 18 11 ENC_SW J8.4
PIN_RLY_X1 14 22 RLY_X1 R7.1 Net-(Q1-G) R7.2 Q1.1
PIN_RLY_DIV10 15 8 RLY_DIV10 R8.1 Net-(Q2-G) R8.2 Q2.1
PIN_RLY_OUT_EN 16 9 RLY_OUT_EN R9.1 Net-(Q3-G) R9.2 Q3.1
PIN_OUT_FB_N 17 10 OUT_FB_N K3.9
PIN_OUTPUT_KEY 21 23 OUT_KEY J8.5
TFT_SCK 6 6 LCD_CLK R37.1 TFT_SCK R37.2 J4.7
TFT_MOSI 7 7 LCD_DATA R38.1 TFT_MOSI R38.2 J4.6
TFT_CS 5 5 TFT_CS_N J4.3
TFT_DC 4 4 TFT_DC J4.5
UART_TX 43 37 TXD J3.2
UART_RX 44 36 RXD J3.3
"""
rows=[]
for line in spec.strip().splitlines():
    k,g,p,net,dest,*via=line.split()
    assert gpio[k]==int(g),(k,g,gpio[k])
    pad='U6.'+p
    function={'44':'RXD0','43':'TXD0'}.get(g,'IO'+g)
    assert mapping[pad]==(net,function+'_'+p),(pad,mapping[pad])
    for pin in dest.split(','): assert mapping[pin][0]==net,pin
    if via:
        after,far,end=via
        assert mapping[far][0]==mapping[end][0]==after,(far,end)
        assert far.split('.')[0]==dest.split('.')[0]
    rows.append([k,int(g),pad,net,dest]+(via or ['','','']))
assert len(rows)==len(gpio)==len(set(gpio.values()))==20
ports=['Net-(D4-A) GND','EXT_P GND EXT_N','GND TXD RXD','+3V3 GND TFT_CS_N TFT_RST_N TFT_DC TFT_MOSI TFT_SCK +3V3',
       'GND +3V3 SCL SDA','+5V K3_COIL_P','OUT_HI GND','GND ENC_A ENC_B ENC_SW OUT_KEY GND']
headers={f'J{i}.{j}':s for i,a in enumerate(ports,1) for j,s in enumerate(a.split(),1)}
headers.update({f'TP{i}.1':s for i,s in enumerate('GND VREF_2V5 V_FILT V_DRV OUT_HI'.split(),1)})
assert {k:v[0] for k,v in mapping.items() if k.startswith(('J','TP'))}==headers
with (root/'02_Ho_so/Pinout.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['Firmware','GPIO','Pad','Net','To','Net after R','Other pad','Endpoint'])
    w.writerows(sorted(rows,key=lambda r:r[1]))
report=f'PASS {len(rows)} distinct firmware pins against U6 module numbers, pin functions and peripherals.\nPASS {len(headers)} connector and test point pins.\n'
(tests/'Pinout.txt').write_text(report+'\n'.join(f'{k:7s} {v}' for k,v in headers.items())+'\n',encoding='utf8')
print(report)

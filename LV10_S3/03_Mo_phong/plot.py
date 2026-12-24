"""Vietnamese report figure, all plotted values from CSV-generating sweeps."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageFont,ImageDraw

@lru_cache
def font(size,bold):
    return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',2*size)

def make_plot(freq,mv,base,summary,envelope,path):
    w,h=1460,898
    picture=Image.new('RGB',(w*2,h*2),'#f3f6f8')
    draw=ImageDraw.Draw(picture)
    ink='#122d42'
    soft='#425e70'
    grid='#dce6ec'
    blue='#196ab3'
    teal='#067a72'
    rust='#c6481c'
    def val(x,d=3):return f'{x:.{d}f}'.replace('.',',')
    def label(x,y,s,sz=20,color=ink,b=False,anchor='lm'):
        draw.text((2*x,2*y),s,fill=color,font=font(sz,b),anchor=anchor)
    def rect(x,y,r,b,c,radius=0):
        draw.rounded_rectangle((2*x,2*y,2*r,2*b),radius=2*radius,fill=c)
    def line(points,c,width=2):
        draw.line([(2*x,2*y)for x,y in points],fill=c,width=2*width)
    rect(0,0,w,125,ink)
    label(50,33,'LV10   /   ESP32-S3       •       NGSPICE    +    DDS    40 kS/s',18,'#66dccf',True)
    label(50,81,'Sai lệch biên độ từ 10 đến 2.000 Hz',38,'white',True)
    label(1410,83,'Mô phỏng    /    Chưa đo trên bo',21,'#d2e1eb',False,'rm')
    rect(32,151,914,795,'white',14)
    rect(938,151,1428,795,'white',14)
    label(61,191,'Dung sai hai tụ lọc ảnh hưởng nhiều ở cuối dải',26,ink,True)
    label(61,235,'Sai lệch tuyệt đối lớn nhất (%)   •   100 mV, 1 V và 10 V RMS   •   1 MΩ // 100 pF',18,soft)
    xl,xr,yt,yb=118,860,296,658
    X=lambda v:xl+(v-10)/1990*(xr-xl)
    Y=lambda v:yb-(yb-yt)*v/.8
    for v in [10,400,800,1200,1600,2000]:
        x=X(v)
        line([(x,yt),(x,yb)],grid,1)
        label(x,yb+25,f'{v:,}'.replace(',','.'),17,soft,False,'mm')
    for i in range(9):
        v=i*.1
        y=Y(v)
        line([(xl,y),(xr,y)],grid,1)
        label(xl-14,y,val(v,1),17,soft,False,'rm')
    for x in range(xl,xr-6,15):
        line([(x,Y(.5)),(x+7,Y(.5))],soft,2)
    label(xl+12,Y(.5)-18,'Mục tiêu 0,5%',17,soft,True)
    for curve,c in zip(envelope,[teal,rust]):
        line([(X(f),Y(e)) for f,e in zip(freq,curve)],c,3)
        label(xr-5,Y(curve[-1])-22,val(curve.max())+'%',18,c,True,'rm')
    label((xl+xr)/2,yb+58,'Tần số (Hz)',17,soft,False,'mm')
    for x,t,c in [(99,'C19 và C20 ±1%',teal),(370,'C19 và C20 ±5%',rust)]:
        line([(x,757),(x+31,757)],c,5)
        label(x+45,756,t,19,ink,True)
    label(969,191,'Ảnh hưởng của tải',26,ink,True)
    label(969,235,'Sai lệch lớn nhất (%) với linh kiện danh định',18,soft)
    label(969,265,'9 mức đặt × 1.991 tần số cho mỗi tải',18,soft)
    for i,(res,cap,t) in enumerate([(10000000,100,'10 MΩ // 100 pF'),(1000000,100,'1 MΩ // 100 pF'),
                                    (1000000,1000,'1 MΩ // 1 nF'),(100000,100,'100 kΩ // 100 pF')]):
        e=max(abs(r[-2])for r in summary if r[:2]==[res,cap])
        y=325+84*i
        label(970,y,t,20,ink,True)
        label(1394,y,val(e,4)+'%',21,blue,True,'rm')
        rect(970,y+26,1394,y+41,'#e6eef5',6)
        rect(970,y+26,970+424*e/.35,y+41,blue,6)
    y=647
    rect(963,y,1403,y+123,'#eaf3f9',8)
    i,j=np.unravel_index(np.argmax(np.abs(base)),base.shape)
    label(983,y+26,'Ở tải 1 MΩ // 100 pF',18,blue,True)
    label(983,y+61,f'Điểm lệch nhiều nhất là {mv[i]} mV tại',18,ink)
    scale=('÷100','÷10','×1')[i//3]
    label(983,y+93,format(freq[j],',').replace(',','.')+f' Hz, thang {scale}.',18,ink)
    label(42,831,'Đã bù giữ mẫu DAC và đáp tuyến lọc danh định. Các phép quét xét riêng từng nhóm biến thiên.',20,ink,True)
    label(42,865,'Chưa tính nhiễu, trôi nhiệt, sai số nội DAC, rò tiếp điểm hoặc sai lệch thời điểm cập nhật mẫu.',19,soft)
    picture.resize((w,h),Image.Resampling.LANCZOS).save(path)

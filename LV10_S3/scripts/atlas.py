"""Vietnamese A3 service drawings using vector excerpts of the KiCad schematic."""
import os, io
from pathlib import Path
import pymupdf as pdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
root=Path(__file__).resolve().parents[1]
out=root/'02_Ho_so'
for name,file in [('R','arial'),('B','arialbd')]:
    fm.registerFont(TTFont(name,str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/(file+'.ttf'))))
w,h=landscape(A3)
buf=io.BytesIO()
c=canvas.Canvas(buf,pagesize=(w,h))
ink='#102D40'
teal='#036F71'
muted='#476073'
pale='#EFF6F6'
warm='#AA431D'
white='#FFFFFF'
def fill(color):c.setFillColor(HexColor(color))
def rect(x,y,a,b,color):
    fill(color)
    c.rect(x,h-y-b,a,b,stroke=0,fill=1)
def text(x,y,s,sz=14,bold=False,col=ink,maxw=None):
    font='B' if bold else 'R'
    assert fm.stringWidth(s,font,sz)<=(maxw or w-28-x),(s,x,y)
    fill(col)
    c.setFont(font,sz)
    c.drawString(x,h-y,s)
def para(x,y,span,s,sz=14.2,leading=19,col=ink):
    line=''
    for z in s.split():
        a=(line+' '+z).strip()
        if fm.stringWidth(a,'R',sz)>span:
            text(x,y,line,sz,col=col,maxw=span)
            line=z
            y+=leading
        else:line=a
    text(x,y,line,sz,col=col,maxw=span)
    return y
titles=[]
maps=[]
def page(title,section):
    titles.append(title)
    rect(0,0,w,6,teal)
    text(38,37,'LV10    /    S3      +      REV  2.0',13,True,teal)
    text(920,37,section,12,True,muted)
    text(36,80,title,32,True)
    rect(38,100,w-76,1,'#ADC8CC')
    rect(38,h-46,w-76,1,'#ADC8CC')
    text(38,h-20,'LV10 S3    /    BẢN THỬ NGHIỆM',11,True,teal)
    text(346,h-20,'LO nối GND    •    Chỉ kết nối tải đo thụ động    •    10 V RMS tương ứng 14,14 V đỉnh',12,False,muted)
    text(w-100,h-20,f'{len(titles):02}   /   09',12,True,ink)
def card(x,y,a,b,label,s,hot=False):
    rect(x,y,a,b,'#FFF3EB' if hot else pale)
    rect(x,y,3,b,warm if hot else teal)
    text(x+16,y+25,label,14.6,True,warm if hot else teal,a-29)
    assert para(x+16,y+49,a-30,s,13.8,18)<y+b-6,label
def trio(y,notes):
    for i,(title,line) in enumerate(notes):
        card(38+376*i,y,362,781-y,title,line,i==2)
def vector(clip,dest):
    maps.append((len(titles)-1,clip,dest))
def tab(x,y,num,title,sub):
    rect(x,y,206,110,ink if num!='07' else teal)
    text(x+15,y+24,'KHỐI   '+num,11,True,'#99DBCD')
    text(x+15,y+57,title,19,True,white,179)
    text(x+15,y+88,sub,13,False,white,179)
def arrow(x,y):
    rect(x,y-1,14,2,teal)
    a=c.beginPath()
    a.moveTo(x+12,h-y-5)
    a.lineTo(x+20,h-y)
    a.lineTo(x+12,h-y+5)
    a.close()
    c.drawPath(a,stroke=0,fill=1)
page('Đường đi của tín hiệu','TỔNG QUAN    /    NGUỒN AC VÀ DC')
for i,fields in enumerate([('06','Mặt máy','EC11  /  TFT  /  OUTPUT'),('02','ESP32-S3','40.000 mẫu mỗi giây'),('03','DAC kép','MCP4922  /  2,500 V'),('04','Lọc và khuếch đại','U3A  /  U3B'),('05','Thang và ngõ ra','K1  /  K2  /  K3   →   J7')]):
    tab(38+i*227,127,*fields)
    if i<4:arrow(244+i*227,182)
for x,a,num,t in [(38,657,'01','J1   /   5,2 V     →     U7   /   3,3 V     +     PS1, U4 và U5   /   ±16,47 V danh định'),(718,434,'07','J7   →   MON DC   →   I²C   →   màn hình')]:
    rect(x,254,a,43,pale)
    text(x+12,281,num,14,True,teal)
    text(x+48,281,t,14,True,ink,a-53)
c.drawImage(str(root/'07_3D/Case/Case.png'),24,h-775,670,453,preserveAspectRatio=True,anchor='c')
card(718,325,434,127,'01     Đặt tín hiệu','Chọn DC từ −10 V đến +10 V hoặc sin AC từ 3 mV đến 10 V RMS. Chọn 10–2.000 Hz từng Hz hoặc dùng 17 tần số nhanh. Khi sửa mức, máy ngắt đầu ra.')
card(718,466,434,133,'02     Đo đối chiếu','Dùng tải tổng từ 1 MΩ. Gạt ARM, giữ OUTPUT 0,8 giây. Nhập REF từ đồng hồ chuẩn ngoài và DUT từ máy cần thử. Khi REF khác 0, sai số tính bằng 100 × (DUT − REF) / REF.')
card(718,613,434,162,'03     Giới hạn áp dụng','Giá trị lớn là mức đặt. MON chỉ theo dõi DC. Phải kiểm tra nhiệt, điện áp nguồn, méo và độ chính xác trên bo thật. Mỗi khối 01–07 ở một trang kế tiếp. Trang 09 có thứ tự đầu nối và các điểm đo.',True)
c.showPage()
def block(i,title,clip,notes):
    page(title,f'KHỐI   {i:02}    /    SƠ ĐỒ NGUYÊN LÝ')
    if i==2:
        vector(clip,(38,115,865,778))
        for j,(t,s) in enumerate(notes):
            card(875,125+j*219,277,201,t,s,j==2)
    else:
        vector(clip,(38,115,1152,638))
        trio(656,notes)
    c.showPage()
block(1,'Nguồn vào và hai đường nguồn analog',(16,34.3,294,167),[
('J1    /    cấp điện lần đầu','J6 hở, J7 chưa nối tải. Dùng nguồn DC 5,2 V ổn áp có giới hạn dòng. Kiểm tra cực tính trước D4 và điện áp sau F1.'),
('PS1    /    A0524S-2WR3','Chân 1 nhận nguồn sau bảo vệ. Chân 2 và 5 chung GND. Đo điện áp âm tại chân 4, dương tại chân 6. Kiểm tra khi tải thay đổi.'),
('J2    /    để trống khi có PS1','Đo tại U4.2 và U5.3 so với TP1. Hai đường nguồn dự kiến khoảng +16,47 V và −16,47 V. Dừng nếu sai cực hoặc quá nóng.')])
block(2,'Điều khiển, nạp chương trình và giám sát relay',(16,194,294,385),[
('U6    /    module hàn trực tiếp','ESP32-S3-WROOM-1-N8, flash 8 MB. Đo 3,3 V tại C31. Theo dõi điện áp lúc bật TFT và kiểm tra nhiệt U7. Chừa vùng anten thoáng.'),
('J3    /    UART0 mức 3,3 V','Chân 1 GND, 2 TXD, 3 RXD. Đấu TX sang RX, không cấp VCC. Giữ SW2 BOOT, nhấn nhả SW1 RESET rồi nhả BOOT để nạp.'),
('GPIO17    /    OUT_FB_N','K3 nhả cho mức cao, K3 hút cho mức thấp. Phản hồi chỉ kiểm tra tiếp điểm phụ. Khi lỗi, gạt SAFE và đo lại cọc HI trước khi thao tác.')])
block(3,'Tham chiếu điện áp và DAC hai kênh',(305.5,35,532.5,155),[
('TP2    /    VREF_2V5','Nguồn 3V3A đi qua FB1. Đo chuẩn 2,500 V giữa TP2 và TP1. Điểm này cấp cho cả hai kênh DAC và mạng đặt mức 0.'),
('U2    /    MCP4922','Nạp lần lượt hai mã qua SPI rồi đưa LDAC xuống thấp để cập nhật cùng lúc. Ở trạng thái lệnh 0 V lý tưởng, hai mã giữa thang đều là 2048.'),
('Đầu đo    /    trở kháng cao','Đối chiếu tốc độ cập nhật danh định 40 kHz và nhịp LDAC khi TFT đổi nội dung. Chỉ dùng đầu đo phù hợp, dây mass ngắn.')])
block(4,'Cộng hai kênh, lọc và tạo điện áp hai cực',(542,35,824.5,174),[
('TP3    /    V_FILT','R14 và R15 cộng DAC_A và DAC_B theo trọng số 10 trên 1. Ở mã giữa, TP3 xấp xỉ 1,25 V. Dùng C19 và C20 loại C0G sai số 1%.'),
('TP4    /    V_DRV','Ở DC, TP4 xấp xỉ 12 × TP3 − 6 × TP2. Kiểm tra độ lệch 0 sau khi ổn nhiệt. Mạng R18–R20 dùng dung sai 0,05%.'),
('Toàn thang    /    kiểm tra đỉnh','Ở 100 mV, 1 V và 10 V RMS toàn thang, TP4 cần khoảng 14,14 V đỉnh. Quan sát cả hai đỉnh ở 2 kHz trước khi nối đồng hồ cần thử.')])
page('Chọn thang, ngắt ngõ ra và bảo vệ','KHỐI   05    /    SƠ ĐỒ NGUYÊN LÝ')
vector((305.5,197,824.5,368),(38,110,1152,489))
for i,fields in enumerate([('Tín hiệu','K1','K2','Mức đặt theo độ lớn','Thao tác của K3'),('÷100','Nhả','Nhả','0 đến 100 mV','Nhả K3 trước mỗi lần đổi thang.'),('÷10','Nhả','Hút','Trên 100 mV đến 1 V','Chờ 25 ms và kiểm tra tiếp điểm phụ.'),('×1','Hút','Nhả','Trên 1 V đến 10 V','Chỉ đóng lại sau khi đã đặt xong thang.')]):
    y=497+34*i
    rect(38,y,1114,34,ink if not i else (white if i==2 else pale))
    for x,t in zip([52,192,298,415,737],fields):text(x,y+22,t,14,True if i==0 else False,white if i==0 else ink)
trio(656,[('J6    /    ARM','Nối công tắc giữa hai chân J6. SAFE hở mạch cuộn K3. Đóng ARM cấp nguồn cuộn, còn GPIO16 điều khiển Q3. Không nối J6 xuống GND.'),
('K3    /    OFF','Ở trạng thái nhả, K3 chuyển HI sang R27 về GND. TP5 cùng mạng với J7.1. Kiểm tra điện áp dư thực và tiếp điểm trước khi đấu tải.'),
('J7    /    HI và LO','Ngõ ra dành cho vôn kế. LO chung GND. Không cấp ngược vào HI, không nối lưới hoặc tải công suất. R24 không bảo đảm chịu ngắn mạch.')])
c.showPage()
block(6,'Màn hình, núm xoay và phím OUTPUT',(16,407,294,539),[
('J4    /    ILI9341 2,8 inch','Dùng màn hình 320 × 240 SPI, logic 3,3 V. Đối chiếu tên chân trên module trước khi bấm dây. RESET dùng mạng R41 và C35.'),
('J8    /    EC11 và phím rời','A và B về chân 2, 3. Nút trên núm về chân 4, nút OUTPUT về chân 5. Cả hai nhấn xuống GND. Xoay để chọn và nhấn để chỉnh.'),
('Đèn nền    /    chân 8 của J4','Chân này nối thẳng 3,3 V. Dùng màn hình có hạn dòng LED sẵn. Kiểm tra dòng và sụt áp tại 3V3 trước khi gắn đủ các phụ kiện.')])
block(7,'Đo lại điện áp DC tại cọc ra',(305.5,406,636.5,531),[
('U8    /    đệm tín hiệu','Một kênh đệm HI và một kênh đệm LO. R42–R47 chia áp và đặt mức chung để tín hiệu vi sai nằm trong tầm đo của ADC.'),
('U9    /    ADS1115','Đo AIN0 − AIN1, thang ±1,024 V, 128 mẫu/s. Trước khi hiệu chỉnh, giá trị hiển thị gần bằng 21 lần điện áp vi sai. Kiểm tra điểm 0.'),
('MON    /    tùy chọn','Bản cơ bản bỏ cả U8, U9, R42–R47 và C38–C41. MON chỉ hiển thị DC gần đúng. Dùng máy chuẩn ngoài để hiệu chỉnh từng thang.')])
page('Đấu dây và xác nhận bo đầu tiên','LẮP RÁP    /    THỬ TỪNG KHỐI')
for j,(ref,kind,signals) in enumerate([('J1','Nguồn DC','5,2 V   /   GND'),('J2','Dự phòng','EXT_P   /   GND   /   EXT_N      •     DNP với PS1'),('J3','UART0','GND   /   TXD   /   RXD'),('J4','TFT','3V3   /   GND   /   CS   /   RST   /   DC   /   MOSI   /   SCK   /   LED'),('J5','I²C','GND   /   3V3   /   SCL   /   SDA'),('J6','ARM','+5V   /   K3_COIL_P'),('J7','OUTPUT','HI   /   LO'),('J8','Điều khiển','GND   /   A   /   B   /   Nhấn núm   /   OUT_KEY   /   GND')]):
    y=161+44*j
    if not j%2:rect(38,y,640,44,pale)
    for x,t in [(50,ref),(103,kind),(212,signals)]:text(x,y+28,t,13.8,x!=212,teal if x==50 else ink)
text(38,140,'GIẮC     /     Thứ tự tín hiệu từ chân 1',16,True,teal)
text(704,140,'ĐIỂM ĐO     /     DC 0 V, chưa hiệu chỉnh',16,True,teal)
for j,(ref,name,v) in enumerate([('TP1','GND','Mass tham chiếu'),('TP2','VREF_2V5','Khoảng 2,500 V'),('TP3','V_FILT','Khoảng 1,250 V'),('TP4','V_DRV','Gần 0 V ở mã giữa'),('TP5','OUT_HI','Gần 0 V khi K3 nhả')]):
    y=161+44*j
    if not j%2:rect(704,y,448,44,pale)
    for x,t in [(716,ref),(785,name),(941,v)]:text(x,y+28,t,14,x!=941,teal if x==716 else ink)
card(704,404,448,109,'Đo trước khi kết nối','Kiểm tra thông mạch khi tắt nguồn. Kiểm tra nguồn và điểm 0 với J6 hở. Chỉ đóng ARM sau khi đã xác nhận ngõ ra và phản hồi K3.')
rect(38,535,1114,1,'#ADC8CC')
text(38,570,'TRÌNH TỰ THỬ     /     Ghi số đo thực vào Bench.csv',16,True,teal)
for i,(a,b) in enumerate([('01     Nguồn và khóa','Kiểm tra điện áp khi bật, nhiệt độ U7, trạng thái OFF lúc khởi động và khi reset. Thử cắt ARM ở mức thấp trên tải giả trở kháng cao.'),
('02     DC và chuyển thang','Đo hai cực tính, mức 0 và sát ngưỡng 100 mV, 1 V. Kiểm tra xung quá độ khi ngắt và đóng lại. Hiệu chỉnh từng thang bằng chuẩn ngoài.'),
('03     AC và tải','Đo RMS thực bằng máy chuẩn đủ băng thông. Kiểm tra độ méo, đỉnh và sai số tần số đến 2 kHz. Dừng khi phát hiện bất thường. Không nối trực tiếp vào điện lưới.')]):
    card(38+i*376,597,362,184,a,b,i==2)
c.showPage()
c.save()
src=pdf.open(out/'LV10_S3_Schematic.pdf')
book=pdf.open(stream=buf.getvalue(),filetype='pdf')
for i,raw,dst in maps:
    clipping=pdf.Rect(*(v*(src[0].rect.width/841 if j%2==0 else src[0].rect.height/594) for j,v in enumerate(raw)))
    book[i].show_pdf_page(pdf.Rect(*dst),src,0,clip=clipping)
book.set_toc([[1,t,i+1] for i,t in enumerate(titles)])
book.set_metadata({'title':'LV10 S3  /  Sơ đồ và hướng dẫn thử bo','author':'LV10'})
target=out/'LV10_S3.pdf'
book.save(target,deflate=True,garbage=4)
reader=PdfReader(target)
assert len(reader.pages)==9 and len(reader.outline)==9
print('9 pages, 7 schematic excerpts, 9 bookmarks:',target.name)

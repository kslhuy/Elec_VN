# LV10 S3 · Vỏ máy và mặt điều khiển

[Mở thử giao diện](Thu-may.html) · [Xoay và tách cụm 3D](07_3D/Case/Lap-rap-3D.html) · [Cụm STEP](07_3D/Case/LV10_S3_Case.step) · [Kết quả kiểm tra khối](07_3D/Case/Fit.txt)

![Mô hình lắp ráp LV10 S3](07_3D/Case/Case.png)

Kích thước thân máy **210 × 146 × 82 mm**, chưa tính núm, cọc, vít, chân chống trượt hay đầu dây. Mặt trước trượt từ trên xuống để thay riêng khi đổi màn hình hoặc nút. Nắp chặn tấm này sau khi lắp. Vỏ được dựng bằng CadQuery, xuất STEP cho phần mềm CAD như SolidCraft. Chưa in thử và chưa xác nhận độ vừa với linh kiện thực.

## Thử trước trên máy tính

1. Mở [Thu-may.html](Thu-may.html). Giao diện minh họa 3 V RMS tại 440 Hz, OUTPUT tắt. Máy thật khởi động ở DC 0 V. Cuộn chuột trên núm hoặc nhấn ← / → để tìm mục. Nhấn núm để vào chế độ sửa (*) rồi nhấn lại khi hoàn tất.
2. FREQ đặt 10–2.000 Hz theo bước HzSTEP 1, 10 hoặc 100 Hz. TONE nhảy giữa các tần số mẫu. Chỉnh tần số khi đang ở DC chuyển sang AC. MARK chọn mốc điện áp, STEP chọn độ lớn mỗi nấc của LEVEL.
3. Trong mô phỏng, giữ OUTPUT 0,8 giây để bật và nhấn để tắt. Sửa mức đặt hay tần số sẽ ngắt đầu ra. Đổi công tắc ARM về SAFE khi đang phát sẽ mô phỏng khóa lỗi. Dùng Đặt lại để bắt đầu lại.
4. Thử nhập REF 2,985 V và DUT 3 V khi đang ON. Sai số tương đối xấp xỉ +0,503%. Mỗi giá trị là số đọc bên ngoài do người dùng cung cấp. Đồ thị chỉ vẽ tín hiệu lý tưởng, tự co giãn để thấy ba chu kỳ AC. Các nút đặt tắt và ô nhập dưới hình máy chỉ có trên bản web.

## Chi tiết cần gia công

| Chi tiết | Tệp | Kiểm tra trước khi làm |
|---|---|---|
| Khay liền vách và trụ bo | [STEP](07_3D/Case/Tray.step) · [STL](07_3D/Case/Tray.stl) | Đặt đáy xuống bàn in. Cạnh dài 210 mm, cần dư chỗ cho vành bám nếu dùng |
| Nắp trên | [STEP](07_3D/Case/Cover.step) · [STL](07_3D/Case/Cover.stl) | Bốn lỗ thông Ø3,5 và 12 khe thoát nhiệt |
| Tấm trước tháo rời | [STEP](07_3D/Case/Front.step) · [STL](07_3D/Case/Front.stl) · [DXF](07_3D/Case/Front.dxf) | 206,4 × 75,7 × 3 mm. DXF chỉ chứa đường cắt thực, chưa bù kerf hoặc đường kính dao |
| Dưỡng in giấy | [SVG A4 ngang](07_3D/Case/Front.svg) · [Tọa độ tâm lỗ](07_3D/Case/Drill.csv) | In 100%, kiểm chuẩn bằng đoạn 50 mm. Gốc CSV ở góc trái dưới tấm rời, nhìn từ ngoài |
| Nhãn dán mặt máy | [Legend.svg](07_3D/Case/Legend.svg) | In 197 × 71 mm, căn tâm bằng lỗ TFT và hai cọc. Cắt vùng trắng. Để trống hai mép trượt |

Nên thử một đoạn rãnh và trụ insert trước khi in cả vỏ. Rãnh rộng 3,4 mm cho tấm 3 mm, hở 0,3 mm mỗi cạnh bên và 0,3 mm phía trên. Mô hình dùng mm. Chọn vật liệu cách điện và giữ khoảng trống cho hai dãy khe thoáng. Đánh giá nhiệt sau lắp trước khi vận hành liên tục.

## Kiểm tra linh kiện thật

- TFT ILI9341 2,8″ đặt ngang. Giả định bo 86 × 50 mm, lỗ bắt Ø3,3 bước 80 × 44 mm, tâm hiển thị trùng tâm bo. Cửa hiển thị 60 × 45 mm. Kiểm tra vị trí cáp, đế cách điện và khoảng cách giữa kính và tấm trước trước khi khoan.
- Encoder EC11 có nút nhấn, ren M7, lỗ Ø7,3 và núm Ø30. Chọn trục 6 mm hợp dạng lỗ núm. Chừa đủ hành trình ấn. OUTPUT loại nhả thường hở lỗ Ø12,3. ARM lỗ Ø6,5. Cọc cách điện HI/LO 4 mm có lỗ lắp Ø8,3, tâm cách 22 mm. Dùng hai dây rời.
- Jack nguồn sau máy lỗ Ø8,3. Tâm ở X=80, Z=49 theo gốc trái trước dưới của thân máy. Nhìn từ phía sau tâm cách mép trái 130 mm. Kiểm tra chiều dài ren với vách 3 mm.
- Đối chiếu lỗ tấm rời với chi tiết mua thật, đặc biệt các loại có gờ chống xoay. Sửa thông số `pitch`, `controls`, `sx,sz`, `wx,wz` trong [case.py](scripts/case.py) nếu kích thước khác. Khi thay bố cục, đồng thời cập nhật bao linh kiện, nhãn và giao diện.

## Bộ dây trong máy

[Xem trên web](https://lv10-s3-explorer.huyq1471.chatgpt.site/#wires) · [Máy có dây STEP](07_3D/Case/LV10_S3_Cabled.step) · [Bộ dây rời STEP](07_3D/Case/Harness.step) · [Bảng dây CSV](02_Ho_so/Day-noi.csv)

Trong tệp **LV10_S3_Cabled.step**, mở nhóm **Internal_Harness**. Mỗi dây có một nhóm theo giắc và số chân, ví dụ J7_1. Có 20 dây từ bo tới vỏ và một đoạn nối tại EC11 từ cực C đến chân chung của nút nhấn. Các đầu J2, J3 và J5 để trống trong cấu hình này. Dây HI và LO đi thành cặp ở phía trước. Mô hình chỉ biểu diễn đường đi và chỗ tách ra hai cọc, chưa thể hiện từng vòng xoắn.

- Phía bo dùng tọa độ pad lấy từ KiCad. Đầu cái 2,54 mm, đầu bấm, ống co nhiệt, màu dây, đường kính áo dây và vị trí chân phía vỏ là giả định. Chốt thứ tự chân theo ký hiệu trên linh kiện mua thực tế, đặc biệt màn TFT, jack nguồn, nút OUTPUT và EC11.
- Độ dài trong CSV tính theo đường tâm giữa hai đầu áo dây khi đóng máy. Cần đo thử trên bộ linh kiện thật, tính thêm phần tuốt, bấm hoặc hàn, bán kính uốn và chiều dài dự phòng để tháo mặt trước. Màu dây chỉ giúp nhận biết.
- [Đối chiếu chân và khoảng cách giữa dây](05_Kiem_tra/Wiring.txt) dùng các điểm cách nhau tối đa 0,18 mm trên đường tâm. [Kiểm tra với khối STEP](07_3D/Case/Cabled-fit.txt) tính khoảng cách từ đường tâm đến khối cứng rồi trừ bán kính áo dây. Các phép kiểm tra áp dụng cho tư thế lắp kín và chưa xét tiếp xúc trong giắc, đầu bấm, ống co, dung sai hay độ võng. Không dùng kết quả này để kết luận đã đủ khoảng trống khi tháo lắp.

## Đầu nối và mã mua hàng

Đối chiếu nhóm PANEL trong [BOM đầy đủ](06_San_xuat/BOM.csv). Đầu nối đánh số từ pad 1 của PCB. So tên tín hiệu trên module trước khi bấm giắc. Dùng bộ dây CABLE với đầu cái 2,54 mm cho các hàng chân. Bo S3 có sơ đồ chân riêng.

| Mã trên BOM | Điểm nối từ pad 1 theo thứ tự | Ghi chú lắp |
|---|---|---|
| JACK, SUPPLY | J1.1 tâm dương, J1.2 GND | Jack 5,5 × 2,1 mm chịu ít nhất 2 A. Nguồn 5,2 V DC ổn áp, giới hạn dòng |
| J2 | EXT_P, GND, EXT_N | Để trống theo cấu hình lắp PS1. Không đưa ra mặt máy |
| PROGRAM | J3.1 GND, J3.2 TXD, J3.3 RXD | USB–UART 3,3 V. Đấu chéo TX/RX, không cấp nguồn từ bộ chuyển. SW1 RESET và SW2 BOOT ở trên bo |
| TFT | J4.1 VCC 3V3, 2 GND, 3 CS, 4 RESET, 5 DC, 6 MOSI, 7 SCK, 8 LED 3V3 | Chỉ dùng module 3,3 V có hạn dòng đèn nền. Để trống chân cảm ứng, SD và MISO |
| J5 | GND, 3V3, SCL, SDA | I²C bảo trì, không cần nối để dùng màn hình. Nhánh MON tùy chọn có sẵn vị trí linh kiện trên PCB |
| ARM | J6.1 +5V, J6.2 K3_COIL_P | Công tắc SPST đóng ở ARM, hở ở SAFE. Không nối chân nào của J6 xuống GND |
| HI, LO | J7.1 HI đỏ, J7.2 LO đen | LO chung GND. Đi dây xoắn đôi ngắn đến cọc |
| EC11, DIAL | J8.1 chung GND, 2 A, 3 B, 4 nhấn | Cực còn lại của nút nhấn encoder nối chung GND. Dùng 4 cạnh mỗi nấc |
| OUTPUT | J8.5 OUT_KEY, J8.6 GND | Nút nhấn nhả thường hở, không tự giữ |
| CASE, FIX, FEET | Khay, nắp, tấm trước và nhãn | Bốn chân cao su, bộ vít và đệm M3. Xem kích thước bên dưới |

## Lắp ráp

1. Tắt nguồn hoàn toàn. Lắp insert M3 trên bốn trụ nắp theo chỉ dẫn của đúng loại insert. Lỗ mẫu Ø4,1 sâu 11 mm. Kiểm tra vít M3 × 8 của nắp không chạm đáy.
2. Đáy PCB ở Z=16 mm. Bốn tâm gá ở X=40/170, Y=46/126 từ góc trái trước dưới của khay. Dùng vít M3 từ dưới, vòng đệm cách điện và đai ốc gọn phía trên. Chọn chiều dài từ khoảng 22 mm theo chiều dày đệm và đai ốc. Đặt bốn chân cao hơn đầu vít, tránh khe gió.
3. Lắp TFT, EC11, ARM, OUTPUT và hai cọc vào tấm rời bên ngoài vỏ. Dán nhãn trước khi siết nút. Cắm cáp tháo được về J4 và J8, công tắc về J6, HI/LO về J7. Tách cặp dây tín hiệu ra khỏi SPI và nguồn. Để vùng anten bên trái thông thoáng, tránh đi dây hoặc thêm kim loại sát anten.
4. Trượt cụm mặt máy thẳng đứng theo rãnh. Cố định dây và kiểm tra không chèn ép đầu nối. J3 phục vụ UART khi mở nắp. Lắp nắp sau khi đã kiểm tra nguồn, cách điện và cơ cấu ngắt. Dùng [trình xem lắp ráp](07_3D/Case/Lap-rap-3D.html) để ẩn từng cụm. Vị trí bung trên màn hình chỉ phục vụ quan sát.

## Mức xác minh

Mô hình ghép bo từ STEP KiCad theo mặt phẳng và gốc tấm nền 140 × 90 mm. Màu các nhóm linh kiện được gán theo kích thước để dễ đọc. Script kiểm tra thể tích giao nhau giữa các cụm, bốn trục vít Ø3 và bốn khối bao đai ốc Ø6,4 cao 3 mm. [Fit.txt](07_3D/Case/Fit.txt) ghi kích thước và mã SHA-256 của STEP được dùng. Phạm vi này chưa bao gồm dung sai gia công, dây thực, hình học ren, khoảng làm việc của dụng cụ, quỹ đạo tháo lắp, hiệu suất anten hoặc tản nhiệt.

Tạo lại từ thư mục gốc sau khi xuất STEP cơ khí của bo ra `LV10_S3/07_3D/LV10_S3.step`. Dùng Python 3.11 với CadQuery 2.6.1 và ezdxf, cùng Node và các thư viện của thư mục PCB-3D. Cần có PCB-3D.html tương ứng với bản KiCad. Nếu bo thay đổi, chạy `node PCB-3D/build.mjs` trước khi tạo các dây. Mã tạo đường dây nằm trong `PCB-3D/loom.js`. Kiểm thử trình duyệt dùng Chrome. Các tệp 3D và ảnh trong Case sẽ được cập nhật.

```powershell
python LV10_S3/scripts/case.py
node PCB-3D/wiring.mjs
python LV10_S3/scripts/wired_case.py
node LV10_S3/07_3D/Case/viewer.mjs
node PCB-3D/fusion.mjs
node LV10_S3/scripts/test_panel.mjs
```

Tùy chọn `--blank` chỉ dùng thử hình học bo trần khi chưa có STEP, không dùng để xác nhận lắp máy.

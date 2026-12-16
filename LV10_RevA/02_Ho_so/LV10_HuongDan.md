# LV10   /   Nguồn điện áp AC và DC

**Bản A   •   KiCad 10.0.9   •   Bốn thang tự chọn   •   Mẫu kỹ thuật chưa hiệu chuẩn**

Mở **01_KiCad/LV10.kicad_pro**. Bo tạo điện áp một kênh cho đầu vào đo trở kháng cao. Chọn DC dương, DC âm hoặc sin 50, 400, 1.000 Hz. Mức AC ghi theo giá trị hiệu dụng (RMS).

![LV10](../07_3D/LV10_3D.png)

| Hạng mục | Bản A sử dụng | Tình trạng |
|---|---|---|
| Tín hiệu | 3 mV đến 10 V, đầu ra HI và LO chung cho cả năm chế độ. | Đã tính toán và mô phỏng. Chưa đo trên máy thật. |
| Phần cứng | PCB 106 × 68 mm, 4 lớp, bộ điều khiển NUCLEO-F401RE đặt ngoài. | Đã kiểm tra ERC, DRC và so khớp sơ đồ với bảng mạch. |
| Vận hành | Nguồn ngoài ±16 V ổn áp, 3,3 V và 5 V từ Nucleo. Mọi khối chung GND. | Cần nguồn bàn giới hạn dòng, cáp J1 và đồng hồ tham chiếu. |

> **Chỉ dùng độc lập ở thấp áp.** Cổng LO nối chung với GND và có thể nối đất qua USB. Không kết nối điện lưới, mạch đang mang điện, tầng 300 V hoặc tải có khả năng cấp ngược. Đầu ra có thể vượt mức đặt khi có lỗi.

---

# Đường tín hiệu và chọn thang

**Từ mã DAC đến đầu nối J3   •   Các biểu thức dùng trị số danh định**

1. **U1 AD5683RBRMZ.** Dùng đúng biến thể VLOGIC, tham chiếu nội 2,5 V, hệ số 1. Từ mã 16 bit N, điện áp DAC bằng 2,5 × N / 65.536. Khi khởi động DAC về mã 0. Firmware ghi 32.768 trước khi cho phép đóng K1 [[01](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5683R_5682R_5681R_5683.pdf?isDownload=true)].
2. **Bộ lọc và dịch mức.** R2, R3 bằng 1 kΩ. C5, C6 bằng 6,8 nF. Hai tầng RC tải lẫn nhau nên mẫu số hàm truyền là 1 + 3sRC + (sRC)². U2 dùng R4, R5, R6 để tạo SPAN = 6 × FILT − 3 × VREF, xấp xỉ ±7,5 V [[02](https://www.ti.com/lit/ds/symlink/opa189.pdf)].
3. **Chọn thang.** R7 đến R10 tạo chuỗi 9.090 Ω, 909 Ω, 90,9 Ω, 10 Ω. U3 chọn một trong bốn nút. U4 khuếch đại hai lần, giữ đầu vào bộ đệm trong vùng điện áp thấp hơn điện áp trên J3 [[02](https://www.ti.com/lit/ds/symlink/opa189.pdf), [03](https://www.ti.com/lit/ds/symlink/tmux6104.pdf)].
4. **Ngắt đầu ra.** R16 nối tiếp 47 Ω. K1 chuyển cọc HI sang R17 10 kΩ nối GND khi nhả. Q1 điều khiển cuộn dây, D1 dập xung. Tiếp điểm phụ chỉ cho biết trạng thái cơ tương ứng, không đo điện áp ở J3 [[04](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf), [05](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf)].

| Thang tự động | A1 A0 và nút chọn | Bước DC lý tưởng tại đầu ra |
|---|---|---|
| 0 • 3 đến 10 mV | 00 • S1 • DIV1K | 0,453 µV mỗi mã |
| 1 • Trên 10 đến 100 mV | 01 • S2 • DIV100 | 4,57 µV mỗi mã |
| 2 • Trên 0,1 đến 1 V | 10 • S3 • DIV10 | 45,77 µV mỗi mã |
| 3 • Trên 1 đến 10 V | 11 • S4 • SPAN | 457,76 µV mỗi mã |

## Khoảng dự trữ

Ở 10 V RMS và 1.000 Hz, đỉnh lý tưởng là 14,142 V. Nguồn ±16 V cho khoảng 1,86 V dự trữ danh định trước khi xét giới hạn khuếch đại. Kiểm tra lại khi có tải, sụt áp, dung sai nguồn và nhiệt độ. Không tự tăng nguồn vì U3 có giới hạn cấp nguồn riêng [[03](https://www.ti.com/lit/ds/symlink/tmux6104.pdf)].

> **Giới hạn dòng** • Bản A nhắm tới R tải từ 1 MΩ và tổng điện dung đến 1 nF kể cả cáp. Tại 10 V RMS và 1.000 Hz, thành phần dòng do 1 nF xấp xỉ 62,8 µA RMS. R16 giúp cách ly điện dung dây, không thay thế bộ bảo vệ ngắn mạch.

---

# Đấu nối NUCLEO-F401RE

**Kiểm tra chiều cáp khi tất cả nguồn đã tắt   •   MB1136, logic 3,3 V**

Nhìn từ mặt linh kiện, để J2 và J3 hướng xuống. J1 ở cạnh trái. Pad vuông phía trên bên trái là chân 1. Cột trái mang số lẻ, cột phải số chẵn. Dùng cáp ngắn, giữ dây GND cạnh SCK. Đối chiếu ký hiệu trên đúng biến thể Nucleo [[06](https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf)].

| Chân J1 | Điểm trên NUCLEO-F401RE | Chức năng |
|---|---|---|
| 1 | 3V3 | Cấp VDD, VLOGIC và RESET cho U1. |
| 2, 4, 12 | GND | Nối đủ các dây chung. Không dùng chân VIN. |
| 3 | D13 • PA5 | SCK của SPI1. Chân này cũng nối LED trên Nucleo. |
| 5 | D11 • PA7 | MOSI đến SDI của DAC. |
| 6 | D10 • PB6 | SYNC_N, chọn DAC ở mức thấp. |
| 7 | D5 • PB4 | RNG0, bit A0 của U3. |
| 8 | D4 • PB5 | RNG1, bit A1 của U3. |
| 9 | D7 • PA8 | ARM, mức cao yêu cầu đóng K1. |
| 10 | D6 • PB10 | FB_N, mức thấp khi tiếp điểm phụ đóng. |
| 11 | 5V | Nguồn cuộn K1 qua J4. Không cấp nguồn ngược. |

## Ba đầu nối còn lại

- **J2 nguồn analog.** Từ trái sang phải là +16 V, 0 V, −16 V. Dùng nguồn đối xứng theo dõi đồng thời, ổn áp ±1%, không vượt ±16,5 V kể cả khi bật. Kiểm tra đầu ra nguồn trước khi nối.
- **J3 đầu ra.** Từ trái sang phải là HI và LO. LO nối GND. Tải phải ở chế độ đo điện áp trở kháng cao. Không đặt đồng hồ ở thang dòng, điện trở, đo diode, LoZ hoặc kết cuối 50 Ω.
- **J4 cho phép.** Cầu nối hai chân 2,54 mm cấp nguồn cuộn K1. Để hở khi thử lần đầu. Chỉ thay cầu nối lúc tắt nguồn. Việc mở J4 không chứng minh tiếp điểm chính đã nhả.

> **Trình tự cấp điện** • Lắp dây khi mất điện. Bật nguồn analog trước nguồn Nucleo để tránh đưa mức logic vào U3 khi chưa có nguồn. Khi dừng, gửi OFF, kiểm tra J3, tắt Nucleo rồi tắt nguồn analog. Không thay dây khi đang phát.

---

# Firmware và lệnh điều khiển

**NUCLEO-F401RE   •   USART2 qua ST-LINK VCP   •   115200, 8N1, kết thúc dòng LF**

## Biên dịch và nạp thử

Dùng **04_Firmware/build.ps1** với Python 3, Arm GNU Toolchain và gói STM32CubeF4 V1.28.3 cài cục bộ. Nếu thay đường dẫn, truyền tham số -Cube tới thư mục chứa Drivers. Bản phát hành đã có ELF, HEX và BIN. Dùng STM32CubeProgrammer và đúng ST-LINK để nạp HEX khi chưa gắn module. Sao lưu firmware cũ trước nếu cần.

Firmware yêu cầu MCO ngoài 8 MHz từ ST-LINK tới PH0 ở chế độ HSE bypass. Nếu không có xung, chương trình chờ và giữ ARM thấp. Kiểm tra cầu hàn của đúng bo [[06](https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf)]. PLL đặt CPU 84 MHz. TIM2 tạo 80.000 mẫu/s. SPI1 mode 1 chạy 10,5 MHz, khung 24 bit lệnh 3 [[01](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5683R_5682R_5681R_5683.pdf?isDownload=true), [07](https://www.st.com/resource/en/reference_manual/DM00096844.pdf)].

## Điều khiển bằng cổng nối tiếp

Mở Terminal.ps1 trong PowerShell với tham số -Port và đúng mã COM của Nucleo, hoặc dùng terminal nối tiếp. Script gửi OFF khi kết nối và hỏi GO trước lệnh ON. Mức đặt là **số nguyên µV**. Gửi từng dòng, đợi trả lời rồi mới gửi tiếp.

| Lệnh ví dụ | Ý nghĩa | Trạng thái mong đợi |
|---|---|---|
| OFF | Nhả K1, đưa DAC về giữa thang và kiểm tra tiếp điểm. | OFF FB=0 khi bình thường. |
| DC 3000 | Chuẩn bị +3 mV. Dùng DC -3000 cho cực âm. | READY, đầu ra chưa nối. |
| AC 400 1000000 | Chuẩn bị sin 400 Hz, 1 V RMS. | READY, thang 2. |
| DC 10000 1 | Ép thang 1 tại 10 mV để so với thang 0. | READY nếu thuộc vùng cho phép. |
| ON | Đóng K1 sau lệnh đặt hợp lệ và kiểm tra FB_N. | ACTIVE FB=1. Đo J3 riêng. |
| STATUS hoặc PING | Hỏi trạng thái và gia hạn phiên. | Báo giá trị đặt, không phải số đo. |

> **Tự ngắt** • Quá 30 giây không có lệnh duy trì, mất phản hồi, lỗi UART hoặc tham số sai sẽ dẫn đến ngắt hoặc khóa. Khi FAULT, kiểm tra nguyên nhân và xác nhận J3 đã ngắt, sau đó gửi OFF, đặt mức mới và ON. Không dùng lệnh lặp để bỏ qua lỗi.

---

# Mô phỏng và giới hạn kết quả

**ngspice 47   •   45 điểm đặt × 3 tải   •   Không có số đo phần cứng**

Chạy **03_Mo_phong/run.py** bằng Python 3 trên Windows 64 bit. Script dùng ngspice.dll của KiCad 10 và dữ liệu mã DAC từ Wave.csv. Biến KICAD_ROOT có thể chỉ đến thư mục KiCad 10.0 nếu máy dùng vị trí cài khác. Các tệp .cir cũng có thể mở độc lập trong ngspice [[08](https://ngspice.sourceforge.io/docs/ngspice-manual.pdf)].

## Ba kết quả ảnh hưởng đến thiết kế

| Phép thử | Kết quả mô hình | Cách hiểu |
|---|---|---|
| Quét DC và thành phần cơ bản AC | 135 trường hợp. Sai lệch biên độ tuyệt đối lớn nhất khoảng 0,00832%. | Tải 1 MΩ và 100 pF, 10 MΩ và 100 pF, 1 MΩ và 1 nF. Bù lọc và giữ mẫu ở mức danh định. |
| Quá độ 1.000 Hz, 10 V RMS | 9,99995 V RMS, đỉnh 14,145 V ở chu kỳ cuối. | Mô hình DAC bậc thang, 80 mẫu/chu kỳ. Chưa có giới hạn dòng, tốc độ thực và méo phi tuyến. |
| Biến thiên linh kiện ở 3 mV DC | Với 3.000 lần lấy mẫu, trung vị sai số tuyệt đối 0,129%, phân vị 95 khoảng 0,362%. | Đây là độ nhạy với các giả định trong spread.py. Kết quả cho thấy vì sao phải hiệu chỉnh riêng từng bo. |

## Khi tải lấy dòng lớn hơn

| Tải thuần trở | Dòng lý tưởng tại 10 V DC | Điện áp mô hình và độ sụt |
|---|---|---|
| 10 kΩ | 1 mA | 9,9530 V • 0,47% |
| 2 kΩ | 5 mA | 9,7698 V • 2,30% |
| 1 kΩ | 10 mA | 9,5501 V • 4,50% |

Mô hình dùng khuếch đại một cực, hệ số hở vòng một triệu, tích độ lợi và băng thông 14 MHz, điện trở kênh chọn 130 Ω và tiếp điểm 0,1 Ω. Kịch bản biến thiên dùng điện trở ±0,05%, tham chiếu ±0,02%, lệch DAC ±0,5 mV và mỗi khuếch đại ±3 µV, lấy mẫu đều độc lập.

> **Chưa được chứng minh** • Mô hình không bao phủ nhiễu nguồn USB, độ chính xác đồng hồ, rò thực, điện áp nhiệt điện, ổn định với mọi tải, sai số nhiệt hoặc THD. Nếu tải thực là 10 kΩ và cần ±0,1%, phải xem lại cấu trúc đầu ra trước khi đặt bo.

---

# Lắp thử và hiệu chỉnh

**Chỉ đặt bo sau khi kiểm tra thiết kế, linh kiện thực và điều kiện đo**

## Kiểm tra khi chưa cấp điện

1. **Hồ sơ sản xuất.** Dùng 06_San_xuat_thu. Bốn lớp theo thứ tự F.Cu, In1.Cu GND, In2.Cu GND, B.Cu. PCB dày 1,6 mm, đường nhỏ nhất 0,18 mm, khoảng cách thiết kế 0,15 mm, via 0,62/0,30 mm. Duyệt lại khả năng gia công với nhà sản xuất.
2. **Khoan và lắp.** Tệp khoan chung có thông tin mạ. Xác nhận bốn lỗ M3 đường kính 3,2 mm không mạ, các lỗ còn lại có mạ. Kiểm tra nguyên điểm tọa độ, chiều quay và mặt trên khi nhập tệp vị trí. Có 41 linh kiện dán và 5 linh kiện xuyên lỗ.
3. **Chiều linh kiện.** So dấu chân 1 của U1 đến U4, chân K của D1, G/S/D của Q1. K1 loại G6K-2P-Y không chốt, chân vật lý 1 là A1 dương, 8 là A2 âm. Chân 2/3/4 ứng với 12/11/14, chân 7/6/5 ứng với 22/21/24 [[04](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf)]. Đo thông mạch và kiểm tra chập nguồn.

## Lần bật đầu tiên

- Để J4 hở và J3 không tải. Dùng nguồn có giới hạn dòng thấp, theo dõi dòng từng nhánh. Dừng ngay nếu nguồn vào giới hạn, có dấu hiệu nóng hoặc sai cực. Đo TP9, TP10 so với TP1 lần lượt là +16 V và −16 V.
- Khi bộ điều khiển đã khởi động, kiểm tra TP2 gần 2,5 V, TP3 và TP4 gần 1,25 V, TP5 và TP7 gần 0 V. TP6 nằm sau bộ chọn thang. Xác nhận OFF, FB=0. Kiểm tra đường SCK, SDI, SYNC_N bằng máy đo thích hợp.
- Tắt nguồn đúng trình tự, gắn J4. Nối máy đo trở kháng cao trước khi bật lại. Bắt đầu bằng +3 mV, tắt, kiểm tra −3 mV rồi tăng từng thang. Đo thực tại TP8 hoặc J3. Kiểm tra lệnh OFF, chuyển thang, khởi động lại và tự ngắt.

## Hiệu chỉnh sau khi chạy ổn định

Sao chép Calibration_blank.csv, nhập 20 số đo bằng µV từ firmware hệ số 0. Dùng fit_calibration.py với tên tệp và số máy. Rà soát tệp candidate trước khi thay calibration.h rồi biên dịch, chạy thử lại. Đo độc lập 270 lượt trong Bench_270.csv và thêm các điểm giao thang. Lưu số đo, độ không đảm bảo và kết luận theo trang 9 của kế hoạch.

> **Tiêu chí dừng** • Chưa duyệt khi thiếu chuẩn, sai cực, tiếp điểm không khớp, có dao động, quá nhiệt hoặc điểm đo vượt giới hạn. Ở 3 mV, ±0,1% chỉ là ±3 µV. Đồng hồ hiển thị 3 mV chưa đủ bằng chứng.

---

# Hồ sơ kiểm tra và nguồn kỹ thuật

**Đối chiếu ngày 16/12/2026   •   Mở liên kết để kiểm tra đúng loại linh kiện**

## Bằng chứng trong 05_Kiem_tra

| Tệp | Đã kiểm tra | Phần còn lại |
|---|---|---|
| ERC.rpt, Parity.rpt | 0 lỗi, 0 cảnh báo ERC. DRC không báo vi phạm, chân chưa nối hay sai khác sơ đồ. | Rà độc lập chức năng, hướng lắp và yêu cầu công nghệ. |
| LV10.xml, Verification.txt | Đối chiếu 60 ký hiệu gồm 10 điểm đo, 4 lỗ cơ khí, 152 chân điện và tệp sản xuất. | Kiểm tra lại thông số theo đúng mã linh kiện đặt mua. |
| Host_test.txt, Wave.csv | Mã C chạy trên máy tính. Có 45 điểm, 30 lần chọn thang giao, 16 đầu vào sai cùng các trường hợp phản hồi và hết hạn. | Xác nhận xung thật, độ trễ, nhiễu và hoạt động K1 trên bo. |
| Bench_270.csv | 45 điểm, hai tải, ba lần lặp được lập sẵn. | Toàn bộ đang chờ đo. Thêm kết quả thử lỗi, nhiệt, THD và các điểm trung gian. |

## Tài liệu gốc

[01] [Analog Devices • AD5683R](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5683R_5682R_5681R_5683.pdf?isDownload=true) — Biến thể VLOGIC MSOP, bảng 8 và lệnh ghi mã DAC.

[02] [Texas Instruments • OPA189](https://www.ti.com/lit/ds/symlink/opa189.pdf) — Sơ đồ chân SOIC-8, dải điện áp và sai lệch đầu vào.

[03] [Texas Instruments • TMUX6104](https://www.ti.com/lit/ds/symlink/tmux6104.pdf) — Chân PW, điện áp khuyến nghị và bảng chọn kênh.

[04] [Omron • G6K](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) — Hình nhìn từ dưới của G6K-2P-Y trang 6, hướng cuộn và tiếp điểm.

[05] [Alpha & Omega • AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf) — Cực tính MOSFET và thông số điều khiển cổng.

[06] [STMicroelectronics • UM1724](https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf) — NUCLEO-F401RE, cổng Arduino, USART và MCO.

[07] [STMicroelectronics • RM0368](https://www.st.com/resource/en/reference_manual/DM00096844.pdf) — Đồng hồ, bộ định thời và SPI của STM32F401.

[08] [Ngspice • User manual](https://ngspice.sourceforge.io/docs/ngspice-manual.pdf) — Phân tích mạch và cách chạy qua thư viện dùng chung.

[09] [KiCad 10 • Giao diện dòng lệnh](https://docs.kicad.org/10.0/en/cli/cli.html) — ERC, DRC, xuất dữ liệu chế tạo và mô hình 3D.

> **Quản lý thay đổi** • Khi sửa schematic, cập nhật PCB từ sơ đồ, chạy lại ERC và DRC kèm so khớp [[09](https://docs.kicad.org/10.0/en/cli/cli.html)]. Xuất lại BOM, Gerber, khoan, vị trí, STEP, tệp mô phỏng và hồ sơ kiểm tra liên quan. Không trộn các phiên bản.

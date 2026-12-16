# LV10 Rev B • Máy phát điện áp AC và DC dùng một bộ sạc

**Tình trạng ngày 16/12/2026 — Đã có thiết kế KiCad, mã đã biên dịch và mô phỏng. Chưa lắp, nạp lên bo, đo hay hiệu chuẩn máy thật.** Chỉ dùng cho mẫu thử thấp áp. Giữ Rev A riêng để đối chiếu.

![Mặt linh kiện LV10 Rev B](07_3D/LV10_B_Top.png)

## Mình cần gì khi sử dụng?

Sau khi **đã lắp bo, nạp chương trình và kiểm tra mẫu**, dùng một củ sạc điện thoại ổn áp 5 V / 2 A và cáp USB-C tốt. Bộ điều khiển STM32 nằm ngay trên bo. Màn hình OLED nhỏ nối bằng bốn dây. Năm phím trên bo cho phép sử dụng tại chỗ. Mỗi lần cấp điện, máy khởi động với đầu ra ngắt. Phải chủ động bấm OUTPUT để phát tín hiệu.

Ví dụ, muốn thử một đồng hồ ở mức +100 mV, hãy đặt đồng hồ ở thang đo điện áp DC có trở kháng cao. Khi máy đang OFF, nối HI tới đầu V và LO tới COM. Chế độ khởi động dự kiến là DC +, 0,100000 V. Kiểm tra màn hình, bấm OUTPUT để đo rồi bấm lại để ngắt. Chỉ thực hiện sau khi đã hoàn tất quy trình [thử nguồn và nạp lần đầu](02_Ho_so/Thu_bo_dau_tien.md).

**Dùng cho ngõ đo từ 1 MΩ, tổng điện dung mục tiêu đến 1 nF.** Không dùng để sạc pin, nuôi tải công suất, nối vào điện lưới, đầu có sẵn điện áp hay đồng hồ ở thang đo dòng. LO chung mass USB. Máy không cách ly. Nếu đặt 10 V mà tải chỉ 10 kΩ, mô hình cho khoảng 9,55 V.

## Đọc sơ đồ và nhìn bo

Mở [sơ đồ nguyên lý](02_Ho_so/LV10_B_Schematic.pdf), phóng to từng khung. Trong cùng trang, các đoạn dây cùng tên thuộc cùng mạng điện. Ví dụ U7 gửi dữ liệu trên MOSI tới U1. Đường nối có thể chạy ở mặt sau hoặc đi qua lỗ chuyển lớp. Dấu X trên một chân chỉ chân được chủ ý bỏ trống. [Bảng chân](02_Ho_so/Pinout.csv) cho biết mỗi chân đi tới mạng nào.

| Nhìn từ trên, USB-C ở dưới bên trái | Khối chức năng |
|---|---|
| Góc dưới trái, J1, U5, U6, PS1 | Nhận 5 V. Tạo 3,3 V cho logic và hai đường +15 V, −15 V cho phần tạo tín hiệu. |
| Bên trái, U7 và Y1 | STM32F401RET6 và bộ tạo xung 8 MHz. Đọc phím, điều khiển màn hình, chọn thang, ra lệnh phát và kiểm tra nguồn. |
| Ở giữa, U1, U2 | DAC 16 bit biến số thành điện áp. Bộ lọc và bộ khuếch đại tạo tín hiệu cả âm lẫn dương. |
| Phía trên bên phải, R7–R10, U3, U4 | Chia thành bốn thang để chỉnh được cả mức mV. U4 khuếch đại tín hiệu đã chọn. |
| Bên phải, R16, K1, J3 | Điện trở 470 Ω hạn chế dòng và rơ-le đóng hoặc ngắt đầu ra. Tiếp điểm phụ giúp báo trạng thái rơ-le. |
| Hàng phím phía dưới | MODE chọn DC dương, DC âm hoặc sin 50, 400, 1000 Hz. STEP đổi bước chỉnh từ 1 µV tới 1 V. Dùng − và + chỉnh trị số. OUTPUT bật hoặc ngắt. |

Dải đặt 3 mV đến 10 V tính theo độ lớn. Với AC, giá trị đặt là điện áp hiệu dụng. Bước chỉnh và số chữ số hiển thị không thể hiện độ chính xác thực. Khi chỉnh lúc đang phát, chương trình ngắt đầu ra trước. Nếu không có lệnh duy trì từ UART, sau khoảng 30 giây phát, máy tự ngắt và báo FAULT. Kiểm tra nguyên nhân rồi bấm OUTPUT một lần về OFF. Bấm lần nữa mới cho phát. Khi điều khiển bằng phím phải có màn hình phản hồi.

## Sự khác nhau giữa hai bản

| Hạng mục | Rev A | Rev B |
|---|---|---|
| Điều khiển | NUCLEO-F401RE bên ngoài | STM32F401RET6 hàn trên PCB, cổng nạp SWD |
| Nguồn | Cần hai điện áp ±16 V ngoài và nguồn logic | Một đầu vào USB-C 5 V, tự tạo ±15 V và 3,3 V |
| Sử dụng | Máy tính qua cổng COM | OLED rời 3,3 V và 5 phím. Có UART tùy chọn |
| Đầu ra | 47 Ω nối tiếp | 470 Ω 1 W, bù danh định theo tải 1 MΩ, thêm giám sát hai nguồn |

**Không dùng dây hay cách đánh số giắc của Rev A để nối Rev B.** J2 hiện là cổng nạp chương trình. Không cấp ±16 V vào bất kỳ cổng nào của Rev B.

## Mở đúng hồ sơ

- [Kế hoạch](00_Ke_hoach.md) và [hướng dẫn cho người mới](LV10_B_Bat_dau.html).
- [Dự án KiCad 10](01_KiCad/LV10_B.kicad_pro), [vị trí lắp](02_Ho_so/LV10_B_Assembly.pdf), [bốn lớp đồng](02_Ho_so/LV10_B_Copper.pdf), [phối cảnh](07_3D/LV10_B_3D.png) và [STEP](07_3D/LV10_B.step).
- [Tính nguồn và giới hạn tải](03_Mo_phong/Nguon_va_gioi_han.md), [kết quả ngspice](03_Mo_phong/Run.txt) và [kiểm tra hồ sơ](05_Kiem_tra/Verification.txt).
- [Firmware để nạp](04_Firmware/LV10_B.hex), [mã chính](04_Firmware/main.c) và [cách tái kiểm tra](08_Source/README.md).
- [Danh mục linh kiện](06_San_xuat_thu/BOM.csv), [tọa độ](06_San_xuat_thu/LV10_B_All.csv) và [Gerber kèm khoan](06_San_xuat_thu/LV10_B_Gerber_Drill.zip) dùng cho rà soát mẫu. Gói Gerber riêng chỉ mô tả bo trần.
- [Bảng đo mẫu](05_Kiem_tra/Bench_pending.csv) và [bảng hiệu chuẩn](05_Kiem_tra/Calibration_blank.csv) chưa có số đo thật.

## Trước quyết định đặt làm

PCB 148 × 92 mm, dày danh định 1,6 mm, 4 lớp, 4 lỗ 3,2 mm. Có 91 vị trí lắp. KiCad báo 0 lỗi và 0 cảnh báo ERC, 0 vi phạm DRC, 0 pad chưa nối, không báo khác biệt giữa sơ đồ và PCB. Việc đối chiếu 91 vị trí trong STEP và kiểm tra khối bao 3D chưa bao gồm OLED, shunt, vỏ, đầu cáp và thao tác tay. Y1 dùng mô hình thân 3,2 × 2,5 mm tương đương. Linh kiện thật phải là **bộ dao động chủ động 8 MHz** theo BOM.

Chốt mã mua, kiểm tra chân thật và chiều xoay với xưởng, đặc biệt J1, J3, PS1, U1, U7, Y1 và K1. Lắp một mẫu trước. Phải thử sụt nguồn, quá độ, mức 3 mV và méo đỉnh ở 10 V AC. Mức sai số lớn nhất khoảng 0,0464% trong 135 trường hợp tính toán **chỉ áp dụng cho mô hình tuyến tính**. Mục tiêu 0,1% cần được kiểm chứng bằng thiết bị đo độc lập.

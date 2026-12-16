# LV10 Rev B • Lắp và thử bo đầu tiên

Dành cho người lắp mẫu có máy đo. Chưa có bo thật để xác nhận trình tự này. Người mới nên nhờ kỹ thuật viên thực hiện lần thử đầu. Chỉ thử trên bàn thấp áp, để J3 rời khỏi mọi mạch đang hoạt động.

## Danh sách cần chuẩn bị

| Hạng mục | Chi tiết |
|---|---|
| Bo đã lắp | Theo [BOM đề xuất](../06_San_xuat_thu/BOM.csv). 78 vị trí dán, 12 vị trí xuyên lỗ và một giắc USB-C kết hợp. Kiểm tra tệp [nguồn tra cứu](../06_San_xuat_thu/Sources.csv) cho 27 mã điện trở và tụ điện bổ sung. |
| Màn hình rời | SSD1306 128 × 64, I²C địa chỉ 0x3C, tương thích cấp điện và logic **3,3 V**. Dùng bốn dây ngắn, đối chiếu tên từng chân. Cần màn hình để bật bằng phím. |
| Cầu nối | Một nắp nối tắt hai chân bước 2,54 mm cho J4. Lần cấp nguồn đầu để hở. |
| Nguồn khi dùng | Củ sạc 5 V / 2 A ổn áp với dây USB-C tốt. Dùng nguồn 5 V có giới hạn dòng phù hợp qua bộ thử USB-C cho lần kiểm tra đầu. |
| Nạp lần đầu | ST-LINK có SWD và dây nối theo J2, máy tính chạy [STM32CubeProgrammer](https://www.st.com/en/development-tools/stm32cubeprog.html). Có thể nhờ xưởng nạp và xác minh tệp HEX. |
| Đo thử | Đồng hồ có ngõ vào từ 1 MΩ và máy hiện sóng phù hợp. Cần thiết bị có độ không đảm bảo đủ thấp để đánh giá 3 mV. USB–UART mức 3,3 V chỉ dùng nếu muốn điều khiển từ máy tính. |

OLED, dây, nắp nối, thiết bị nạp và dụng cụ đo nằm ngoài 91 vị trí lắp. Y1 là [ASE-8.000MHZ-L-C-T](https://abracon.com/parametric/oscillators/ASE-8.000MHZ-L-C-T) chủ động cấp 3,3 V dù hình 3D dùng thân linh kiện tương đương. So lại [STM32F401RE](https://www.st.com/resource/en/datasheet/stm32f401re.pdf), [AD5683RBRMZ có VLOGIC](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5683R_5682R_5681R_5683.pdf#page=28), [cọc J3](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-15-2-508-1715721), PS1 và rơ-le khi xưởng duyệt thay thế. Kiểm tra điện dung thực tế sau suy giảm do điện áp DC, đặc biệt C28 tại VCAP.

## Hướng cắm trên bo

Đặt [mặt linh kiện](../07_3D/LV10_B_Top.png) hướng về bạn, chữ LV10 ở trên và USB-C ở góc dưới trái. Chỉ đấu dây và thay jumper khi đã rút nguồn.

| Giắc | Nhìn từ mặt linh kiện |
|---|---|
| J1 | Chỉ nhận nguồn USB-C 5 V. Không nạp chương trình qua đây. |
| J2 | Từ trái sang phải là RESET, SWCLK, GND, SWDIO, VTREF. Chân 1 ở phải. VTREF là điện áp tham chiếu 3,3 V của bo. Không nối thêm đường cấp nguồn từ bộ nạp. |
| J3 | HI bên trái, LO bên phải. LO thông GND của bo và USB. Khi OFF, HI có đường xả khoảng 10 kΩ qua R17 và tiếp điểm thường đóng. |
| J4 | Nối 5 V tới cuộn rơ-le khi gắn nắp. Để hở trước khi thử. Không dùng làm cổng cấp nguồn. |
| J5 | Từ trái sang phải là SDA, SCL, +3,3 V, GND. Chân 1 ở phải. Thứ tự trên từng OLED có thể khác, cần nối theo tên. |
| J6 | Từ trên xuống là GND, TX của bo, RX của bo. Nếu dùng, nối TX sang RX và ngược lại. Bỏ dây VCC của bộ chuyển đổi. |

## Nghiệm thu theo thứ tự

1. **Chưa cấp điện.** Kiểm tra sắc nét các chân U1, U3, U7, cực D1, chiều K1, PS1 và giắc USB. Đo kiểm tra chập giữa các nguồn và GND. J4 hở, J3 bỏ trống, chưa gắn OLED và bộ nạp.
2. **Thử nguồn.** Cấp 5 V có giới hạn dòng qua J1. Theo dõi dòng và nhiệt. Nếu dòng tăng bất thường, nguồn sụp hoặc có linh kiện nóng nhanh, rút nguồn. Dùng TP1 làm mốc GND, đối chiếu bảng dưới. Đo lại khi có OLED. Kiểm tra gợn, quá độ lúc bật và tắt bằng máy hiện sóng. Gắn kẹp mass vào GND, không gắn kẹp mass vào nhánh âm.
3. **Nạp.** Rút nguồn để nối ST-LINK và màn hình đúng chân. Cấp lại 5 V ở J1, chọn SWD, kết nối đúng chip và ghi [LV10_B.hex](../04_Firmware/LV10_B.hex). Dùng chức năng xác minh sau khi ghi. Tệp HEX mang địa chỉ Flash. Nếu dùng BIN, địa chỉ bắt đầu là 0x08000000. Tắt nguồn, tháo bộ nạp và khởi động độc lập.
4. **Thử khi J4 vẫn hở.** OLED cần hiện OFF sau khi nguồn ổn định. Đo TP2, TP3 và TP7 theo bảng. Xác nhận phím MODE, STEP, − và +. Thử OUTPUT khi J4 hở phải báo FAULT vì không có hồi tiếp. Nếu máy báo ACTIVE, dừng kiểm tra. Ghi lại tín hiệu EN, A0, A1 và nguồn U3 khi cắm/rút điện, kiểm tra giới hạn theo [tài liệu nguồn](../03_Mo_phong/Nguon_va_gioi_han.md).
5. **Thử với máy đo.** Rút nguồn, gắn nắp J4, chỉ nối đồng hồ ở thang đo áp, bật lại. Đảm bảo máy không tự phát. Bắt đầu với +100 mV, bấm OUTPUT, kiểm tra dấu và trị số, sau đó ngắt. Kiểm tra DC âm, thay thang, phím ngắt, thời gian tự ngắt, khởi động lại và khả năng giữ OFF sau lỗi.
6. **Kiểm tra hai đầu dải.** Đo độ lệch zero, nhiễu, độ trôi và mức 3 mV. Thử AC từ biên độ nhỏ, tăng dần tới 10 V hiệu dụng ở 50, 400, 1000 Hz. Quan sát cả hai đỉnh, đo THD, biên độ, thành phần DC, hai nguồn và nhiệt. Dừng tăng ngay nếu bẹt đỉnh hay mất nguồn. Không chập J3 để thử.
7. **Hiệu chỉnh theo từng máy.** Dùng bản sao [20 điểm](../05_Kiem_tra/Calibration_blank.csv) cho từng số máy, nhập giá trị đo tính bằng µV với hệ số ban đầu bằng 0. Chạy `python 04_Firmware/fit_calibration.py du_lieu.csv MAY01`. Xem lại tệp đề xuất trước khi thay calibration.h và biên dịch lại. Dùng bộ số đo độc lập [135 trường hợp](../05_Kiem_tra/Bench_pending.csv) để kiểm chứng. Nếu 30 giây không đủ, dùng lệnh duy trì UART dưới sự giám sát. Chưa có số đo nào được điền sẵn.

| Điểm đo | Mức danh định so với TP1 |
|---|---|
| TP11, TP12, cực dương C19 | 5 V trước U5, sau U5 và sau F1. Tại C19 cần ≥4,5 V khi PS1 hoạt động. |
| TP13 | 3,3 V |
| TP9, TP10 | Khoảng +15 V và −15 V sau lọc |
| TP14, TP15 | Khoảng 1,364 V và 1,636 V khi các nguồn đúng danh định |
| TP2, TP3 | Sau khi firmware về OFF ổn định, VREF ≈ 2,5 V và DAC ≈ 1,25 V |
| TP7, TP8 | TP7 gần 0 V khi nguồn hợp lệ, OFF và DAC đã về giữa thang. TP8 nối thẳng HI tại J3. |

## Điều khiển bằng máy tính nếu cần

J6 dùng UART 115200, 8N1, kết thúc lệnh bằng xuống dòng. Có thể chạy `./04_Firmware/Terminal.ps1 -Port COM5` với tên cổng thực. Gửi từng lệnh, đợi phản hồi. Tránh dùng phím tại chỗ cùng lúc. Lệnh đặt điện áp dùng số nguyên µV. Ví dụ `DC 100000` đưa máy về READY tại +100 mV. `ON` phát, `OFF` ngắt. `AC 50 100000` đặt 100 mV hiệu dụng ở 50 Hz. Chỉ dùng ON sau khi đã kiểm tra cấu hình và tải.

**PING và STATUS đều làm mới thời hạn 30 giây.** Không tự động thăm dò nếu muốn máy tự ngắt. Khi thao tác tại chỗ, mất màn hình có thể làm đầu ra ngắt. Điều khiển UART được phép không gắn màn hình. Phản hồi FB chỉ kiểm tra tiếp điểm phụ, không đo trực tiếp điện áp tại J3. Sau FAULT phải tìm nguyên nhân trước khi xác nhận OFF.

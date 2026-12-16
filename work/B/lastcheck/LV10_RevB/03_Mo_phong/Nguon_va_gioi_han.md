# Rev B • Vì sao một dây USB-C cấp được cả máy?

Bộ sạc đưa 5 V vào bo qua J1. U5 điều khiển tốc độ tăng điện áp lúc bật. Sau U5, một nhánh tạo 3,3 V cho bộ điều khiển, DAC và màn hình. Một nhánh cấp cuộn rơ-le qua J4. Nhánh qua F1 đến PS1 nâng điện áp và tạo hai cực +15 V, −15 V so với GND. Hai điện áp này chỉ dùng bên trong máy.

## 1. Dòng vào và dây nguồn

- Dùng củ sạc ổn áp có mức **5 V / 2 A** hoặc khả năng cấp dòng lớn hơn ở 5 V, cáp ngắn. R21 và R22 là hai điện trở 5,1 kΩ ở CC1 và CC2. Bo không có bộ đàm phán USB PD, không đo dòng quảng bá qua CC và không truyền dữ liệu USB. Chỉ dùng nguồn có khả năng cấp dòng phù hợp ở 5 V. Tránh cáp ép 9, 12 hoặc 20 V. Xem [hướng dẫn USB-C của TI](https://www.ti.com/lit/eb/slyy228/slyy228.pdf#page=54) và [đầu GCT USB4125](https://gct.co/connector/usb4125).
- [TMR 1-0523](https://www.tracopower.com/sites/default/files/products/datasheets/tmr1_datasheet.pdf) có hai đầu ra 15 V × 33 mA, tổng 0,99 W. Dòng vào PS1 ước tính bằng công suất ra chia cho điện áp tại chân PS1 và hiệu suất. 78% là số điển hình. Cấp dự phòng 150 mA cho nhánh 3,3 V, 40 mA cho cuộn rơ-le và phần còn lại. Đây là giả định tính toán, chưa gồm đỉnh dòng khởi động.
- Ở đủ tải PS1, [bảng tính](Power.csv) cho tổng khoảng 444 mA tại 5 V, 472 mA tại 4,5 V nếu vẫn đạt 78%, và 504 mA tại 4,5 V nếu hiệu suất 70%. Con số 2 A trên sạc là khả năng cấp. Thực tế dòng phụ thuộc vào tải.
- Đo **ít nhất 4,5 V ngay trên C19 sau F1** khi hoạt động. Nếu dòng nhánh PS1 là 314 mA, với giả định F1 khoảng 0,27 Ω, riêng F1 đã rơi khoảng 85 mV. Còn phải trừ sụt áp trên cáp, J1, U5 và đường đồng. Cầu chì chậm F1 chỉ ở nhánh PS1. [TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf) giúp hạn chế xung nạp tụ, không thay thế mạch bảo vệ quá áp ở J1.
- Ở 150 mA và 5 V vào, U6 tỏa xấp xỉ (5 − 3,3) × 0,15 = 0,255 W. Kiểm tra nhiệt độ U6, F1, U5, K1 và PS1 khi đóng vỏ. Phải đo riêng dòng khởi động, dòng ở từng chế độ và khả năng tự tắt nếu dùng pin dự phòng.

## 2. Biên độ lớn

Một sóng sin 10 V hiệu dụng có đỉnh 10 × √2 ≈ 14,142 V và khoảng 28,284 V đỉnh–đỉnh. Với tải thuần trở 1 MΩ, U4 cần tạo khoảng 14,149 V đỉnh trước R16 và tiếp điểm. DC 10 V dễ đạt hơn ở cùng điện áp nguồn.

[Bảng dự phòng](Headroom.csv) lấy độ cách nguồn 120 mV làm mốc tham khảo từ [OPA189](https://www.ti.com/lit/ds/symlink/opa189.pdf), với điều kiện tải trong tài liệu. Dòng 6 mA qua 4,7 Ω làm rơi 28,2 mV. Ở nguồn danh định và chưa tính gợn, dư khoảng 0,70 V. Nếu một nhánh sụt 5%, giả sử đáy gợn thấp thêm 55 mV, phép tính cho thiếu khoảng 0,10 V. Đây là kịch bản kiểm tra biên, chưa dự đoán được méo thật. Phần mềm có thể khóa đầu ra trước khi đến mức này.

Tài liệu PS1 nêu nhiễu và gợn tối đa 110 mV đỉnh–đỉnh trong điều kiện đo riêng, băng thông 20 MHz. Giả định ±55 mV trong bảng chỉ để xem độ nhạy. Nhiễu tại J3 cần đo riêng. PS1 không yêu cầu tải tối thiểu nhưng ở tải nhẹ hoặc hai nhánh lệch tải cần kiểm tra thực tế. Đo ở cả ba tần số khi nguội và sau khi ấm. Nếu đỉnh bẹt, giảm giới hạn AC trong firmware theo số đo rồi thử lại.

## 3. Mức nhỏ và giám sát nguồn

- Ở 3 mV, mục tiêu sai số 0,1% chỉ tương ứng **3 µV**. Cần kiểm tra nhiễu, độ lệch 0, độ trôi nhiệt cuộn rơ-le, chất lượng dây đo, nối đất và ảnh hưởng của OLED. Số chữ số trên màn hình biểu thị mức đặt.
- So với TP1, TP14 ≈ VP/11 và TP15 ≈ (10 × V3V3 + VN)/11. Khi nguồn lý tưởng ±15 V và 3,3 V, hai điểm xấp xỉ 1,364 V và 1,636 V. Mã ADC điển hình khoảng 1692 và 2031 trên thang 4095.
- Chương trình yêu cầu 20 mẫu liên tiếp hợp lệ, cách nhau ít nhất 5 ms. Cửa sổ gần 14,55–15,85 V mỗi cực xét theo trị tuyệt đối với nguồn logic danh định. Sai số của VDDA, 3,3 V và cầu chia ảnh hưởng đến ngưỡng thực. Giám sát phần mềm có độ trễ. Cần đo A0, A1, EN khi cắm/rút nguồn vì [TMUX6104](https://www.ti.com/lit/ds/symlink/tmux6104.pdf) giới hạn đầu vào số theo VDD. Không có mạch độc lập cắt quá áp hoặc cô lập các chân điều khiển khi một nguồn mất đột ngột.
- COM của PS1 nối GND chung. LO thông với mass USB, UART và SWD. Chỉ nối tải đo thụ động, điện áp thấp, chưa có nguồn khác đặt lên hai đầu. Không nối điện lưới, khối cao áp hay thang đo dòng.

## 4. Tải

R16 = 470 Ω, 2512, yêu cầu ≥1 W. Với điện áp 10 V cố định đặt lên 470 Ω, dòng tính được 21,3 mA và công suất 0,213 W. Phép tính này bỏ qua giới hạn dòng và nhiệt ở U4, tải các nhánh, quá độ và lỗi từ bên ngoài. Không coi đây là bảo vệ chập liên tục hay bảo vệ cấp ngược.

Firmware bù suy hao danh định cho tải 1 MΩ. Mô hình tải 10 kΩ ở nguồn 10 V chưa bù cho khoảng 9,55 V. Tải khảo sát gồm 1 MΩ song song 100 pF, 10 MΩ song song 100 pF, 1 MΩ song song 1 nF. Tổng điện dung bao gồm dây. Với máy hiện sóng hãy kiểm tra trở kháng vào, tránh 50 Ω.

[Chương trình tính](power_budget.py) tái tạo hai bảng định mức. [Mô phỏng ngspice](Run.txt) sử dụng mô hình tuyến tính riêng, chưa chứa PS1, giới hạn dòng, nhiễu, phi tuyến, dung sai hoặc sự cắt đỉnh. Không dùng các bảng này để chứng nhận sai số hay quyết định sản xuất hàng loạt.

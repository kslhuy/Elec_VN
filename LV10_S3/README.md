# LV10 S3 v2.0 · Nguồn điện áp kiểm tra vôn kế

**[Vỏ và PCB trong cùng khung 3D trực tuyến](https://lv10-s3-explorer.huyq1471.chatgpt.site)** · [Bản ngoại tuyến](07_3D/May-3D.html) · [Hướng dẫn chia sẻ](Web-3D.md)

[Xem dây trong máy](https://lv10-s3-explorer.huyq1471.chatgpt.site/#wires) · [STEP có dây](07_3D/Case/LV10_S3_Cabled.step) · [Bảng dây theo chân](02_Ho_so/Day-noi.csv)

[Mở toàn bộ hồ sơ](Mo-dau.html) · [Thử mặt máy](Thu-may.html) · [Xoay bo và tô đường mạch](07_3D/PCB-3D.html) · [Tách cụm 3D](07_3D/Case/Lap-rap-3D.html) · [Sơ đồ 9 trang](02_Ho_so/LV10_S3.pdf) · [Vị trí hàn](02_Ho_so/Lap-bo.pdf) · [Mua linh kiện](Mua-linh-kien.md)

![Mặt điều khiển và đồ thị sin trong bản thử](07_3D/Case/Panel.png)

**Mẫu kỹ thuật chưa lắp và hiệu chỉnh trên bo thật.** Đầu ra dùng cho vôn kế có trở kháng cao, khuyến nghị tải tổng từ 1 MΩ. Với tải thuần trở 1 MΩ, mức 10 V tương ứng 10 µA. Chưa xác nhận dòng ra tối đa. LO nối chung GND, gồm cả GND của UART khi nối máy tính. Tránh mọi nguồn ngoài và điện lưới tại HI–LO.

| Thông số | Thiết kế |
|---|---|
| Điều khiển | ESP32-S3-WROOM-1-N8 hàn thẳng, flash 8 MB. Có BOOT, RESET và UART0 3,3 V |
| Điện áp | −10 đến +10 V DC hoặc sin từ 3 mV đến 10 V RMS. K1/K2 chọn thang 100 mV, 1 V hoặc 10 V |
| Tần số AC | 1.991 mức từ 10 đến 2.000 Hz, bước 1, 10 hoặc 100 Hz. 17 mốc nhanh gồm 45, 50, 60, 400, 440, 1.000 và 2.000 Hz |
| Mặt máy | TFT ILI9341 320 × 240, 2,8″, EC11 có nút nhấn, phím OUTPUT và công tắc ARM ngắt nguồn cuộn relay K3 |
| Đo đối chiếu | Nhập REF và DUT từ hai đồng hồ. Tính sai số theo REF. Mạch MON tùy chọn theo dõi DC tại cọc ra |
| Bo và vỏ | PCB 140 × 90 × 1,6 mm, bốn lớp. Vỏ cách điện 210 × 146 × 82 mm, mặt trước tháo rời |

**Giới hạn 10 V theo quy ước LV10.** Giá trị đặt tối đa tính theo độ lớn DC hoặc RMS của sin. Sin 10 V RMS có đỉnh khoảng ±14,14 V và 28,28 V đỉnh–đỉnh. Mạch không có bộ kẹp tức thời 10 V. Không dùng toàn thang AC cho thiết bị chỉ chịu 10 V đỉnh. Phải xét cả dung sai và xung chuyển mạch.

## Thử máy trong một phút

1. Mở [Thu-may.html](Thu-may.html) bằng Chrome hoặc Edge. Mô phỏng bắt đầu ở 3 V RMS, 440 Hz, OFF. Bo thật khởi động DC 0 V, OFF.
2. Xoay núm đến TONE, nhấn và chọn 400 Hz. Nhấn để xác nhận. Đặt HzSTEP bằng 1 và tăng Hz đến 401. Bất kỳ thay đổi mức phát hoặc tần số nào trên mặt máy đều yêu cầu bật lại.
3. Trong mô phỏng, bật ARM rồi giữ OUTPUT 0,8 giây. Nhập REF 2,985 V, DUT 3 V. Sai số khoảng +0,503%. Khi REF bằng 0, máy bỏ kết quả phần trăm.
4. Thử SAFE khi đang ON để thấy khóa lỗi. Dùng Đặt lại trong mô phỏng. Khi thử bo thật phải xác định nguyên nhân và đo điện áp trước khi khởi động lại.

## Từ В1-8 và PSLab đến bản S3

[В1-8](https://www.meratest.ru/produktsiya/electroizmeritelnie_pribori/kalibratori_signalov_i_poverochnoe_oborudovanie/product/v1-8/) là máy kiểm tra sai số vôn kế AC và DC. Bản S3 giữ cách chọn vạch, thang và tần số như trên mặt máy trong ảnh, thêm mốc nhanh và nhập hai số đọc. Người dùng vẫn đọc kim trực tiếp.

[PSLab](https://github.com/fossasia/pslab-hardware) dùng [PIC24 với nhiều công cụ đo và phát](https://docs.pslab.io/introduction/). [Cấu hình nguồn của PSLab](https://pslab.io/specifications/) có ba dải ±3,3 V, ±5 V và 0–3 V. LV10 tập trung một kênh phát đến 10 V, tiếp thu cách tách đường tạo tín hiệu và đường quan sát, điều khiển qua UART và xử lý số đo trên máy tính. Chưa có thử nghiệm đối chứng để kết luận về độ chính xác tương đối.

[Module ESP32-S3](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) có đủ bộ nhớ nội cho bảng sóng, hai bus SPI riêng cho DAC và TFT, cùng I²C dành cho MON. Mức 2 kHz được chọn để còn 20 mẫu mỗi chu kỳ ở tốc độ cập nhật danh định 40 kHz. Khi tăng thêm băng thông phải đánh giá lại DAC, lọc, tải, độ méo và độ đều thời gian lấy mẫu. Hiện tại 10–2.000 Hz là dải đặt bằng phần mềm.

## Tra cứu và chế tạo

| Việc cần làm | Tệp nên mở |
|---|---|
| Chỉnh mạch | [Dự án KiCad 10](01_KiCad/LV10_S3.kicad_pro) · [Nguyên lý](01_KiCad/LV10_S3.kicad_sch) · [PCB](01_KiCad/LV10_S3.kicad_pcb) · [Sơ đồ gốc A1](02_Ho_so/LV10_S3_Schematic.pdf) · [GPIO](02_Ho_so/Pinout.csv) |
| Theo tín hiệu | Trong [trình xem 3D](07_3D/PCB-3D.html), bấm **/** và tìm DAC_SCK, V_FILT, V_DRV hoặc OUT_HI. Chọn pad để tô đường, via và chân cùng mạng. Xem vùng đổ đồng riêng theo lớp |
| Dự toán có MON | [Bảng giá Excel](08_Mua_hang/LV10-S3-Du-toan-MON.xlsx) · [Tìm linh kiện và dây](08_Mua_hang/LV10-S3-Mua-hang.html) · [Bộ STL in vỏ](08_Mua_hang/LV10-S3-Vo-in-3D.zip) |
| Mua và đặt thử | [BOM đầy đủ](06_San_xuat/BOM.csv) · [Hai cấu hình lắp](Mua-linh-kien.md) · [Kiểm tra và file xưởng](Che-tao.md) |
| Làm vỏ | [Kích thước và đấu dây](Co-khi.md) · [STEP cụm máy](07_3D/Case/LV10_S3_Case.step) · [STEP bo](07_3D/LV10_S3.step) · [Dưỡng trước](07_3D/Case/Front.svg) |
| Lập trình | [Thao tác, UART, nạp và hiệu chỉnh](Firmware.md) · [Mã nguồn](04_Firmware/src/main.cpp) · [Tệp nạp S3](04_Firmware/bin/) |
| Đo xác nhận | [Mô hình và giới hạn](Analog.md) · [Phiếu 293 điểm trống](03_Mo_phong/Bench.csv) · [Công cụ tính hệ số](03_Mo_phong/bench.py) |

Nên chốt nguồn PS1, relay, linh kiện chính xác và kích thước màn hình trước khi đặt bo. Bản cơ bản là lựa chọn lắp thử đầu tiên. Nếu muốn bổ sung MON về sau, cân nhắc lắp nhóm SMD này ngay trong lần hàn lò rồi kiểm tra riêng. Chỉ nạp firmware theo đúng sơ đồ chân của ESP32-S3-WROOM-1-N8.

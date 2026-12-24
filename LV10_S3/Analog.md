# LV10 S3 • Dải tần, tải và hiệu chỉnh

**Khuyến nghị cho mẫu thử.** Dùng tải tổng từ 1 MΩ, dây ngắn, chọn C19 và C20 loại C0G dung sai ±1% hoặc đo chọn. Hiệu chỉnh riêng từng thang DC trước khi dùng ở mức mV. Dải 10–2.000 Hz là dải có thể đặt. Độ chính xác ±0,5% là mục tiêu kiểm tra, chưa được xác nhận bằng phần cứng.

[Phiếu đo trống](03_Mo_phong/Bench.csv) · [Công cụ tính hệ số](03_Mo_phong/bench.py) · [Mô hình ngspice](03_Mo_phong/analog.cir) · [Quét từng Hz](03_Mo_phong/Sweep.csv) · [Ca 10 V RMS, 2 kHz](03_Mo_phong/Peak_2kHz.cir)

![Sai lệch biên độ và ảnh hưởng của tải](03_Mo_phong/Response.png)

## Từ mức đặt đến điện áp đầu ra

1. ESP32-S3 cập nhật hai kênh DAC với chu kỳ danh định 25 µs. Bộ tích lũy pha tăng một lượng bằng tần số đặt ở mỗi mẫu và quay vòng tại 40.000. Ở 45 Hz, sau 8.000 mẫu có đúng chín chu kỳ trong miền số. Ở 2.000 Hz chỉ còn 20 mẫu mỗi chu kỳ. Tần số thực còn phụ thuộc chuẩn thời gian và độ đều của ngắt.
2. R14 và R15 cộng hai kênh với trọng số 10:1. U3A, R16, C19 và C20 lọc tín hiệu. U3B đặt lại mức 0 bằng tham chiếu 2,5 V và tạo điện áp hai cực. Theo giá trị danh định, điện áp DC tại TP4 bằng 12 lần điện áp TP3 trừ 6 lần điện áp TP2.
3. K1/K2 chọn ×1, ÷10 hoặc ÷100. R24 nằm nối tiếp với tải. K3 đóng mới nối tín hiệu ra HI. Trở ra tương đương tính gần đúng ở tần số thấp gồm khoảng 47 Ω ở ×1, 317 Ω ở ÷10 và 77 Ω ở ÷100. Vì vậy tải 100 kΩ ảnh hưởng rõ nhất ở ÷10. Hai đồng hồ 1 MΩ đo song song tạo tải tổng 500 kΩ. Khi so sánh, tính cả đầu dò và điện dung cáp.
4. Mức 10 V áp dụng cho độ lớn DC và RMS của sóng sin. Sin 10 V RMS có đỉnh khoảng 14,14 V, đỉnh–đỉnh khoảng 28,28 V. Cả ÷100 tại 100 mV RMS và ÷10 tại 1 V RMS cũng cần gần 14,14 V đỉnh ở TP4. Kiểm tra cả ba điểm toàn thang. Phần mềm kiểm tra biên độ đặt và dự trữ trước DAC, không bảo đảm giới hạn tức thời tại J7.

## Kết quả và điểm dễ sai

| Phép thử | Kết quả mô hình | Việc nên làm |
|---|---|---|
| [Đáp tuyến AC](03_Mo_phong/Loads.csv) | 1.991 tần số × 9 mức × 4 tải, tổng 71.676 giá trị thành phần cơ bản. Độ lệch lớn nhất 0,0419% sau làm tròn lên ở 1 MΩ // 100 pF, 0,3264% ở 100 kΩ // 100 pF | Kiểm tra 101 mV và 1,001 V ngay sau chuyển thang |
| [C19 và C20](03_Mo_phong/CapCorners.csv) | Với hai tụ ±5%, trường hợp bất lợi đầu tiên vượt 0,5% tại 1.662 Hz. Với ±1%, độ lệch lớn nhất 0,1613% sau làm tròn lên | Kiểm tra lại từ 1,5 đến 2 kHz sau khi thay tụ. 1.662 Hz chỉ là kết quả của tập mô hình này |
| [DC hai cực](03_Mo_phong/DC.csv) | Ở +3 mV, độ lệch danh định +1,30 µV. Khi cho R18, R19, R20 lệch độc lập ±0,05% theo BOM, sai lệch từ −72,2 tới +74,8 µV. Với ±0,1% để đối chiếu, sai lệch từ −145,8 tới +148,1 µV | Mục tiêu 0,5% chỉ cho phép 15 µV. Hiệu chỉnh độ lệch 0 và hệ số khuếch đại, rồi thử lại khi nóng |
| [Mạng giám sát DC](03_Mo_phong/Monitor.csv) | Khi HI = 0, sáu điện trở R42–R47 ±0,1% có thể làm số đọc quy đổi lệch tới ±69,1 mV. HI = 10 V lý tưởng cho số đọc thô danh định 9,9888 V | Hiệu chỉnh MON riêng. Luôn dùng máy đo độc lập làm REF |
| [Quá độ PWL](03_Mo_phong/Transient.csv) | Tại 10 V RMS và 2 kHz, mô hình cho 9,99997 V RMS AC. Thành phần ảnh tại 38 kHz khoảng −54,2 dBc. Tại 3 mV, 2 kHz, độ méo xét hài 2–9 khoảng 0,044% | Đo cả dạng sóng, DC dư, nhiễu và phổ ngoài dải. Hài 2–9 chưa bao gồm ảnh tại 38 kHz |

Các phép quét trên thay đổi **từng nhóm yếu tố riêng**. Không cộng gộp chúng thành kết quả kiểm định. [Bao sai lệch C19 và C20](03_Mo_phong/CapEnvelope.csv) chọn mức xấu nhất trong 4 tổ hợp dấu dung sai và 3 mức toàn thang tại mỗi Hz, tải 1 MΩ // 100 pF. Thử DC xét 8 tổ hợp của ba điện trở đặt mức 0. Mạng MON xét 64 tổ hợp của sáu điện trở. Tải, nhiệt độ, sai số chế tạo và nhiễu trên bo thật có thể đồng thời bất lợi.

## Đo và hiệu chỉnh

Làm xong quy trình thử nguồn, relay và mức 0 của bo trước. Không dùng mạch làm nguồn công suất. GND và LO nối chung. Chỉ nối tải đo, không đưa nguồn ngoài vào HI kể cả khi hiệu chỉnh MON. Dùng đầu đo đủ dải đỉnh. Trước khi tăng đến 10 V RMS, kiểm tra từng bước với tải giả trở kháng cao. Nếu có méo đỉnh, sai nguồn, dao động hoặc quá nhiệt, dừng để tìm nguyên nhân.

### Chuẩn bị phiếu

- Sao chép [Bench.csv](03_Mo_phong/Bench.csv) thành `measured.csv`. Giữ dấu phẩy phân cách CSV, tên cột, mã Stage và các giá trị cài đặt. Số đo dùng volt. Điền tải thực, nhiệt độ, mã máy đo và thời gian ổn nhiệt. Tệp có 72 hàng CAL và 221 hàng TEST, không chứa số đo giả.
- Các hàng CAL dành cho lần đo ban đầu với gain = 1 và offset = 0. Kiểm tra bằng `CAL SHOW` và lưu lại bảng gốc. Nếu đã có hệ số khác mặc định, không dùng các số đã bù làm dữ liệu thô. Tránh ghi đè bộ nhớ hiệu chỉnh đang dùng.
- Ở DC, dùng cặp điểm ±80 mV, ±0,8 V và ±8 V cho ba thang. Điền số đọc chuẩn có dấu vào DMM_V. Ở ±8 V, điền thêm MON_RAW_V từ `STATUS` để tính hiệu chỉnh nhánh giám sát. Mức 0 V chỉ dùng để kiểm tra tại thang ÷100.
- Ở AC, dùng chuẩn true RMS đủ băng thông, đo thành phần AC vào DMM_V và thành phần DC có dấu vào DC_bias_V. Hai mức cho mỗi thang là 30% và 80% toàn thang, tại 11 mốc 10, 45, 50, 60, 100, 200, 400, 500, 1.000, 1.500, 2.000 Hz. Mỗi cặp cần cùng tải đã ghi ở Load_ohm. Chỉ nhập số đo sau khi ổn định. Ô chưa đo để trống.
- Trước khi chốt, đo độc lập các mức TEST trên cùng cấu hình, kể cả các tần số nằm giữa hai mốc. Điền U95_V là độ không đảm bảo mở rộng của phép so sánh tính bằng volt, cùng DUT_V nếu muốn so đồng hồ cần thử với chuẩn. Với mức 0 V, xem sai lệch tuyệt đối.

### Tính ngoại tuyến

Tại thư mục `03_Mo_phong`, trên Windows dùng Python 3.11, mỗi lượt tạo một thư mục kết quả mới.

```powershell
py -3.11 bench.py measured.csv report_01
py -3.11 test_bench.py
```

- `Trim.csv` đề xuất lệnh tương ứng tối đa 36 ô hiệu chỉnh và một dòng MON. CAL SET dùng **chỉ số mốc** theo thứ tự firmware trong config.h. Chỉ áp dụng sau khi kiểm tra lại các giá trị, với đầu ra OFF. Lệnh chỉ đề xuất trong CSV. Chương trình không giao tiếp với bo, không tự bật đầu ra và không lưu NVS. Hãy kiểm tra lại bằng `CAL SHOW` và các điểm TEST trước khi quyết định lưu.
- DC dùng đường thẳng qua hai điểm. AC khớp gain RMS qua gốc và lấy trung bình độ lệch DC. MON dùng đường thẳng từ DMM_V sang MON_RAW_V. Ví dụ mô hình tuyến tính `raw = gain × reference + offset` cho phép firmware tính `(raw − offset) / gain`. Offset trong CSV hiệu chỉnh và lệnh được biểu diễn bằng mV. Khi vượt giới hạn hệ số hoặc thiếu dự trữ đỉnh, công cụ yêu cầu kiểm tra lại.
- `Readings.csv` tính sai lệch nguồn theo giá trị đặt, sai lệch DUT theo DMM. Cột Guard_0p5pct chỉ sàng lọc nguồn phát. Inside nghĩa là độ lệch tuyệt đối cộng U95 không quá 0,5% trị tuyệt đối mức đặt. Outside nghĩa là ngay cả khi trừ U95 vẫn vượt. Overlap nghĩa là cần làm rõ thêm. Không dùng chính điểm CAL để tuyên bố đạt.

## Mô hình và cách chạy lại

[probe.cpp](03_Mo_phong/probe.cpp) gọi trực tiếp [thuật toán DAC của firmware](04_Firmware/include/dac_math.h) trên máy tính với bảng mặc định. Phép chiếu thành phần cơ bản dùng đủ một vòng lặp DDS, kể cả tần số không chia hết 40.000. Tín hiệu quy về kênh A bằng A + 0,1 × B, đúng với R14/R15 danh định. Firmware bù suy hao giữ mẫu và độ lớn của bộ lọc và hồi tiếp U3 theo linh kiện danh định. Mô hình ngspice tính lại đáp tuyến từ các phần tử. Ca quá độ dùng chuỗi mã hai kênh, sườn giả định 10 ns, chạy ba chu kỳ và tính RMS sau khi trừ trung bình chu kỳ cuối. Giá trị hài ở cửa sổ không đồng bộ với đồng hồ DAC chỉ mang tính chỉ báo.

Nguồn ±16,47 V, 3,3 V và tham chiếu 2,500 V lý tưởng. Mô hình một cực của [OPA2192](https://www.ti.com/lit/ds/symlink/opa2192.pdf) giả định GBW 10 MHz, offset 5 µV, bias 5 pA, trở ra vòng hở 10 Ω, biên cách nguồn 0,5 V. D11 tương đương 350 pF. Mỗi tầng relay đóng giả định 0,1 Ω. Mô hình bỏ qua chuyển mạch, rò và ảnh hưởng tiếp xúc cực nhỏ. Với 3 mV DC trên 1 MΩ, dòng tải chỉ 3 nA, thấp hơn nhiều điều kiện tham khảo của [G5V-2](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf). Cần kiểm tra độ lặp sau nhiều lần đóng cắt và trôi nhiệt.

[MCP4922](https://ww1.microchip.com/downloads/en/DeviceDoc/22250A.pdf) chỉ được mô hình hóa bằng lượng tử và giữ mẫu lý tưởng. Chưa xét thời gian xác lập, phi tuyến, nhiễu nguồn, nhiễu số hoặc jitter khi cập nhật TFT. [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf) ở ±1,024 V được xấp xỉ với trở chung 3 MΩ và vi sai 2,4 MΩ. Một mã tương đương khoảng 0,656 mV ở HI. Mô hình không tính hoạt động tụ chuyển mạch hay sai số nội ADC. Nhánh này chỉ theo dõi DC. Cần kiểm tra cả AIN0 và AIN1 lúc bật/tắt khi nguồn 3,3 V và nguồn đối xứng lên xuống khác thời điểm.

Chạy từ `03_Mo_phong` với Python 3.11, NumPy, Pillow, g++ C++17 và thư viện ngspice đi kèm KiCad 10 Windows. Đặt biến KICAD_ROOT nếu KiCad không ở vị trí mặc định. Hai lệnh đầu không sửa CAD. Lệnh mô phỏng ghi lại bảng số và biểu đồ.

```powershell
py -3.11 check_path.py
py -3.11 test_bench.py
py -3.11 simulate.py
```

[Đối chiếu netlist](03_Mo_phong/check_path.py) kiểm tra 92 chân thuộc 24 mạng và 21 trị số R/C trong XML xuất từ KiCad. Cần xuất lại XML sau khi sửa sơ đồ. Mô hình không thay thế ERC, DRC, thử nguồn, thử ổn định hoặc kiểm định máy thật.

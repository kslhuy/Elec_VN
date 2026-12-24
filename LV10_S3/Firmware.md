# Điều khiển LV10 S3

[Chương trình](04_Firmware/src/main.cpp) · [Chân và hằng số](04_Firmware/include/config.h) · [Hồ sơ kiểm thử](05_Kiem_tra/firmware/) · [Bộ tệp nạp](04_Firmware/bin/)

Dùng **ESP32-S3-WROOM-1-N8**, flash 8 MB, không PSRAM, UART0 3,3 V. Cấu hình PlatformIO `esp32-s3-devkitc-1` cung cấp thông số biên dịch cho cùng module N8. Phần cứng là module hàn thẳng.

## Điều khiển tại chỗ

Máy khởi động OFF ở DC 0 V. Để ARM mở khi lắp, kiểm tra nguồn và nạp. Xoay EC11 để chọn mục có dấu >. Nhấn để chỉnh, dấu * xuất hiện. Xoay rồi nhấn để xác nhận. Sau khi đã kiểm tra nguồn, điểm giữa DAC, ngõ ra và nối tải giả phù hợp, đóng ARM. Giữ OUTPUT 0,8 giây để bật. Khi đang phát, nhấn để tắt. Nút bị giữ từ lúc khởi động phải nhả trước. Gạt ARM sang SAFE cắt nguồn cuộn K3. Nếu mất phản hồi khi đang ON, máy khóa FAULT. Đưa về SAFE và xử lý nguyên nhân trước khi khởi động lại.

| Mục | Thao tác |
|---|---|
| MODE | DC hoặc sin AC. Chuyển sang AC dùng trị tuyệt đối với mức thấp nhất 3 mV, nhớ tần số AC gần nhất, mặc định 50 Hz |
| Hz | Chọn số nguyên 10–2000 Hz theo HzSTEP. Xoay tại đây từ DC sẽ vào AC |
| Dòng số lớn | Điện áp đặt theo V, ±10 V DC hoặc 0,003–10 V RMS AC |
| MARK | Vạch nhanh từ 3 mV tới 10 V, thêm 0 và các mức âm ở DC |
| STEP | Bước đặt 10 µV, 100 µV, 1 mV, 10 mV, 100 mV hoặc 1 V. Bước nhỏ có thể chưa thay đổi mã DAC |
| TONE | Chuyển nhanh qua 10, 20, 30, 45, 50, 60, 100, 120, 200, 400, 440, 500, 800, 1000, 1200, 1500, 2000 Hz |
| HzSTEP | Bước chỉnh 1, 10 hoặc 100 Hz |
| REF và DUT | Khi ON, nhập lần lượt số đọc máy chuẩn ngoài và đồng hồ cần thử. Dùng STEP. Số gợi ý ban đầu là mức đặt. Chỉ chốt khi đã đối chiếu đồng hồ |
| MON | Giám sát DC gần đúng bằng ADS1115 tùy chọn. Dấu -- khi thiếu dữ liệu hoặc đang phát AC |

Đổi MODE, mức, MARK, Hz hoặc TONE trên mặt máy sẽ ngắt đầu ra, xóa cặp số đo và yêu cầu bật lại. STEP và HzSTEP chỉ thay bước. Sai số tương đối bằng 100 × (DUT − REF) / REF. Khi REF bằng 0 không có sai số phần trăm. Số chữ số hiển thị chỉ cho biết độ chi tiết của mức đặt. Không dùng MON làm chuẩn. **10 V RMS tương ứng 14,14 V đỉnh** với sóng sin lý tưởng. Giới hạn đầu ra của phần mềm là mức đặt, không bảo đảm giới hạn đỉnh, xung chuyển tiếp hay bảo vệ phần cứng.

## Lệnh UART

115200 baud, 8N1, ASCII chữ hoa, dòng kết thúc LF, dùng dấu chấm. Ví dụ cú pháp sau khi xác nhận điều kiện thử. Chờ phản hồi từng lệnh.

```text
OUT OFF
SET AC 0.030 1234
STATUS
OUT ON
CHECK 0.02985 0.03000
OUT OFF
SET DC -0.1
CAL SHOW
```

`SET AC <Vrms> <Hz>` chỉ nhận tần số nguyên thập phân. `SET DC <V>` nhận cả hai cực. Khi đang ON, SET hợp lệ qua UART vẫn nhả K3, đổi tín hiệu rồi **tự đóng lại**. Nếu cần xác nhận thủ công, gửi OUT OFF trước khi SET. SET sai khiến đầu ra ngắt và không bật đến khi đặt lại hợp lệ. STATUS trả thang relay đang áp dụng. Màn hình khi OFF cho biết thang dự kiến. CHECK chỉ dùng khi ON, nhận số đọc ngoài có độ lớn tới 12 V, không thay đổi mức phát.

### Hiệu chỉnh khi OFF

- `CAL SET r m gain offset_mV` ghi vào RAM. r = 0, 1, 2 ứng với /100, /10, ×1. m theo bảng dưới. Điều kiện gain 0,95 đến 1,05. Trị tuyệt đối offset tối đa 0,5 / 5 / 50 mV theo thang. Đo riêng DC hai cực để xác định hệ số và độ lệch. Ở AC xác định gain từ tỷ số biên độ sau bù danh định, còn offset tính từ thành phần DC. Firmware nội suy tuyến tính giữa các mốc AC cùng thang.
- `CAL MON gain offset_mV` hiệu chỉnh riêng ADC. Ở DC đang ON, đọc MON_RAW_V từ STATUS tại nhiều mức và so với DMM độc lập. Khớp đường MON_RAW_V = gain × số đọc DMM + offset_mV / 1000. Chuyển OFF trước khi nhập. Giới hạn gain như trên, offset tối đa ±150 mV. MON dùng A0−A1 tại địa chỉ 0x48, PGA ±1,024 V, 128 mẫu/s, chia 21. Một mã ADC tương đương khoảng 0,656 mV tại đầu ra. Sai lệch điện trở có thể tạo offset hàng chục mV. Không đo AC bằng nhánh này.
- `CAL SHOW` liệt kê bảng. `CAL SAVE` lưu sau khi đối chiếu. `CAL RESET` ghi đè bằng mặc định, gồm cả MON. Vùng NVS lv10s3 có CRC riêng. Khi mất hoặc sai dữ liệu sẽ dùng mặc định. Luôn kiểm chứng lại tại các điểm ngoài bảng.

| m | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hz | DC | 50 | 400 | 1000 | 45 | 10 | 60 | 100 | 200 | 500 | 1500 | 2000 |

## Chân và nạp

| Khối | GPIO |
|---|---|
| MCP4922, FSPI | MOSI 11, SCK 12, CS 10, LDAC 13 |
| ILI9341, HSPI | SCK 6, MOSI 7, CS 5, DC 4 |
| ADS1115 | SDA 8, SCL 9 |
| K1 / K2 / K3 / phản hồi K3 mức thấp | 14 / 15 / 16 / 17 |
| EC11 A / B / nhấn và OUTPUT | 1 / 2 / 18 và 21 |
| UART0 TX / RX | 43 / 44 |

Đấu chéo TX/RX với bộ chuyển USB–UART logic 3,3 V và nối GND. Dùng nguồn bo, tránh ghép đường cấp nguồn từ bộ chuyển. LO, GND và mass UART chung. Không đấu vào nguồn ngoài, điện lưới hoặc tải yêu cầu cách ly. Giữ BOOT, nhấn nhả RESET, thả BOOT để vào chế độ tải theo [Espressif](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html). Sau khi nạp, reset với BOOT nhả. Từ 04_Firmware, dùng `pio run -e s3` để biên dịch, `pio run -e s3 -t upload --upload-port COMx` với cổng thực khi đã sẵn sàng nạp. Nên chọn đường dẫn ngắn không có khoảng trắng trên Windows.

Nếu nạp thủ công, dùng đúng bốn file S3 theo [địa chỉ của Espressif](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/esptool/flashing-firmware.html). [Bảng kiểm tra bộ nhớ](05_Kiem_tra/firmware/Memory.txt) chứa SHA-256. Bootloader S3 bắt đầu từ **0x0000**.

| Tệp | Địa chỉ |
|---|---|
| bootloader.bin | 0x0000 |
| partitions.bin | 0x8000 |
| boot_app0.bin | 0xE000 |
| firmware.bin | 0x10000 |

## Cơ sở kiểm tra

DDS dùng bộ đếm pha nguyên 40.000 trạng thái, cộng số Hz mỗi 25 µs. Bảng đối xứng 20.001 cặp mã DAC lưu trong RAM nội. Timer được kiểm tra hoạt động trước khi đóng K3, kèm giám sát mất cập nhật. Bù giữ mẫu và đáp tuyến danh định của lọc, chặn lệnh vượt biên dự trù 14,6 V trước chia áp. Tại 2 kHz có 20 mẫu/chu kỳ. Tốc độ thực, jitter, méo, nhiễu và sai số phụ thuộc phần cứng.

Chạy `python scripts/host_tests.py` từ LV10_S3 với g++ C++17 để thử 1.991 tần số × 3 mức, khóa lỗi relay, UART, điều khiển và hiệu chỉnh. Sau khi build, từ 04_Firmware chạy `python test/check_build.py .pio/build/s3 <thư_mục_packages_PlatformIO>` bằng Python của PlatformIO để kiểm tra và đồng bộ bộ bin. Công cụ ghi đè bin từ bản dựng vừa kiểm tra.

Chưa nạp lên bo thật. Trước khi nối đồng hồ cần thử, kiểm tra bằng tải giả và máy hiện sóng. Đo chu kỳ LDAC khi đổi màn hình và dùng UART, kiểm tra xung trên HI–LO khi đổi thang, chạy cả khi bật/tắt, đo RMS và THD ở đầu dải và các mức sát ngưỡng relay. GPIO17 chỉ phản ánh tiếp điểm phụ của K3. SPI và TFT ghi một chiều không xác minh được tiếp xúc vật lý.

# LV10 ESP32 Proto v1.1 · Lắp, nạp và kiểm tra bo mẫu

**Đầu ra dành cho máy đo trở kháng cao.** J7.LO, mass nguồn, TP1 và GND USB nối chung. Không nối vào điện lưới, đầu ra của nguồn khác hoặc mạch yêu cầu cách ly. Để J7 trống và tháo J6 ARM khi lắp, nạp, sửa dây hoặc kiểm tra nguồn lần đầu. Tắt nguồn trước khi thay jumper.

## 1. Trước khi đặt PCB

Chỉ gửi [ZIP Gerber và khoan](../06_San_xuat/LV10_ESP32_Proto_Gerber_Drill.zip) cho xưởng làm bo trần. Dự kiến FR-4 hai lớp, dày 1,6 mm, đồng 1 oz mỗi mặt. Xác nhận công nghệ của xưởng chấp nhận via 0,30 mm với pad 0,65 mm, rãnh mạ, cửa sổ mask và cỡ chữ. Gói này không chứa lớp kem hàn. Đối chiếu mã linh kiện, tâm gắp, chiều chân 1 và quy ước góc riêng nếu thuê lắp.

1. Trên bản xem trước của xưởng, kiểm tra biên dạng theo tâm nét 140 × 90 mm, 4 lỗ gá không mạ Ø3,2 mm cách hai mép gần nhất 5 mm, 178 vị trí mạ, trong đó có 2 rãnh 2,8 × 1,5 mm ở SW1. Không để xưởng tự gộp rãnh thành lỗ tròn. Kiểm tra mặt dưới có vùng đồng GND và vùng anten trống đồng.
2. In [mặt trên](PCB_Top.svg) theo kích thước thực, tắt co giãn vừa trang. Đo hai tâm lỗ gá theo cạnh dài phải cách 130 mm rồi đặt thử linh kiện. So cả hướng cắm dây, kích thước đầu USB và khoảng hở khi tháo J6. Ba model DevKit, PS1 và encoder biểu diễn kích thước danh định gần đúng. OLED nối cáp ngoài.
3. Chọn ESP32-WROOM DevKit V1 30 chân, flash 4 MB, GPIO17 khả dụng. Hai hàng socket 1×15 cách 25,4 mm, bước 2,54 mm. Khi USB hướng về mép dưới, EN ở đầu trên J3 bên trái, IO23 ở đầu trên J4 bên phải, VIN và 3V3 ở hai chân dưới. Kiểm tra từng chân với [pinout](Pinout.csv) vì có nhiều biến thể.
4. Chọn [Mornsun A0524S-2WR3](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf#page=5) có chân 1, 2, 4, 5, 6, bỏ vị trí 3. Dùng [Omron G5V-2 DC5](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf) bản thường, lỗ Ø1 mm. Xác nhận kích thước tai và chân công tắc EC11E trên mẫu mua được.

## 2. Nguồn và đầu nối

| Chế độ | J1 | USB DevKit | J8 VIN_LINK | J2 |
|---|---|---|---|---|
| Kiểm tra nguồn analog trước khi lắp DevKit | 5,2 V | Tháo | Mở | Trống nếu lắp PS1 |
| Chạy độc lập với PS1 | 5,2 V | Tháo | Đóng | Trống |
| Thử Serial với PS1 | 5,2 V | Có | **Mở** | Trống |
| Nguồn đối xứng ngoài, **bỏ PS1** | 5,2 V | Tùy chế độ | Mở nếu có USB, đóng nếu chạy độc lập | +24 V, COM, −24 V tại chân 1, 2, 3 |

- J1.1 dương, J1.2 GND. Dùng nguồn bàn ổn áp 5,2 V có giới hạn dòng, dự trù khả năng cấp ít nhất 1,5 A. Đo lại sau D4 và F1 ngay tại PS1.1–2, kể cả lúc khởi động và khi hút hai cuộn. [PS1](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf) yêu cầu 4,5–5,5 V ở đầu vào, tải 4–42 mA mỗi nhánh, dòng vào điển hình 466 mA khi đủ tải. Hai cuộn thường thêm khoảng 200 mA. Còn phải tính DevKit, OLED, dòng nạp tụ và sụt áp trên dây.
- F1 và F2 là [PPTC 1206L110/16](https://www.littelfuse.com/assetdocs/resettable-ptcs-1206l-datasheet?assetguid=2b6a1515-d4ee-4c83-8bd4-152b4901b8f5) có dòng giữ danh định 1,1 A. Kiểm tra nhiệt và sụt áp thực. F2 nối nhánh VIN qua J8. **J8 không tự chuyển nguồn**. Không dùng USB để nuôi toàn bộ bo. Với J1 và USB, cấp nguồn analog trước khi nối USB, rút USB trước khi tắt J1. Nên nạp lần đầu khi rút DevKit khỏi socket.
- J5 nối OLED SSD1306 I²C 128×64 ở 3,3 V, địa chỉ 0x3C hoặc 0x3D. Thứ tự chân 1–4 là GND, 3V3, SCL, SDA. Dùng cáp đảo dây đúng thứ tự nếu module có chân nguồn khác. J5 và DAC không có 3,3 V khi tháo DevKit.
- J6 nối +5 V đến cuộn K3. Khi J6 mở, phần mềm vẫn có thể yêu cầu đóng K3 nhưng sẽ khóa lỗi nếu thiếu phản hồi. J7.1 là HI, J7.2 là LO. Khi K3 nhả bình thường, HI về GND qua R27 1 kΩ. D13 báo điện cấp cho nhánh cuộn, GPIO34 chỉ đọc cực phụ. Cả hai đều không xác nhận điện áp HI hoặc trạng thái K1/K2.

## 3. Lắp và kiểm tra lần đầu

1. Soát [BOM](../06_San_xuat/BOM.csv), cực diode, hướng chân 1 và mối hàn. Khi chưa cấp điện, kiểm tra chập giữa các đường nguồn và GND. C1–C4 là tụ hóa 10 µF 50 V đường kính 6,3 mm, bước chân 2,5 mm. **Chân dương C2 và C4 về GND**. R28/R30 là 118 Ω, R29/R31 là 1,43 kΩ, tất cả 0,1%. Chọn R29/R31 loại 1206 chịu ít nhất 0,5 W.
2. Ưu tiên thử khối nguồn trước khi lắp U3 và DevKit. [U4 LM317T](https://www.ti.com/lit/ds/symlink/lm317-n.pdf) có thứ tự ADJ, OUT, IN và tab nối OUT. [U5 LM337T](https://www.ti.com/lit/ds/symlink/lm337-n.pdf) có ADJ, IN, OUT và tab nối IN. Không để hai tab chạm nhau hoặc chung tản nhiệt dẫn điện khi chưa cách điện.
3. Cấp nguồn với giới hạn dòng và theo dõi dòng vào. So với TP1, đo C1.1 và C2.2 trước ổn áp, C3.1 và C4.2 sau ổn áp. Giá trị danh định sau ổn áp xấp xỉ ±16,47 V. Mốc sàng lọc ban đầu cho độ lớn từng nhánh là 15,6–17,3 V, đầu vào ổn áp cần dư khoảng 3 V trở lên. Kiểm tra dao động LC, lúc bật/tắt và lệch tải. Dừng nếu một nhánh mất, sai dấu, quá nhiệt, sụt áp hoặc quá áp. Đo chênh U3.8–U3.4 cả lúc chuyển tiếp, giữ trong giới hạn nguồn hoạt động 36 V của [OPA2192ID](https://www.ti.com/lit/ds/symlink/opa2192.pdf).
4. Tắt nguồn, đợi xả tụ rồi lắp phần còn lại. Giữ J6 mở. Kiểm tra 3V3 từ DevKit, +3V3A sau FB1, TP2 khoảng 2,500 V với [LM4040](https://www.ti.com/lit/ds/symlink/lm4040-n.pdf). Khi firmware khởi động OFF, [MCP4922](https://ww1.microchip.com/downloads/en/DeviceDoc/22250A.pdf) phải về mã 2048/2048, TP3 gần 1,250 V và TP4 gần 0 V. Đo TP5 so với J7.LO. OLED hiển thị mức đặt.
5. Khi đã đạt các kiểm tra trên, tắt nguồn, lắp J6 và nối tải giả 1 MΩ song song khoảng 100 pF. Dùng đầu đo phù hợp, kiểm tra cả điện áp tức thời khi reset và chuyển thang. Thử với mức nhỏ trước, chưa nối thiết bị cần hiệu chuẩn.

## 4. Firmware và thao tác

Cấu hình [PlatformIO](../04_Firmware/platformio.ini) dùng esp32dev, espressif32 6.10.0 và Arduino-ESP32 2.0.17. Có thể dùng `pio run -t upload` từ thư mục `04_Firmware` với đúng DevKit. Nếu nạp bằng công cụ flash, dùng bốn tệp trong [bin](../04_Firmware/bin/) theo bảng dưới cho ESP32 cổ điển 4 MB. Không nạp riêng firmware.bin vào địa chỉ 0.

| Tệp | Địa chỉ |
|---|---|
| bootloader.bin | 0x1000 |
| partitions.bin | 0x8000 |
| boot_app0.bin | 0xE000 |
| firmware.bin | 0x10000 |

Khởi động ở OFF, DC 0 V. Xoay SW1 để chọn MODE, mức điện áp hoặc STEP. Nhấn ngắn để vào hoặc thoát chỉnh. Xoay khi chỉnh để đổi giá trị. Giữ từ 800 ms để bật hoặc tắt đầu ra. Nên chỉnh khi OFF vì thay đổi tín hiệu trong lúc ON sẽ ngắt rồi đóng lại K3.

Serial 115200 baud, mỗi lệnh một dòng, chữ hoa, dùng dấu chấm thập phân. Ví dụ với tải giả và J6 đã lắp, gửi từng dòng và đợi phản hồi. Dừng nếu trạng thái khác dự kiến.

```text
HELP
STATUS
SET DC 0.003
OUT ON
STATUS
OUT OFF
SET DC -0.003
OUT ON
OUT OFF
SET AC 0.003 1000
OUT ON
OUT OFF
```

- `SET DC` nhận −10 đến +10 V. `SET AC` nhận 0,003–10 V RMS và 50, 400 hoặc 1000 Hz. Khi OFF, SET chỉ lưu mục tiêu. Khi ON, firmware nhả K3, dừng cập nhật AC, đưa DAC về giữa, chờ 25 ms và kiểm tra phản hồi trước khi đổi thang. Khi cần đổi, K1/K2 nhả rồi chọn lại với khoảng chờ 15 ms mỗi bước. Firmware đặt tín hiệu mới, chờ 3 ms, đóng K3 và kiểm tra sau 25 ms.
- `STATUS` báo thang rơ-le hiện tại, chế độ, mục tiêu và mức GPIO34. `fb_n=1` ứng với tiếp điểm phụ mở, `fb_n=0` ứng với đóng. Thang hiện tại lúc OFF có thể khác thang sẽ dùng khi bật. Lệnh SET sai làm mất hiệu lực mức đặt cho đến khi đặt lại hợp lệ. Nếu báo FAULT, ngắt tải, kiểm tra J6, nguồn, DAC và tiếp điểm rồi khởi động lại. Khi truyền SPI lỗi, lệnh đưa DAC về giữa có thể không tới IC. Đo trực tiếp tại J7.
- GPIO23/18/5/19 lần lượt là MOSI, SCK, CS, LDAC. GPIO26/27 chọn K1/K2. GPIO17 điều khiển K3. Không dùng firmware của bản trước. Trên máy hiện sóng cần kiểm tra SPI 10 MHz, hai khung 16 bit và chu kỳ LDAC mục tiêu 25 µs khi đồng thời cập nhật OLED và Serial.

## 5. Thang đo và hiệu chỉnh

| r | Độ lớn DC hoặc RMS | K1 | K2 | Thang |
|---|---|---|---|---|
| 0 | Đến 0,100 V | Nhả | Nhả | /100 |
| 1 | Trên 0,100 đến 1,000 V | Nhả | Hút | /10 |
| 2 | Trên 1,000 đến 10,000 V | Hút | Nhả | ×1 |

Theo giá trị danh định, `V_DRV = 12 × V_FILT − 6 × V_REF`. Với 3 mV DC, mã lý tưởng là 2048/2499, bước tinh khoảng 6,66 µV. Mục tiêu 0,5% ở 3 mV chỉ cho phép sai lệch 15 µV. Tải 1 MΩ chỉ nhận 3 nA. [Omron](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf) nêu điều kiện tham chiếu độ tin cậy 10 µA tại 10 mV DC. Cần đo riêng độ lặp tiếp điểm, rò D11 và sức điện động nhiệt sau khi cuộn hút nóng lên.

1. Đợi ổn nhiệt, ghi tải, băng thông, nhiệt độ và độ không đảm bảo của máy đo. Thử 0, ±3 mV, ±30 mV, hai phía ngưỡng 100 mV và 1 V, rồi ±10 V. Đo RMS thật ở cả ba tần số, kiểm đỉnh 10 V RMS khoảng 14,14 V có bị bẹt, đo thêm thành phần DC, THD và nhiễu. Thử tải dự kiến vì riêng 100 kΩ tại /10 có thể gây hụt khoảng 0,316%.
2. Dùng `CAL SHOW` đọc bảng. Khi OFF, `CAL SET r m gain off_mV` ghi vào RAM. m lần lượt là 0 DC, 1 AC 50 Hz, 2 AC 400 Hz, 3 AC 1000 Hz. gain từ 0,95 đến 1,05. Giới hạn trị tuyệt đối của offset lần lượt 0,5 / 5 / 50 mV theo thang. Mức đặt cần thỏa giới hạn 14,6 V đỉnh ở driver sau bù.
3. Bắt đầu từ hệ số mặc định. Với DC, khớp đường thẳng `V_đo = gain × V_đặt + offset` ở nhiều điểm cùng thang, đổi offset sang mV. Với AC, lấy tỷ số RMS và đo offset DC riêng. `CAL SET 0 0 1.000000 0.000` đưa hệ số DC của /100 về mặc định trong RAM. Kiểm tra lại ở điểm độc lập. `CAL SAVE` ghi bảng vào NVS. `CAL RESET` khôi phục **và lưu** toàn bộ mặc định. Chỉ ghi khi OFF.
4. Lặp thử khi nóng, khi đổi thang hai chiều, reset, mất nguồn và khi J6 mở với tải giả. Lưu dạng sóng HI–LO. Chỉ chấp nhận dải điện áp, tần số và tải đã được đo xác nhận. [Kết quả mô phỏng](../03_Mo_phong/Sim_Report.md) chỉ là giá trị tham khảo của mô hình.

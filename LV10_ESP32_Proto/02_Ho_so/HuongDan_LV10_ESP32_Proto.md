# Hướng Dẫn Thiết Kế, Lắp Ráp & Hiệu Chỉnh — LV10_ESP32_Proto (v1.0)

## 1. Tổng quan & Điểm cải tiến so với `LV10_RevA`

`LV10_ESP32_Proto` là bản **Prototype v1 thực dụng** cho dải thấp áp an toàn **3 mV đến 10 V** (`DC+` / `DC-` và sóng sin `AC 50 Hz / 400 Hz / 1.000 Hz` tính theo RMS), tải trở kháng cao (`<= 10 mA`), độ chính xác mục tiêu **±0,5% đến 1%** sau khi hiệu chỉnh lưu vào NVS.

| Hạng mục | `LV10_RevA` (Bản cũ) | `LV10_ESP32_Proto` (Bản mới) |
|---|---|---|
| Vi điều khiển & Giao diện | NUCLEO-F401RE, chỉ điều khiển qua USB COM trên PC | **ESP32 DevKit V1 (30P)** + **OLED 0.96" I2C** + **EC11 Encoder**, chạy độc lập hoàn toàn |
| Nguồn analog | Bắt buộc nguồn bàn `±16 V` đắt tiền, dễ hỏng nếu ngược cực | Tự cấp từ **USB 5V / J1** qua module cách ly **A0524S-2WR3 (±24V)** + lọc LC + ổn áp **L78L18 / L79L18 (±18 V)**, đủ dự trữ cho đỉnh `±14,14 V` ở 10 V RMS |
| DAC & Độ phân giải | `AD5683R` (MSOP-10 pitch 0.5 mm khó hàn, đắt) | **MCP4922 (SOIC-14)** chân to dễ hàn + kỹ thuật **Coarse/Fine 2 kênh** (`7,32 µV/LSB` ở thang `/100` -> 3 mV rất mịn) |
| Op-Amp & Tầng lọc | `OPA189` đắt, nguồn ±16 V | **NE5532DR (SOIC-8)** giá rẻ (~6k), chạy `±18 V`, bộ chia thang đặt **sau** tầng đệm giúp giảm 10×–100× offset & nhiễu tại thang mV |
| Chuyển thang | `TMUX6104` (TSSOP-14 pitch 0.65 mm) | 3 rơ-le **G5V-2 / HK19F** chân cắm THT chống chập, mặc định tắt về `/100` + rơ-le ngắt đầu ra `K3` |
| Bảo vệ | Thiếu bảo vệ ngược cực, quá áp nguồn và TVS cọc ra | Đủ **SS24 + PTC 500mA** (5V), **SS14 + SMBJ26A** (±24V), **SS14 clamp** (±18V), **47 Ω 0.5W + SMBJ18CA** tại cọc ra `J7` |

---

## 2. Nguyên lý hoạt động tóm tắt

1. **Tạo sóng & DC bằng kỹ thuật Coarse + Fine (`U2` MCP4922 + `U3A` NE5532)**:
   - Hai kênh DAC 12-bit (`VREFA = VREFB = 2,500 V` từ `U1` LM4040) được cộng qua hai điện trở `R14 = 10 kΩ` (Kênh A thô) và `R15 = 100 kΩ` (Kênh B tinh, trọng số chính xác `1/10`) ngay tại đầu vào mạch lọc thông thấp bậc 2 **Sallen-Key Butterworth** (`fc ≈ 7,86 kHz`, cắt nhiễu bậc thang `40 kHz` gần `-30 dB`).
   - Tại dải rất nhỏ (`3 mV .. 10 mV` trên thang `/100`), firmware giữ Kênh A ở giữa dải (`1,250 V`) và chỉ dùng Kênh B -> độ phân giải thực tế tại cọc ra đạt **~7,32 µV/LSB** (`3 mV RMS` có hơn `1.150` bước đỉnh-đỉnh!).
2. **Dịch mức lưỡng cực (`U3B` NE5532)**:
   - Công thức truyền đạt: $V_{DRV} = 12 \cdot V_{FILT} - 6 \cdot V_{REF} \in [-15,0\text{ V}, +15,0\text{ V}]$, điểm `0,000 V` tại `1,250 V`.
3. **Bộ chia 3 thang sau tầng đệm + Ngắt đầu ra an toàn (`K1, K2, K3`)**:
   - Thang chia: `R21 = 2,7 kΩ`, `R22 = 270 Ω`, `R23 = 30 Ω` (tổng `3,000 kΩ` chia chính xác `x1`, `/10`, `/100`).
   - Thứ tự đóng cắt phần cứng: luôn hạ DAC về `0 V` -> ngắt `K3` (`RLY_OUT_EN = 0`) -> đợi 15 ms -> chuyển `K1`/`K2` -> đợi 15 ms -> mới đóng `K3` và kiểm tra phản hồi tiếp điểm `OUT_FB_N` (`GPIO34`). Khi ngắt, `OUT_HI` được xả qua `R27 = 1 kΩ` xuống `GND`.

---

## 3. Quy trình kiểm tra trước khi đóng tải (BẮT BUỘC cho lần cấp điện đầu)

1. **Kiểm tra nguội bằng đồng hồ VOM**:
   - Tháo jumper `J6 (ARM_LINK)` và chưa cắm module `ESP32` / `OLED` / tải.
   - Đo điện trở giữa `+5V`, `+3V3`, `+18V`, `-18V` với `GND` để chắc chắn không chạm chập mối hàn.
   - Kiểm tra đúng chiều `VCC / GND` của module OLED trước khi cắm vào `J5`.
2. **Cấp nguồn 5V & kiểm tra các rail điện áp (`J6` vẫn MỞ)**:
   - Cấp 5V qua `J1` (hoặc cắm USB vào ESP32). Đèn xanh `D12` sáng.
   - Đo điện áp tại các điểm thử `TP` / tụ:
     - `+5V`: `4,7 V .. 5,1 V`
     - `+3V3`: `3,25 V .. 3,35 V`
     - `TP2 (VREF_2V5)`: `2,495 V .. 2,505 V`
     - Trên `C3 (+)`: **`+17,5 V .. +18,5 V`**; trên `C4 (-)`: **`-17,5 V .. -18,5 V`**.
3. **Kiểm tra tín hiệu trước rơ-le (`J6` vẫn MỞ)**:
   - Nạp firmware cho ESP32 (`04_Firmware/`). Khi khởi động, màn hình OLED hiển thị `OFF` (an toàn).
   - Đặt `DC +5.000 V`, gắn jumper `J6`, nhấn giữ nút encoder 1 giây (hoặc gửi lệnh Serial `OUT ON`), đèn đỏ `D13` sáng -> đo `TP4 (V_DRV)` và `J7 (OUT_HI/LO)` đạt ~`+5,00 V`.
   - Thử chuyển thang qua `100 mV` (`/100`), `1 V` (`/10`), `10 V` (`x1`), và các mức `AC 50 / 400 / 1000 Hz`.

---

## 4. Điều khiển & Hiệu chỉnh NVS

### Điều khiển trực tiếp bằng OLED + Núm xoay EC11
- **Xoay núm**: Di chuyển con trỏ giữa `MODE` (`DC / AC`), `V_SET` (`3 mV .. 10 V`), `FREQ` (`50 / 400 / 1000 Hz`), `STEP` (`1 mV / 10 mV / 100 mV / 1 V`).
- **Nhấn ngắn (< 0,6 s)**: Chuyển giữa chế độ chọn mục và chế độ chỉnh giá trị mục đang chọn.
- **Nhấn giữ (>= 0,8 s)**: Bật / Tắt đầu ra (`OUT ON` / `OUT OFF`).

### Lệnh Serial phụ trợ (`115200 baud`) & Hiệu chỉnh NVS
```text
HELP
STATUS
SET DC 3.300          # Đặt +3.300 V DC
SET DC -0.030         # Đặt -30 mV DC
SET AC 10.000 1000    # Đặt 10.000 V RMS tại 1000 Hz
OUT ON
OUT OFF
CAL SHOW              # Xem bảng hệ số hiệu chỉnh theo thang & tần số
CAL SET 2 0 1.0020 0.50   # Hiệu chỉnh Thang 2 (x1), DC (mode 0): gain=1.0020, offset=+0.50 mV
CAL SAVE              # Lưu vĩnh viễn vào ESP32 NVS (kèm CRC32)
CAL RESET             # Khôi phục hệ số mặc định
```
*Lưu ý chỉ số thang `rng`: `0 = /100 (<=100mV)`, `1 = /10 (<=1V)`, `2 = x1 (<=10V)`. Chỉ số chế độ `mode`: `0 = DC`, `1 = AC 50Hz`, `2 = AC 400Hz`, `3 = AC 1000Hz`.*

---

## 5. Giới hạn an toàn
- **CHỈ DÙNG CHO THẤP ÁP (tối đa 10 V RMS / ±14,14 V đỉnh)**. Không đấu nối vào nguồn lưới 220 VAC hay mạch cao áp 300 V.
- Tải khuyên dùng: đầu vào đồng hồ vạn năng / máy hiện sóng (`>= 100 kΩ`, dòng `<= 10 mA`). Không cấp nguồn ngoài ngược vào cọc `J7 (HI/LO)`.

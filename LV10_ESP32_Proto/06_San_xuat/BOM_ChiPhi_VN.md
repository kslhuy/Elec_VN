# Bảng Vật Tư (BOM) & Dự Toán Chi Phí — LV10_ESP32_Proto

Toàn bộ linh kiện được chọn theo tiêu chí **phổ thông, dễ mua trên Shopee / Lazada / các shop linh kiện điện tử Việt Nam (Hshop, Nshop, Banlinhkien, Thegioiic) hoặc LCSC**, dễ hàn tay (chân cắm THT, 0805, 1206, SOIC-8/14, SOT-23 — không có QFN/BGA/MSOP-0.5mm).

## 1. Dự toán chi phí trọn bộ 1 máy Prototype

| Nhóm linh kiện | Linh kiện tiêu biểu | Nguồn mua gợi ý tại VN | Chi phí ước tính (VNĐ) |
|---|---|---|---:|
| Vi điều khiển & Giao diện | ESP32 DevKit V1 30P (85k) + OLED 0.96" I2C (45k) + EC11 (12k) | Shopee / Hshop / Nshop | 142.000 đ |
| Nguồn đôi cách ly & Ổn áp ±18V | `A0524S-2WR3` (45k) + `L78L18`/`L79L18` (6.5k) + Cuộn cảm/Tụ/TVS/Schottky (24.5k) | Shopee / Thegioiic / LCSC | 76.000 đ |
| DAC, Vref & Op-Amp | `MCP4922-E/SL` SOIC-14 (42k) + `LM4040BIM3-2.5` (12k) + `NE5532DR` (6k) | Thegioiic / LCSC / Shopee | 60.000 đ |
| Rơ-le thang đo & Ngắt an toàn | 3× `G5V-2-5VDC` (hoặc `HK19F-DC5V-SHG`) + 3× `AO3400A` + `1N4148W` | Shopee / Banlinhkien | 60.000 đ |
| Điện trở chính xác & Thụ động | 9× điện trở 0,1% 0805 (22.5k) + 18× trở 1% + 21× tụ SMD + Cọc Domino | LCSC / Shopee / Hshop | 54.600 đ |
| PCB 2 lớp (140 × 90 mm) | Đặt JLCPCB / PCBWay (chia đều lô 5 bo ~150k/lô) | JLCPCB / xưởng PCB VN | 30.000 đ |
| **TỔNG CỘNG (1 BO HOÀN CHỈNH)** | *(~17 USD / bo, chưa tính phí ship)* | | **~422.600 đ** |

> **Mẹo tiết kiệm cho bản thử nghiệm đầu**: Nếu chưa mua kịp điện trở `0,1%`, có thể hàn điện trở `1%` phổ thông (giá chỉ ~200 đ/con) rồi dùng tính năng hiệu chỉnh lưu NVS trong firmware ESP32 để đạt độ chính xác **±0,5% đến 1%**. Khi có đồng hồ chuẩn tốt hơn chỉ cần thay 9 con trở `0,1%` vào đúng vị trí cũ mà không phải làm lại PCB.

## 2. Lưu ý tương thích linh kiện thay thế
- **Module nguồn cách ly `PS1`**: Tương thích chân chuẩn SIP-7 `A0524S-2WR3`, `B0524S-2W` (cùng sơ đồ chân `1:+Vin, 2:-Vin, 4:-Vo, 5:0V, 6:+Vo`). Nếu dùng loại `A0515S-2WR3` (±15 V) thì bỏ qua `U4`/`U5` và nối tắt chân VI–VO không khuyến khích vì ở `10 V RMS` đỉnh sin đạt `±14,14 V` cần nguồn `±18 V` để `NE5532` không bị cắt đỉnh.
- **Rơ-le `K1..K3`**: Chuẩn chân `G5V-2` (8 chân DPDT bước `2.54 mm / 7.62 mm`) lắp vừa cả `Omron G5V-2-5VDC` lẫn `HK19F-DC5V-SHG` giá rẻ (~6k/con).
- **OLED 0.96" (`J5`)**: Lưu ý kiểm tra thứ tự 4 chân trên module OLED mua ngoài (`GND - VCC - SCL - SDA` khớp đúng với `J5` trên PCB). Một số module OLED đảo chân `VCC - GND`, nhớ kiểm tra trước khi cắm!
- **Tụ `C22, C24` (4.7 µF trên nhánh ±18 V)**: Bắt buộc chọn loại chịu áp **≥ 35 V** (hoặc 50 V X7R 0805/1206).

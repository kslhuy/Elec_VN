# LV10 v1.1 · Mô phỏng ngspice

![Đáp tuyến và hai biên độ đầu ra](Sim_Plots.png)

## 1. Phạm vi

Mạch dùng nguồn lý tưởng ±16,47 V và tham chiếu 2,500 V. Mô hình một cực của U3 giả định GBW 10 MHz, biên dự phòng 0,5 V, trở ra vòng hở 10 Ω, offset 5 µV và bias 5 pA ở mỗi kênh. Đây là mô hình gần đúng tự viết cho [OPA2192](https://www.ti.com/lit/ds/symlink/opa2192.pdf). Coi mỗi tầng tiếp điểm có 0,1 Ω, D11 tương đương 350 pF. Chưa mô hình hóa rò, sai số DAC, phân tán linh kiện, nguồn chuyển mạch, nhiệt, nhiễu hay độ ổn định với tải điện dung thực. Không suy ra khả năng chịu chập.

DC dùng mã DAC lượng tử. AC dùng thành phần cơ bản của bảng mẫu lượng tử sau bù và suy hao giữ mẫu. Các ca quá độ dùng PWL 40 kHz, tải 1 MΩ song song 100 pF, tính RMS chu kỳ cuối và ước lượng THD chỉ với hài 2–9. Hiệu chỉnh mặc định.

## 2. Kết quả danh định

- Tần số cắt −3 dB xấp xỉ 7865 Hz. Ở 1 kHz, sai lệch lọc +0.1445%. Tại 40 kHz, đáp ứng -29.21 dB.
- 140/140 ca có |sai số| ≤ 0,5%. Lớn nhất 0.31726%. Chi tiết trong [bảng quét](Transfer_Results.csv).
- Tải gồm 100 kΩ, 1 MΩ và 10 MΩ song song 100 pF, thêm 1 MΩ song song 1 nF. Kết quả chỉ áp dụng cho mô hình trên.

## 3. Kết quả mô phỏng quá độ 12-bit DAC PWL (40 kHz)
| Kịch bản | Đặt (Vrms) | Tần số | Thang | Mô phỏng (Vrms) | Đỉnh (V) | DC Offset (mV) | Sai số (%) | THD (%) |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|
| 10V_1kHz | 10.0 | 1000 Hz | x1 | 10.0135 | 14.1572 | -0.1361 | +0.1349 | 0.0010 |
| 1V_1kHz | 1.0 | 1000 Hz | /10 | 1.00108 | 1.41534 | -0.0136 | +0.1078 | 0.0010 |
| 300mV_400Hz | 0.3 | 400 Hz | /10 | 0.299975 | 0.424214 | -0.0136 | -0.0085 | 0.0019 |
| 30mV_50Hz | 0.03 | 50 Hz | /100 | 0.0299975 | 0.0424254 | -0.0014 | -0.0085 | 0.0011 |
| 3mV_1kHz | 0.003 | 1000 Hz | /100 | 0.00300431 | 0.00424914 | -0.0014 | +0.1436 | 0.0233 |

## 4. Khảo sát ảnh hưởng của tải đến đầu ra (10 V DC, thang x1)
| Trường hợp | Tải (Ω) | V_out (V) | Dòng tải (mA) | Công suất trên R24 (47 Ω) (mW) | Sụt áp (%) |
|---|---:|---:|---:|---:|---:|
| 1M | 1000000.0 | 9.999483 | 0.010 | 0.00 | 0.005 |
| 100k | 100000.0 | 9.995238 | 0.100 | 0.00 | 0.048 |
| 10k | 10000.0 | 9.952977 | 0.995 | 0.05 | 0.470 |
| 5mA_load_2k | 2000.0 | 9.769397 | 4.885 | 1.12 | 2.306 |
| 10mA_load_1k | 1000.0 | 9.549231 | 9.549 | 4.29 | 4.508 |

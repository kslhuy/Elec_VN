# Báo cáo Mô phỏng SPICE (ngspice 47) — LV10_ESP32_Proto

- **Trình mô phỏng**: KiCad 10 bundled `ngspice.dll`
- **Nguồn nuôi op-amp**: `±18.0 V` (từ `A0524S-2WR3` qua `L78L18ACZ` / `L79L18ACZ`)
- **Tổng số kịch bản quét DC/AC**: 105 (7 mức: 3 mV, 10 mV, 30 mV, 100 mV, 300 mV, 1 V, 10 V × 5 chế độ × 3 tải)

## 1. Kết quả lọc thông thấp Sallen-Key (U3A)
- Tần số cắt `-3 dB`: **7864.9 Hz**
- Sai lệch biên độ tại `1.000 Hz`: **+0.1445%**
- Suy giảm tần số lấy mẫu DAC `40 kHz`: **-29.21 dB**

## 2. Kết quả quét DC & AC (Steady-State AC/OP)
- Sai số tuyệt đối lớn nhất (trước hiệu chỉnh phần mềm): **0.07083%** (giới hạn mục tiêu ±0,5%)
- Toàn bộ 105/105 trường hợp đạt chuẩn: **PASS**

## 3. Kết quả mô phỏng quá độ 12-bit DAC PWL (40 kHz)
| Kịch bản | Đặt (Vrms) | Tần số | Thang | Đo SPICE (Vrms) | Đỉnh (V) | DC Offset (mV) | Sai số (%) | THD (%) |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|
| 10V_1kHz | 10.0 | 1000 Hz | x1 | 10.0118 | 14.154 | -0.1506 | +0.1183 | 0.0656 |
| 1V_1kHz | 1.0 | 1000 Hz | /10 | 1.00091 | 1.41502 | -0.0151 | +0.0912 | 0.0656 |
| 300mV_400Hz | 0.3 | 400 Hz | /10 | 0.299939 | 0.424165 | -0.0150 | -0.0204 | 0.0021 |
| 30mV_50Hz | 0.03 | 50 Hz | /100 | 0.0299939 | 0.0424205 | -0.0015 | -0.0204 | 0.0011 |
| 3mV_1kHz | 0.003 | 1000 Hz | /100 | 0.00300395 | 0.00424878 | -0.0015 | +0.1318 | 0.0233 |

## 4. Kiểm tra tải và ngắn mạch đầu ra (10 V DC, thang x1)
| Trường hợp | Tải (Ω) | V_out (V) | Dòng tải (mA) | Công suất trên R47Ω (mW) | Sụt áp (%) |
|---|---:|---:|---:|---:|---:|
| 1mA_load_10k | 10000.0 | 9.951263 | 0.995 | 0.05 | 0.487 |
| 5mA_load_2k | 2000.0 | 9.767328 | 4.884 | 1.12 | 2.327 |
| 10mA_load_1k | 1000.0 | 9.546754 | 9.547 | 4.28 | 4.532 |
| DEAD_SHORT_0.1R | 0.1 | 0.006189 | 61.886 | 180.00 | 99.938 |

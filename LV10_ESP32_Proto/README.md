# LV10_ESP32_Proto (v1.0) — Nguồn Điện Áp AC/DC Đa Thang Thấp Áp (3 mV – 10 V)

Bản **Prototype v1** độc lập, đơn giản, chi phí thấp (~422.600 đ/bo), dùng linh kiện phổ thông dễ mua tại Việt Nam / Shopee / LCSC và dễ hàn tay (THT, 0805, 1206, SOIC-8/14, SOT-23). Không ghi đè lên thư mục `LV10_RevA`.

![3D Render PCB LV10_ESP32_Proto](07_3D/LV10_ESP32_Proto_3D_Iso.png)

## Thông số chính
- **Dải điện áp**: `3 mV` đến `10 V` (`DC+` / `DC-` và `AC` sin `50 Hz`, `400 Hz`, `1.000 Hz` RMS), một cặp cọc `J7 (HI/LO)`.
- **Tải mục tiêu**: Đầu vào đồng hồ đo / máy hiện sóng trở kháng cao (`<= 10 mA`).
- **Nguồn nuôi**: Chạy trực tiếp từ `5 V` USB của ESP32 hoặc domino `J1` -> module cách ly `A0524S-2WR3` (`±24 V`) -> lọc LC & ổn áp tuyến tính `L78L18` / `L79L18` (`±18,0 V`), đủ khoảng dự trữ cho đỉnh sin `±14,14 V` ở `10 V RMS`.
- **Kiến trúc tín hiệu**: `ESP32 DevKit V1` -> `MCP4922` (2 kênh 12-bit ghép Coarse + Fine `10k/100k`) -> Lọc thông thấp Sallen-Key `NE5532` (`fc ≈ 7,86 kHz`) -> Dịch mức lưỡng cực `±15 V` -> Bộ chia thang chính xác `2,7k / 270R / 30R` (`x1`, `/10`, `/100`) -> Rơ-le ngắt đầu ra `K3` + trở bảo vệ `47 Ω` + TVS `SMBJ18CA`.

## Cấu trúc thư mục
| Thư mục | Nội dung |
|---|---|
| `01_KiCad` | Dự án KiCad 10 (`LV10_ESP32_Proto.kicad_pro`, `.kicad_sch`, `.kicad_pcb` 2 lớp, `.kicad_sym`) |
| `02_Ho_so` | Sơ đồ PDF/SVG, PCB Top/Bottom SVG, `Pinout.csv`, hướng dẫn lắp ráp & hiệu chỉnh (`HuongDan_LV10_ESP32_Proto.md`) |
| `03_Mo_phong` | Script & netlist `ngspice` (`run_sim.py`), `Transfer_Results.csv`, `Transient_Results.csv`, `Sim_Report.md`, `Sim_Plots.png` |
| `04_Firmware` | Mã nguồn PlatformIO/Arduino (`src/main.cpp`, `include/*`) và bộ test C++17 (`test/test_core_host.cpp`) |
| `05_Kiem_tra` | Báo cáo `ERC.rpt`, `DRC.rpt` và tổng hợp `Verification_Summary.txt` |
| `06_San_xuat` | Bộ Gerber/Excellon (`LV10_ESP32_Proto_Gerber_Drill.zip`), `CPL.csv`, `BOM.csv`, dự toán `BOM_ChiPhi_VN.md` |
| `07_3D` | Mô hình `LV10_ESP32_Proto.step` và 3 ảnh render raytraced 3D |
| `scripts` | Script tái tạo toàn bộ dự án KiCad 10 (`build_kicad_project.py`) |

## Trạng thái kiểm tra tự động
- **KiCad 10 ERC**: `0` lỗi, `0` cảnh báo.
- **KiCad 10 PCB DRC + Parity**: `0` lỗi DRC, `0` net hở, `0` lỗi schematic parity.
- **SPICE (`ngspice 47`)**: `105/105` trường hợp DC/AC đạt sai số mô hình `<= 0,071%`, mô phỏng quá độ `10 V RMS @ 1 kHz` đạt `0,066%` THD (không cắt đỉnh), `3 mV RMS @ 1 kHz` đạt `0,023%` THD.
- **Firmware Host C++17 Tests**: `PASS` 100% (`g++ -Wall -Wextra -Werror`).

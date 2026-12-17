# LV10 ESP32 Proto v1.1

**Bản thử nghiệm 140 × 90 mm, hai lớp.** Đã đối chiếu sơ đồ, PCB đã lưu và dữ liệu sản xuất lấy từ ZIP. Firmware ESP32 đã biên dịch và chạy kiểm thử trên máy tính. Chưa lắp hay đo bo thật. Chỉ nên làm mẫu sau khi khớp kích thước linh kiện và bản xem trước của xưởng.

**Trước khi cấp nguồn** hãy tháo J6 ARM, để J7 trống và xem [bảng chọn J8](02_Ho_so/HuongDan_LV10_ESP32_Proto.md). J7.LO chung mass USB. Mở J8 khi dùng đồng thời J1 và USB. Không ghép nguồn ngoài vào J2 khi lắp PS1.

![Mặt linh kiện của bo v1.1](07_3D/LV10_ESP32_Proto_3D_Iso.png)

## Hồ sơ hiện hành

| Nhu cầu | Tệp |
|---|---|
| Sửa thiết kế bằng KiCad 10 | [Dự án](01_KiCad/LV10_ESP32_Proto.kicad_pro) · [Schematic](01_KiCad/LV10_ESP32_Proto.kicad_sch) · [PCB](01_KiCad/LV10_ESP32_Proto.kicad_pcb) |
| Đọc sơ đồ và đi dây | [PDF](02_Ho_so/LV10_ESP32_Proto_Schematic.pdf) · [SVG](02_Ho_so/LV10_ESP32_Proto_Schematic.svg) · [Mặt trên](02_Ho_so/PCB_Top.svg) · [Mặt dưới](02_Ho_so/PCB_Bottom.svg) |
| Đặt bo trần | **[Gerber và khoan, 9 tệp](06_San_xuat/LV10_ESP32_Proto_Gerber_Drill.zip)** · [Sơ đồ khoan mạ](06_San_xuat/Gerber/LV10_ESP32_Proto-PTH-drl_map.pdf) · [Khoan không mạ](06_San_xuat/Gerber/LV10_ESP32_Proto-NPTH-drl_map.pdf) |
| Mua linh kiện | [BOM](06_San_xuat/BOM.csv) · [Phần chi phí đã biết](06_San_xuat/BOM_ChiPhi_VN.md) · [CPL](06_San_xuat/LV10_ESP32_Proto_CPL.csv) |
| Xem lắp ráp | [Mặt trên](07_3D/LV10_ESP32_Proto_3D_Top.png) · [Mặt dưới](07_3D/LV10_ESP32_Proto_3D_Bottom.png) · [STEP](07_3D/LV10_ESP32_Proto.step) · [GLB](07_3D/LV10_ESP32_Proto.glb) |
| Nạp và thử | [Hướng dẫn lắp, vận hành và hiệu chỉnh](02_Ho_so/HuongDan_LV10_ESP32_Proto.md) · [Pinout](02_Ho_so/Pinout.csv) · [PlatformIO](04_Firmware/platformio.ini) · [Mã chính](04_Firmware/src/main.cpp) · [Bốn tệp nạp](04_Firmware/bin/) |
| Xem kết quả | [Tổng hợp](05_Kiem_tra/Verification_Summary.txt) · [Kiểm tra ZIP](05_Kiem_tra/ZIP_CAM.txt) · [Đồng trên](05_Kiem_tra/ZIP_gtl.svg) · [Đồng dưới](05_Kiem_tra/ZIP_gbl.svg) · [Mô phỏng](03_Mo_phong/Sim_Report.md) · [SHA-256](05_Kiem_tra/SHA256SUMS.txt) |

## Phạm vi sử dụng

Mục tiêu là nguồn tín hiệu DC −10 đến +10 V và sin 3 mV đến 10 V RMS tại 50, 400 hoặc 1.000 Hz. Dùng tải đo trở kháng cao, ưu tiên 1 MΩ trở lên và điện dung nhỏ. Chưa xác nhận độ chính xác ở 3 mV, nhiễu, méo, tải điện dung, dung sai, trôi nhiệt hay khả năng chịu sự cố trên phần cứng.

- V1.1 dùng OPA2192ID với LM317T và LM337T cho nguồn danh định ±16,47 V. PS1 là A0524S-2WR3 hai đầu ra, đầu vào J1 dự kiến 5,2 V ổn áp. Nguồn 3,3 V do DevKit cấp.
- Đã đặt lại cụm cấp nguồn, DAC, hồi tiếp và chia áp. Đã lưu vùng đồng GND, dời lỗ via khỏi pad SMD và cập nhật lỗ rơ-le, hướng đầu nối, ký hiệu và hình 3D.
- Chỉ dùng firmware v1.1 cho bo này. K3 chuyển sang **GPIO17 tại J4.9**. Phản hồi K3 trên GPIO34 dùng tiếp điểm phụ. Khi đổi tín hiệu, firmware ngắt K3 trước khi đặt thang và nạp DAC.
- CPL gồm 103 vị trí. BOM có thêm DevKit, OLED và PCB. Phần đã có đơn giá chỉ là 405.300 đồng. Còn thiếu báo giá của nhiều linh kiện, gồm U3, U4 và U5.

## Kiểm tra lại khi có thay đổi

Mở PowerShell tại thư mục này. Dùng KiCad 10.0 với thư viện chuẩn trên Windows, Python 3.11 có gerbonara 1.5.0, shapely 2.2.0 và Pillow, trình biên dịch g++ hỗ trợ C++17 và PlatformIO CLI.

```powershell
python scripts/verify_zip.py
python scripts/host_tests.py
python 03_Mo_phong/run_sim.py
pio run --project-dir 04_Firmware
```

Để xuất lại sau sửa CAD, đổ đồng và lưu PCB trong KiCad rồi chạy `python scripts/release.py`. Chương trình kiểm tra file đã lưu, xuất và đọc lại ZIP, cập nhật BOM, pinout, ảnh và 3D. Có thể thêm `--fab` để chỉ chạy phần kiểm tra và sản xuất hoặc `--graphics` để chỉ xuất hình. Sau khi sửa mã nguồn cần cập nhật riêng các tệp nạp và chạy lại kiểm thử. Sau khi soát và cập nhật báo cáo cùng mã SHA-256 của ZIP Gerber, chạy `python scripts/package.py` để tạo danh sách SHA-256 và gói bàn giao v1.1 ở thư mục cha.

**Lưu ý khi tái tạo từ mã.** `scripts/build_kicad_project.py` ghi đè sơ đồ, thư viện ký hiệu, PCB và thiết lập dự án, sau đó tính vùng đồng, lưu và mở lại để DRC. Chỉ chạy khi muốn dựng lại thiết kế từ mã nguồn trong `scripts`. Thay đổi bằng tay trong KiCad có thể bị mất.

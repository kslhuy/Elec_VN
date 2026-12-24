# LV10 S3 v2.0 · Nguồn điện áp kiểm tra vôn kế

[**Xem máy 3D trực tuyến**](https://lv10-s3-explorer.huyq1471.chatgpt.site/#whole) · [Xem 21 đoạn dây](https://lv10-s3-explorer.huyq1471.chatgpt.site/#wires) · [Hồ sơ kỹ thuật](LV10_S3/README.md) · [Tải bộ thiết kế](LV10_S3_v2.0.zip)

LV10 S3 dùng ESP32-S3-WROOM-1-N8 hàn trực tiếp trên PCB bốn lớp 140 × 90 mm, màn hình TFT 2,8″ và núm xoay EC11. Máy có thể đặt điện áp DC từ −10 đến +10 V hoặc sóng sin từ 3 mV đến 10 V RMS ở 10–2.000 Hz. Nhánh MON theo dõi điện áp DC tại đầu ra.

**Thiết kế thử nghiệm, chưa đo trên bo thật.** Dùng với vôn kế trở kháng cao. 10 V RMS hình sin tương ứng 14,14 V đỉnh. LO chung GND. Không nối HI hoặc LO vào nguồn ngoài hay điện lưới.

## Bắt đầu

Giải nén bộ thiết kế, mở [LV10_S3/Mo-dau.html](LV10_S3/Mo-dau.html) bằng Chrome hoặc Edge để xem ngoại tuyến. Có thể [thử mặt điều khiển](LV10_S3/Thu-may.html) và [xem cụm máy](LV10_S3/07_3D/May-3D.html) mà không cần cài KiCad.

| Công việc | Tệp và hướng dẫn |
|---|---|
| Xem và chỉnh sửa mạch | [Sơ đồ 9 trang](LV10_S3/02_Ho_so/LV10_S3.pdf) · [KiCad 10](LV10_S3/01_KiCad/LV10_S3.kicad_pro) · [Vị trí hàn](LV10_S3/02_Ho_so/Lap-bo.pdf) |
| Mua linh kiện | [Dự toán có MON](LV10_S3/08_Mua_hang/LV10-S3-Du-toan-MON.xlsx) · [Tra mã và nơi bán](LV10_S3/08_Mua_hang/LV10-S3-Mua-hang.html) · [Chọn cấu hình lắp](LV10_S3/Mua-linh-kien.md) |
| Đặt PCB và hàn | [Hướng dẫn chế tạo](LV10_S3/Che-tao.md) · [Gerber và khoan](LV10_S3/06_San_xuat/LV10_S3_Gerber_Drill.zip) · [Lắp có MON](LV10_S3/06_San_xuat/Assembly_With_MON.zip) |
| In vỏ và đi dây | [Ba tệp STL](LV10_S3/08_Mua_hang/LV10-S3-Vo-in-3D.zip) · [STEP có dây](LV10_S3/07_3D/Case/LV10_S3_Cabled.step) · [Bảng đấu dây](LV10_S3/02_Ho_so/Day-noi.csv) · [Cơ khí](LV10_S3/Co-khi.md) |
| Nạp và kiểm tra | [Firmware](LV10_S3/Firmware.md) · [Mô phỏng và hiệu chỉnh](LV10_S3/Analog.md) · [Kết quả kiểm tra thiết kế](LV10_S3/05_Kiem_tra/) |
| Dựng lại trình xem | [Trình xem PCB](PCB-3D/README.md) · [Cấu hình trang 3D](LV10_S3/Web-3D.md) · [Gói web độc lập](LV10_S3_Web.zip) |

# Elec_VN

## Nguồn điện áp AC/DC đa thang LV10

Chọn đúng phiên bản bo trước khi dùng sơ đồ, firmware hoặc dữ liệu sản xuất. Cả ba thiết kế đều đang ở giai đoạn thử nghiệm và chưa có kết quả đo trên bo thật.

| Bo mạch | Vi điều khiển | Tài liệu |
| --- | --- | --- |
| [ESP32 Proto v1.1](LV10_ESP32_Proto/README.md) | ESP32 | [Lắp và thử bo](LV10_ESP32_Proto/02_Ho_so/HuongDan_LV10_ESP32_Proto.md) · [Kiểm tra Gerber và firmware](LV10_ESP32_Proto/05_Kiem_tra/Verification_Summary.txt) |
| [Rev B](LV10_RevB/README.md) | STM32 | [Thử bo đầu tiên](LV10_RevB/02_Ho_so/Thu_bo_dau_tien.md) · [Kết quả kiểm tra](LV10_RevB/05_Kiem_tra/Verification.txt) |
| [Rev A](LV10_RevA/README.md) | STM32 | [Hướng dẫn](LV10_RevA/02_Ho_so/LV10_HuongDan.pdf) · [Kết quả kiểm tra](LV10_RevA/05_Kiem_tra/Verification.txt) |

Để xem cả ba bo ngoại tuyến, tải [Xem-3D.html](Xem-3D.html) về máy rồi mở bằng Chrome hoặc Edge. [Hướng dẫn trình xem](PCB-3D/README.md) mô tả cách tìm linh kiện, xem từng lớp đồng và xuất ảnh.

## Bài tập vi điều khiển 8051

Thư mục [exercice](exercice/) gồm đề bài, [lời giải PDF](exercice/8051_LaTeX/Bai_giai_8051_LaTeX.pdf), mã LaTeX và [mã nguồn C51](exercice/8051_LaTeX/Ma_nguon_C51/).

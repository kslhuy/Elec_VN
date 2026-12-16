# LV10 Rev A • Nguồn áp thấp 3 mV đến 10 V

**Mở [dự án KiCad 10](01_KiCad/LV10.kicad_pro) hoặc [hướng dẫn 7 trang](02_Ho_so/LV10_HuongDan.pdf) trước.** Giữ nguyên các tệp dự án cạnh nhau. Dùng thư viện footprint và 3D chuẩn của KiCad 10. Bản này được tạo với 10.0.9.

![Bo LV10 dựng từ PCB KiCad](07_3D/LV10_3D.png)

## Phạm vi

Bản thiết kế để chế thử một kênh AC sin 50 / 400 / 1.000 Hz hoặc DC hai cực tính. Mức AC mặc định tính theo RMS. Đầu ra **không cách ly** với GND của Nucleo. Cần nguồn analog đối xứng ổn áp ±16 V và NUCLEO-F401RE riêng. Chưa có mẫu vật lý hoặc dữ liệu hiệu chuẩn. Không nối nguồn ngoài vào J3, không dùng cho điện lưới hay tầng 300 V.

“Không cần dòng cao” chưa cho biết trở kháng thiết bị đích. Tạm tính với tải từ 1 MΩ và tổng điện dung đến 1 nF. Sai số ±0,1% là mục tiêu khảo sát sau hiệu chỉnh. Xác nhận lại mã máy, thang đo, điều kiện tải và cách nối đất trước khi đặt linh kiện.

## Tìm tệp

| Thư mục | Nội dung chính |
|---|---|
| 01_KiCad | Sơ đồ có thể sửa, PCB đã đi dây, thư viện ký hiệu riêng, cấu hình dự án. |
| 02_Ho_so | Hướng dẫn, sơ đồ A2, bản lắp phóng to và 1:1, 4 lớp đồng, mặt trên SVG và bảng chân. |
| 03_Mo_phong | Netlist .cir cho bốn thang, mô phỏng quá độ, hai script Python, bảng kết quả và độ nhạy. |
| 04_Firmware | Nguồn C, tệp nạp, console PowerShell, kiểm thử trên máy tính và tạo hệ số hiệu chỉnh. |
| 05_Kiem_tra | Báo cáo KiCad, kiểm tra tệp, netlist XML, dữ liệu firmware và biểu mẫu đo. |
| 06_San_xuat_thu | BOM, tọa độ 41 linh kiện SMD, Gerber và tệp khoan chung có phân loại mạ. |
| 07_3D | STEP lắp ráp và hai ảnh do KiCad dựng. |

## Vật tư ngoài PCB

Chuẩn bị 1 NUCLEO-F401RE MB1136 có ST-LINK, cáp USB dữ liệu, bó cáp ngắn đầu cái 2×6 tới các chân Arduino đúng thứ tự J1, 1 jumper 2,54 mm cho J4, 4 chân đỡ M3 cách điện, nguồn bàn ±16 V giới hạn dòng và máy đo đủ nhạy tại 3 mV ở cả ba tần số. Không đồng nhất J1 trong BOM với bo Nucleo ngoài. Chọn tụ và điện trở theo kích thước, dung sai, vật liệu và định mức trong BOM. Các mã thụ động cụ thể cần đối chiếu lại với nhà cung cấp.

## Tái kiểm tra tại thư mục LV10_RevA

Các lệnh này tạo kết quả thử cục bộ. Đóng dự án trước khi chạy lệnh kiểm tra. Dùng PowerShell và GCC cho máy tính, cùng Arm GNU để biên dịch cho vi điều khiển.

```powershell
$cli = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
& $cli sch erc 01_KiCad/LV10.kicad_sch --exit-code-violations -o ERC_new.rpt
& $cli pcb drc 01_KiCad/LV10.kicad_pcb --refill-zones --schematic-parity --exit-code-violations -o DRC_new.rpt
& .\04_Firmware\build.ps1
gcc -std=c11 -Wall -Wextra -Werror -O2 04_Firmware/test_host.c -lm -o test_host.exe
.\test_host.exe | Set-Content -Encoding ascii 05_Kiem_tra/Wave.csv
python 03_Mo_phong/run.py
python 03_Mo_phong/spread.py
```

Kiểm tra mã thoát sau từng lệnh. run.py dùng Wave.csv. Nếu sửa linh kiện hoặc thay hệ số, phải rà lại các giá trị mô hình và dữ liệu đầu vào. Firmware chờ xung HSE ngoài 8 MHz. Quy trình nạp và lệnh cổng COM ở trang 4 của hướng dẫn. Console gửi lệnh trên máy thật khi được người vận hành mở và chọn đúng cổng. Không có tác vụ nạp tự động.

## Trước khi phát hành

- [ ] Xác nhận loại tải, RMS, sai số, dòng tối đa và kết nối đất của thiết bị đích. Chốt tiêu chí tần số, THD và độ trôi.
- [ ] Đối chiếu thiết kế với linh kiện thực và nhà sản xuất. Kiểm tra pin 1, polarity, góc quay, lỗ khoan và lớp đồng trên hệ thống CAM.
- [ ] Thử nguồn và điểm đo với J4 để hở. Rà trạng thái mất một rail, hở dây và lỗi bộ điều khiển. Bản A không giám sát nguồn độc lập, không có bảo vệ hoàn chỉnh trước điện áp ngược hay ngắn mạch kéo dài.
- [ ] Kiểm tra tại 10 mV, 100 mV, 1 V ở cả hai thang kề nhau. Kiểm tra sai số, nhiệt, chuyển thang, méo và tự ngắt trên phần cứng. Ghi lại cả điểm không đạt.
- [ ] Sao chép Calibration_blank.csv, đo 20 điểm ban đầu rồi chạy `python 04_Firmware/fit_calibration.py du_lieu.csv SO_MAY`. Duyệt thủ công, lưu bản gốc và kiểm chứng hệ số mới. Dùng số đo mới trong Bench_270.csv. Giới hạn sai số còn phụ thuộc độ không đảm bảo của phương tiện đo.

Báo cáo KiCad và mô phỏng chỉ đánh giá thiết kế số. Hồ sơ kiểm tra ở 05_Kiem_tra ghi riêng phần chưa đo. Chưa có xác nhận để sản xuất hàng loạt.

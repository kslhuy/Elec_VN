# Kiểm tra thiết kế và lắp thử LV10 S3

**Rev 2.0 • mẫu đầu tiên.** Các kiểm tra dưới đây chạy trên tệp thiết kế, mô hình số và firmware. Chưa có kiểm tra DFM theo quy trình của xưởng, kết quả đo trên bo, thử nhiệt, EMC hoặc chứng nhận độ chính xác.

## Chọn đúng bộ tệp

- **Bo trần dùng chung** gồm [9 Gerber và 2 Excellon](06_San_xuat/LV10_S3_Gerber_Drill.zip). FR-4, bốn lớp, 140 × 90 mm, dày danh nghĩa 1,6 mm. Chọn thứ tự F.Cu → In1.Cu GND → In2.Cu GND → B.Cu. Thống nhất khoảng cách lớp, độ dày đồng thành phẩm, phủ bề mặt và khả năng gia công với xưởng trước khi đặt mẫu.
- **Chọn một bộ lắp** theo bảng. Mỗi ZIP lắp gồm BOM có cả linh kiện xuyên lỗ, CPL chỉ SMD mặt trên, stencil F.Paste và biên bo để căn. Xem [bản đồ lắp hai trang](02_Ho_so/Lap-bo.pdf). J2 để trống cho cả hai cấu hình có PS1.
- [Bảng tổng hợp mua](06_San_xuat/BOM.csv) bao gồm vỏ, phụ kiện và dụng cụ. [CPL toàn bo](06_San_xuat/LV10_S3_CPL.csv) chứa 135 vị trí gồm cả J2. Dùng CPL theo cấu hình để đặt lắp. Xác nhận góc xoay và chân 1 trong giao diện của xưởng. Các tệp CPL giữ gốc tọa độ KiCad ở góc trên trái, X dương sang phải và Y âm đi xuống, đơn vị mm.

| Cấu hình | Gửi kèm bo trần khi đặt lắp | SMD / THT | Cửa stencil |
|---|---|---|---|
| Cơ bản | [Assembly_Core.zip](06_San_xuat/Assembly_Core.zip) · [BOM](06_San_xuat/BOM_Core.csv) · [CPL](06_San_xuat/CPL_SMD_Core.csv) | 103 / 19 | 277 |
| Thêm MON DC | [Assembly_With_MON.zip](06_San_xuat/Assembly_With_MON.zip) · [BOM](06_San_xuat/BOM_With_MON.csv) · [CPL](06_San_xuat/CPL_SMD_With_MON.csv) | 115 / 19 | 315 |

Chốt mã đặt hàng cụ thể cho từng dòng với xưởng. Nhiều điện trở, tụ, giắc và chi tiết cơ khí trong BOM được mô tả theo thông số. Xác nhận công suất, sai số, hệ số nhiệt, kiểu chân, kích thước, lỗ và khoảng trống luồn dây. [Gợi ý tra hàng](Mua-linh-kien.md).

## Kiểm tra lớp đồng và kỹ thuật hàn

![PCB mặt trên](07_3D/LV10_S3_3D_Top.png)

| Hạng mục | Thiết kế và giới hạn cần xác nhận |
|---|---|
| Đi dây | 792 đoạn trên hai lớp ngoài, hai mặt phẳng GND liên tục ở lớp trong. Lớp F.Cu có vùng tản nhiệt tại U7. Đường nhỏ nhất 0,20 mm. Khoảng cách mặc định giữa mạng 0,20 mm, ngưỡng thấp nhất trong thiết lập bo 0,18 mm. Khoảng cách đồng tới mép đặt 0,40 mm |
| Dòng nguồn | Đường +5V rộng 0,65 mm. Đường ±16V5 rộng 0,40 mm. +3V3 chủ yếu 0,40 mm, có đoạn thu còn 0,20 mm quanh U9. Đo sụt áp khi TFT sáng và chuyển relay. Kiểm tra nhiệt U7, PS1, ổn áp và R29/R31 trong vỏ |
| Đường số và analog | R35–R38 nối tiếp 33 Ω. Hai đường SPI của DAC đi trên mặt trên qua R35/R36. DAC_A, DAC_B, V_FILT, V_DRV, AIN0 và AIN1 đều ở mặt trên, không qua via. Kiểm tra nhiễu VREF_2V5, xung DAC và OUT_HI bằng đầu đo thực. [Chiều dài từng mạng](05_Kiem_tra/nets_pcb.csv) · [Khoảng cách tâm pad](05_Kiem_tra/distances.csv) |
| Khoan | 136 via xuyên 0,65/0,30 mm, 229 lỗ mạ tính cả chân linh kiện và lỗ tản nhiệt. 4 lỗ bắt vít Ø3,2 mm không mạ. Xác nhận dung sai lỗ thành phẩm và vành khuyên. [Bản đồ PTH](06_San_xuat/Gerber/LV10_S3-PTH-drl_map.pdf) · [NPTH](06_San_xuat/Gerber/LV10_S3-NPTH-drl_map.pdf) |
| U6 | Pad GND số 41 có 12 lỗ tản nhiệt Ø0,20 mm, mặt dưới phủ mask. 9 cửa kem hàn né lỗ theo dữ liệu danh nghĩa. Hỏi xưởng về quy trình lấp hoặc che lỗ, hút thiếc, độ dày stencil, hàn lò và cách kiểm tra pad bụng. Anten nhô qua mép trái. Giữ dây, kim loại và vít ngoài vùng anten |
| MON DC | U9 là ADS1115IDGSR VSSOP-10 DGS bước 0,50 mm, pad 0,30 × 1,50 mm. Đối chiếu land pattern, lớp mask, chiều chân 1 và stencil trước hàn. Nhóm này có thể bỏ cả cụm |
| Cơ khí | Xem [kết quả 325 cặp kiểm tra](07_3D/Case/Fit.txt). Không có phần giao khối trên 0,001 mm³ trong các cặp đã thử. Một số khối là bao kích thước. Dung sai, đường luồn dây, ren, trình tự lắp và kích thước từng lô cần thử trực tiếp. Có [STEP](07_3D/Case/LV10_S3_Case.step) để nhập vào SolidCraft. Chưa thử nhập trực tiếp trong ứng dụng |

Trong [trình xem 3D](07_3D/PCB-3D.html), thử đường từ R36.2 đến U2.5 bằng DAC_MOSI, sau đó DAC_A, V_FILT, V_DRV và OUT_HI. Mỗi điện trở, IC, tiếp điểm chia tín hiệu thành các mạng riêng. Chiều dài tính trên đường tâm, chưa cộng thân via. Vùng đổ đồng xem theo lớp. Có thể xem [mô hình GLB có đồng](07_3D/LV10_S3.glb) hoặc [STEP cơ khí bo](07_3D/LV10_S3.step).

## Kết quả có thể kiểm lại

| Phép kiểm tra | Kết quả |
|---|---|
| [ERC](05_Kiem_tra/ERC.rpt) · [DRC và đối chiếu nguyên lý](05_Kiem_tra/DRC.rpt) | KiCad 10.0.9, 0 lỗi hoặc cảnh báo, 0 chân chưa nối, 0 sai khác sơ đồ và PCB, không tắt mục kiểm tra |
| [Đối chiếu KiCad](05_Kiem_tra/KiCad_CAM.txt) | 388 chân logic, 409 pad kể cả lỗ cơ khí và pad lặp. Khớp 135 vị trí CPL. So hai lần xuất lớp và khoan |
| [Đọc lại Gerber ZIP](05_Kiem_tra/ZIP_CAM.txt) | 95 mạng kể cả 21 NC, không phát hiện hở, chập hoặc đảo đồng vô chủ sau khi trừ lỗ và nối bốn lớp qua vành mạ. Khoảng hở nhỏ nhất giữa các vùng đồng rời khoảng 0,20 mm, mép bo 0,50 mm. Trình đọc lưu ý lệnh G90 của KiCad. Vị trí và kích thước khoan đều khớp tới 1 µm trên tệp, không biểu thị dung sai xưởng |
| [Kiểm tra stencil](05_Kiem_tra/Assembly.txt) · [GPIO](05_Kiem_tra/Pinout.txt) | Đối chiếu tọa độ và hình cửa kem hàn với dữ liệu toàn bo, 20 GPIO cùng 35 chân giắc và điểm đo |
| [Bản dựng](05_Kiem_tra/firmware/Build.txt) · [Phân vùng](05_Kiem_tra/firmware/Memory.txt) · [DDS](05_Kiem_tra/firmware/host_core.txt) · [Điều khiển](05_Kiem_tra/firmware/host_main.txt) | Đã biên dịch cho S3 và kiểm tra mã trên máy tính, quét 1.991 tần số tại 3 mức. Chưa xác nhận thời gian thực trên bo |
| [Mô phỏng](Analog.md) | 71.676 tổ hợp tần số, mức và tải. Sai lệch tại 3 mV nhạy với lệch 0. Mục tiêu ±0,5% cần xác nhận sau hiệu chỉnh |

Các bản đồng dựng lại từ ZIP nhìn từ trên xuống gồm [mặt trên](05_Kiem_tra/ZIP_gtl.svg), [GND lớp 2](05_Kiem_tra/ZIP_g1.svg), [GND lớp 3](05_Kiem_tra/ZIP_g2.svg) và [mặt dưới](05_Kiem_tra/ZIP_gbl.svg). Đường cong được xấp xỉ để tính hình học.

## Chạy thử từng khối

1. Ngắt nguồn. Kiểm tra chập, chiều diode và tụ phân cực, chân 1 U6, PS1, U9, relay và khoảng cách tab kim loại U4/U5. Không ghép chung hai tab vào tản nhiệt dẫn điện. Đặt SAFE, để J6 hở, J7 không tải.
2. Cấp J1 bằng nguồn DC ổn áp 5,2 V có giới hạn dòng, theo dõi dòng khởi động, điện áp và nhiệt. Kiểm tra PS1, 3V3, 3V3A, hai nhánh dự kiến ±16,47 V rồi TP2 2,500 V so với TP1. PS1 là nguồn ±24 V chưa ổn áp. Kiểm tra cả lúc tải nhẹ. Nếu không đạt, dừng trước khi gắn tải và tìm nguyên nhân.
3. [Nạp firmware](Firmware.md) qua J3. Xác nhận trạng thái OFF từ khởi động, reset và mất nguồn. Ở mã giữa kiểm tra TP3 khoảng 1,25 V, TP4 gần 0 V. Đảm bảo K3 nhả, GPIO17 cao và TP5 gần 0. Kiểm tra nguồn lên xuống không đưa AIN0/AIN1 ra ngoài giới hạn U9.
4. Dùng tải giả tổng từ 1 MΩ, thử mức nhỏ trước. Kiểm tra ARM, OUTPUT và phản hồi K3, đo TP5 độc lập. GPIO17 chỉ giám sát tiếp điểm phụ. Thử ngắt và chuyển qua 100 mV, 1 V theo cả hai chiều. Quan sát xung khi khởi động, reset, chuyển thang và mất nguồn.
5. Kiểm tra lần lượt DC, sin, tần số, nhiễu, nhiệt, DC dư, độ méo và độ ổn định. Theo dõi nhịp LDAC khi cập nhật TFT/UART. Dùng đồng hồ chuẩn có băng thông phù hợp và quan sát hai đỉnh TP4 khi tăng dần. Không thử ngắn mạch trực tiếp. Điền [phiếu đo](03_Mo_phong/Bench.csv) theo [quy trình](Analog.md). Không suy ra độ chính xác từ số chữ số hiển thị.

## Tài liệu kỹ thuật đã dùng

Đối chiếu [hướng dẫn nguồn và reset S3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html), [bố trí anten](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html), [TLV1117LV](https://www.ti.com/lit/ds/symlink/tlv1117lv.pdf), [Mornsun A0524S-2WR3, trang 1 và 5](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf), [OPA2192](https://www.ti.com/lit/ds/symlink/opa2192.pdf), [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf) và [MCP4922](https://ww1.microchip.com/downloads/en/DeviceDoc/22250A.pdf) theo đúng biến thể linh kiện.

## Tái tạo tệp

Dùng Windows, KiCad 10 có thư viện footprint và 3D, Python 3.11, gerbonara 1.5.0, Shapely 2.2.0, ReportLab, PyMuPDF, pypdf và phông Arial. Chạy từ LV10_S3 với môi trường đã cài các gói. Các lệnh xuất ghi lại hồ sơ. Sau khi sửa hình học phải tạo lại STEP, vỏ và trình xem.

```powershell
python scripts/release.py --fab
python scripts/release.py --graphics
python scripts/host_tests.py
python 03_Mo_phong/check_path.py
python 03_Mo_phong/test_bench.py
```

Sau đó làm theo [hướng dẫn cơ khí](Co-khi.md) và [trình xem](../PCB-3D/README.md). Chạy `python scripts/atlas.py` sau khi cập nhật ảnh vỏ, rồi `python scripts/package.py`. Để tái tạo từ mã sinh thay vì mở trong KiCad, chạy `py -3.11 scripts/build_kicad_project.py` với g++ C++17 và thư viện đi kèm dự án trong một bản sao. Lệnh này ghi đè CAD, gồm cả chỉnh sửa thủ công. Kiểm tra lại số trang và vùng cắt PDF nếu thay đổi bố cục nguyên lý.

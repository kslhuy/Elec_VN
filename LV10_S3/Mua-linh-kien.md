# LV10 S3 • Mua linh kiện và đặt lắp mẫu

[Tra giá và nơi bán](08_Mua_hang/LV10-S3-Mua-hang.html) · [Sửa dự toán trong Excel](08_Mua_hang/LV10-S3-Du-toan-MON.xlsx) · [Tải ba tệp STL](08_Mua_hang/LV10-S3-Vo-in-3D.zip)

Dự toán ngày 23/12/2026 tính một máy có MON DC và cả lô 5 PCB. Kiểm tra lại các dòng **Hỏi trước**, số lượng tối thiểu và cước theo địa chỉ trước khi đặt. Trang tra cứu có bảng 21 đoạn dây và liên kết tới từng chân trên mô hình 3D.

**Chọn một cấu hình cho mỗi máy.** [Bảng mua tổng hợp](06_San_xuat/BOM.csv) đã gồm bo trần, linh kiện trên bo, mặt máy, vỏ và dụng cụ. Nhóm CORE và PANEL dùng cho cả hai bản. Nếu đã có dụng cụ TOOLS thì bỏ khỏi đơn. Nhóm MON thêm chức năng giám sát DC. J2 luôn để trống khi gắn PS1.

| Phương án | Linh kiện trên PCB | Dùng khi |
|---|---:|---|
| [Cơ bản](06_San_xuat/BOM_Core.csv) | 103 SMD + 19 xuyên lỗ | Cần kiểm tra phần phát trước, chưa mua được IC đo hoặc muốn giảm chi phí |
| [Có MON DC](06_San_xuat/BOM_With_MON.csv) | 115 SMD + 19 xuyên lỗ | Muốn đọc lại điện áp DC tại J7. Cần hiệu chỉnh MON riêng |

Hai bảng lắp chỉ chứa linh kiện trên PCB. Không cộng hai bảng với nhau. Bản cơ bản bỏ cả U8, U9, R42–R47 và C38–C41. Bảng tổng hợp có 75 nhóm, cột Qty ghi số vị trí hoặc số lượng vật tư và FitQty ghi số lắp khi chọn đủ MON. Dòng DNP có FitQty bằng 0. Đầu nối J2 có trên PCB và [CPL](06_San_xuat/LV10_S3_CPL.csv) để dự phòng. Chỉ dùng phương án nguồn đối xứng ngoài ở J2 khi **tháo PS1** và kiểm tra lại phương án cấp nguồn. Không cắm cả hai.

## Nên hỏi hàng trước khi đặt PCB

| Mã | Gợi ý tra cứu | Điểm cần đối chiếu |
|---|---|---|
| U6 | [Espressif ESP32-S3-WROOM-1-N8](https://www.digikey.vn/en/products/detail/espressif-systems/ESP32-S3-WROOM-1-N8/15200089) | Module hàn trực tiếp, anten PCB, flash 8 MB. Không đặt DevKit hay bản 1U có đầu nối anten ngoài |
| U7 | [TLV1117LV33DCYR](https://www.digikey.vn/en/products/detail/texas-instruments/TLV1117LV33DCYR/2666520) | Chọn đúng hậu tố LV, vỏ DCY SOT-223. [TI](https://www.ti.com/product/TLV1117LV/part-details/TLV1117LV33DCYR) công bố điện áp và dòng danh định. Cần đo nhiệt với TFT sáng và tải thực |
| PS1 | [Mornsun A0524S-2WR3](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf) | Khối khó thay thế. Hỏi nhà phân phối trước, kiểm nhãn Mornsun, đầu vào 5 V và **hai** đầu ra ±24 V, công suất 2 W, chân 1, 2, 4, 5, 6 |
| K1–K3 | [G5V-2 DC5](https://www.digikey.vn/en/products/detail/aratas-formerly-omron-components/G5V-2-DC5/87819) | Ba relay DPDT cuộn 5 V loại tiêu chuẩn. Đối chiếu chân và chiều với footprint |
| U1, U2, U3 | LM4040BIM3-2.5/NOPB, [MCP4922-E/SL](https://linhkienchatluong.vn/adc---dac/mcp4922-esl-sop-14-ic-dac-12-bit-chinh-hang-microchip_sp555_ct15276.aspx), [OPA2192ID](https://www.digikey.vn/en/products/detail/texas-instruments/OPA2192ID/5405192) | U1 SOT-23 chuẩn 2,500 V, U2 SOIC-14, U3 SOIC-8. Bản MON mua thêm một OPA2192ID cho U8 |
| U9 | [ADS1115IDGSR](https://www.mouser.vn/vi/ProductDetail/Texas-Instruments/ADS1115IDGSR?qs=IK5e5L0zOXjKCJoVMhYO%2FQ%3D%3D) | IC VSSOP-10 DGS bước 0,5 mm cho MON. Không mua module breakout để hàn vào footprint này |
| F1 | [Littelfuse 1206L150/12SLYR](https://www.digikey.vn/en/products/detail/littelfuse-inc/1206L150-12SLYR/3593826) | PPTC 1206, dòng giữ danh định 1,5 A, 12 V. Dòng giữ phụ thuộc nhiệt độ. Kiểm tra sụt áp sau D4/F1 và dòng khởi động |

Các liên kết để đối chiếu mã hoặc hỏi hàng tại Việt Nam. Chưa xác nhận tồn kho, giá, số lượng tối thiểu hay thời gian giao. Với mã khó mua, yêu cầu xưởng báo đúng mã, xác nhận ảnh nhãn túi và đối chiếu sơ đồ chân trước khi chấp nhận thay thế.

## Linh kiện quyết định chất lượng

- **C19 3,3 nF và C20 1,5 nF** chọn C0G 0805 ±1%. Nếu chỉ tìm được ±5%, đo chọn bằng LCR đủ chính xác ở đúng hai trị số và kiểm tra lại đến 2 kHz. C21 dùng C0G 10 pF.
- **R18, R19, R20** tương ứng 20 kΩ, 24 kΩ và 120 kΩ, loại màng mỏng ±0,05%, hệ số nhiệt không quá 25 ppm/K. Không gộp R18 với R42/R43 dù cùng 20 kΩ. Đọc [kết quả mô phỏng và quy trình hiệu chỉnh](Analog.md) trước khi chọn linh kiện rẻ hơn.
- **R24, R29 và R31** dùng đúng công suất 0,5 W trong vỏ 1206. C1…C4 kiểm đường kính, bước chân và cực tính. U4 và U5 khác chân và điện thế tab. Không để hai tab tiếp xúc dẫn điện.
- **R42–R47** đo chọn các cặp 20 kΩ, 2 kΩ có tỷ lệ khớp nhau. MON chỉ dùng giám sát DC. Để đối chiếu AC cần máy đo true RMS có thông số đến 2 kHz và đúng dải mV.

## Mặt máy và lắp thử

Tìm [TFT 2,8 inch SPI ILI9341](https://hshop.vn/man-hinh-cam-ung-dien-tro-lcd-tft-2-8-inch-ili9341-spi-interface), [encoder EC11 có nhấn](https://robocon.vn/detail/bt71-cong-tac-encoder-vo-cap-ec11.html) và [cọc banana cách điện](https://caka.vn/jack-bap-chuoi-4mm-cai). Kiểm tra TFT hoạt động với VCC và tín hiệu 3,3 V, đèn nền có hạn dòng trên module và chân nối theo tên. Đo lỗ, chiều cao, cáp và đường kính ren theo [dưỡng mặt máy](Co-khi.md). Dây HI và LO đi riêng, xoắn đôi. Dùng nguồn bàn 5,2 V có giới hạn dòng khi thử mẫu. Đầu USB–UART chỉ nối GND và hai dây tín hiệu 3,3 V.

Bảng [CPL](06_San_xuat/LV10_S3_CPL.csv) có 135 vị trí, bao gồm linh kiện tùy chọn và xuyên lỗ. Gửi kèm bảng lắp đã chọn, yêu cầu loại J2 và các mã không lắp khỏi chương trình gắp. Kiểm tra chiều chân 1, cực tính, tâm gắp và vùng anten. Nhờ xưởng xem lại stencil và mối hàn pad mass đáy U6. Chốt bo 4 lớp, dày 1,6 mm với xưởng sau khi kiểm tra cấu trúc lớp và dữ liệu CAM. Nên lắp một mẫu trước khi đặt nhiều.

Tạo lại các bảng bằng `py -3.11 scripts/parts.py` từ thư mục LV10_S3 sau khi xuất lại nets.xml và CPL. Script kiểm tra tên, trị số, footprint và số lượng từng vị trí. Giá và tồn kho cần hỏi lại theo thời điểm đặt.

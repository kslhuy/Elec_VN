# LV10 ESP32 Proto v1.0 • Đánh giá trước khi đặt bo

**Không dùng ZIP hiện tại để đặt bo.** Bản bàn giao thiếu vùng đồng GND trên B.Cu. Ngay cả sau khi đổ đồng lại, nguồn nuôi U3, bố trí tụ, đường hồi tiếp và điều khiển rơ-le đều cần sửa trước khi thử với thiết bị đo.

Ngày 16/12/2026 · KiCad 10.0.9 · Bo 140 × 90 mm, 2 lớp · 98 footprint, 70 net có tên, 1.000 đoạn mạch, 160 via. Phạm vi là nguồn tín hiệu thấp áp 3 mV đến 10 V DC hoặc RMS, tải trở kháng cao. Chưa thử phần cứng, chưa biên dịch hay nạp bản chạy trên ESP32. Các phép thử dùng bản sao và mã kiểm thử riêng. File gốc được giữ nguyên.

## 1. Vì sao DRC báo 0 nhưng bo sẽ hở mass?

| Trạng thái kiểm tra | Kết quả trên máy |
|---|---|
| [Schematic ERC](ERC.rpt) | 0 lỗi, 0 cảnh báo theo cấu hình dự án |
| [PCB đúng trạng thái đã lưu](DRC_as_saved.rpt) | **37 via treo, 47 kết nối hở**, tất cả đều thuộc GND. Parity bằng 0 |
| [PCB sau khi đổ lại zone trong DRC](DRC.rpt) | 0 lỗi, 0 hở, 0 sai khác với sơ đồ |
| [Bản sao đã đổ đồng, lưu và mở lại](DRC_reopened.rpt) | 0 lỗi, 0 hở khi chạy lại không đổ đồng |
| [Bật lại các quy tắc PCB đang đặt ignore trong dự án](DRC_extended.rpt) | Sau đổ đồng có 35 cảnh báo khoảng cách hoặc chồng in lụa và 24 cảnh báo in lụa cắt vào cửa sổ mask |

![So sánh lớp đồng dưới lấy từ hai Gerber](GND.png)

Trong `01_KiCad/LV10_ESP32_Proto.kicad_pcb` dòng 23409–23420 có đường bao GND nhưng không có `filled_polygon`. Script `scripts/build_kicad_project.py` dòng 2256–2268 tạo đường bao này. Lệnh DRC ghi trong `05_Kiem_tra/Verification_Summary.txt` dùng `--refill-zones` mà thiếu `--save-board`. Kiểm tra đó chỉ có hiệu lực với vùng đồng vừa tính trong bộ nhớ.

**Đã kiểm trực tiếp ZIP.** B.Cu trong ZIP có 26.285 byte và 0 vùng G36. Toàn bộ Gerber và file khoan khớp bản xuất từ PCB chưa đổ đồng sau khi bỏ qua thời điểm xuất. Bản sao đổ đồng và lưu cho B.Cu 261.607 byte, 3 vùng G36. Đây là lỗi thực trong dữ liệu chế tạo. Ví dụ, mạng mass ở PS1.2, PS1.5, U4.2, U5.1, R23.1 và J7.2 xuất hiện trong báo cáo hở. Xem [so sánh ZIP và mã SHA-256](comparison.txt).

**Cách ngăn lỗi lặp lại.** Sau mỗi lần sinh hoặc sửa PCB, đổ lại zone và lưu. Kiểm tra lại chính file đã lưu bằng một tiến trình mới. Chỉ xuất khi đã xử lý lỗi và xem xét cảnh báo. Các lệnh dưới đây dùng cho bản làm việc sau sửa, trong thư mục `01_KiCad`, với KiCad CLI trong PATH.

```powershell
kicad-cli pcb drc LV10_ESP32_Proto.kicad_pcb --schematic-parity --refill-zones --save-board -o after_fill.rpt
kicad-cli pcb drc LV10_ESP32_Proto.kicad_pcb --schematic-parity --all-track-errors --exit-code-violations -o reopen.rpt
```

Khi xuất Gerber, bật `--check-zones`, tạo lại cả file khoan, rồi mở **đúng ZIP cuối cùng** trong Gerber Viewer để kiểm lớp đồng, mask, biên dạng và lỗ. Sửa quy trình sinh file trước khi tái tạo dự án để tránh mất phần đổ đồng và các chỉnh sửa bằng tay.

## 2. Schematic và lựa chọn linh kiện

**Các phần hợp lý.** [Netlist xuất độc lập](nets.xml) cho thấy pin U2 phù hợp [MCP4922 SOIC-14](https://ww1.microchip.com/downloads/en/DeviceDoc/22250A.pdf), U1 phù hợp [LM4040-N SOT-23](https://www.ti.com/lit/ds/symlink/lm4040-n.pdf). Các GPIO đang dùng trên J3/J4 khớp `Pinout.csv` và `config.h`. GPIO34 nhận phản hồi với R26 kéo lên. U3A mắc follower, U3B có hệ số lý tưởng `V_DRV = 12 × V_FILT − 6 × V_REF`. R21–R23 cho đúng 1/10, 1/100 khi không tải. Theo netlist, khi ba cuộn nhả, K1/K2 chọn /100 và K3 nối HI về mass qua R27. Các tụ phân cực C1–C4, chiều diode chống xung cuộn và chân nguồn U3 hợp lý.

### Các điểm cần sửa trước khi đặt bo

1. **Nguồn U3 chạm giới hạn tối đa tuyệt đối.** [TI NE5532, Rev. K, mục 5.1 và 5.3](https://www.ti.com/lit/ds/symlink/ne5532.pdf) cho dải khuyến nghị ±5 đến ±15 V, tối đa tuyệt đối ±18 V. Thiết kế cấp đúng ±18 V và hướng dẫn còn chấp nhận độ lớn 18,5 V. Bỏ tiêu chí này. Với 10 V RMS cần 14,142 V đỉnh trước khi cộng sụt áp, bù lọc và hiệu chỉnh. Nếu hạ thẳng về ±15 V thì chưa có cơ sở đảm bảo đủ biên độ. Một phương án để đánh giá là [OPA2192ID SOIC-8](https://www.ti.com/lit/ds/symlink/opa2192.pdf) với nguồn ổn áp khoảng ±16 đến ±17 V, kiểm tra điện áp xấu nhất, ổn định với tải điện dung, nhiệt và giá trước khi chọn. Đây là gợi ý thiết kế, chưa thử thay IC trên bo.
2. **U4/U5 chưa có cặp mã đặt hàng được xác minh.** BOM ghi `L78L18ACZ` và `L79L18ACZ` dạng TO-92. Danh sách [ST L78L](https://www.st.com/resource/en/datasheet/l78l.pdf) liệt kê bản 18 V dạng SOT-89 và SO-8. [ST L79L](https://www.st.com/resource/en/datasheet/l79l.pdf) liệt kê mức âm đến −15 V. Chốt hãng, mã thực, sơ đồ chân đúng góc nhìn, tụ và điện áp đầu vào cho cả hai nhánh sau khi chốt U3. Chưa thể duyệt footprint TO-92 hiện tại theo hai tài liệu này.
3. **Nguồn 5 V và cách ly.** J1 qua D4 và F1, còn VIN của DevKit nối sau F1. Cấp qua USB đi vòng qua D4/F1 của bo. PS1.2 và PS1.5 nối chung GND với J7.LO và mass USB nên đầu ra không nổi. J2 nối trực tiếp hai đầu ra thô PS1. Ghi rõ chọn một nguồn 5 V và chỉ dùng J2 làm đầu vào khi không lắp PS1, hoặc thiết kế mạch chọn nguồn. Không giả định mọi DevKit đều chống cấp ngược.
4. **Dòng và khởi động.** [Mornsun A0524S-2WR3](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf) cần 4,5–5,5 V tại module, cho ±24 V danh định, ±4 đến ±42 mA mỗi nhánh. Ở đủ tải, đầu vào điển hình 466 mA. Hai cuộn [Omron G5V-2 DC5 bản thường](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf) thêm khoảng 200 mA. Kịch bản đó vượt dòng giữ 500 mA của F1 ngay trước khi tính ESP32/OLED. Đây là ví dụ ở đủ tải module, chưa kết luận bo luôn tiêu thụ từng ấy. Tính lại theo tải thật, sụt áp dây/D4/F1, dòng nạp tụ và nhiệt. Kiểm tra cả khởi động, tải nhẹ và mất một nhánh của bộ nguồn không ổn áp. C1/C2 47 µF sau LC khác xa mạch ví dụ 0,47 µF cho ±24 V, dù dưới mức tải điện dung 100 µF mỗi nhánh công bố. Đo quá áp và dao động LC.
5. **Linh kiện thay thế trong BOM.** PS1 có chân 1/2/4/5/6 đúng thứ tự của dòng A, nhưng footprint và model mang tên TRACO. Kiểm kích thước trên mẫu Mornsun. Dòng [B0524S đầu ra đơn](https://www.mornsun-power.com/public/uploads/pdf/A_S-2WR3.pdf) không cấp được ±24 V như dòng A. [TL431 DBZ](https://www.ti.com/lit/ds/symlink/tl431.pdf) có chân 2 REF, 3 anode trong khi U1 đang nối 2 GND, 3 hở. Loại cả hai gợi ý thay trực tiếp. Không coi HK19F hoặc 2N7002 là tương đương nếu chưa chốt biến thể và thông số.

## 3. Placement, routing và khả năng lắp

Có thể giữ cách phân khối ESP32 bên trái, nguồn phía trên, DAC và op-amp phía dưới, đầu ra bên phải. DAC_A và DAC_B chạy hoàn toàn ở F.Cu, dài 8,39 và 7,86 mm, không qua via. Nên đặt lại cụm nguồn và hồi tiếp trước khi đi dây lần nữa.

| Cặp chân | Khoảng cách tâm pad | Việc nên làm |
|---|---:|---|
| PS1.1 → C9.1 / C10.1 | 49,68 / 49,26 mm | Bổ sung tụ cục bộ sát chân 1–2 PS1. Mornsun gợi ý 10 µF ở đầu vào 5 V. Giữ tụ riêng tại điểm cấp nếu cần |
| U4.3 → C7.1 và U4.1 → C5.1 | 9,60 / 16,03 mm | Xếp theo dòng điện từ lọc đầu vào qua ổn áp đến tụ ra. Rút ngắn cả nhánh GND |
| U5.2 → C8.2 và U5.3 → C6.2 | 22,50 / 17,62 mm | Chuyển U5 về cụm nguồn âm cạnh C2 và C4. Đặt tụ theo datasheet của IC được chọn |
| U2.1 → C16.1 / C15.1 | 5,67 / 6,40 mm | Đưa 100 nF sát VDD, kế đó tụ dung lượng lớn. [Microchip mục 6.2](https://ww1.microchip.com/downloads/en/DeviceDoc/22250A.pdf) khuyến nghị trong 4 mm |
| U2.11 / U2.13 → C18.1 | 9,32 / 6,90 mm | Rút ngắn đường VREF và đường về GND yên tĩnh. Chừa vị trí tụ lọc tham chiếu gần U2 |
| U3.8 → C23.1 và U3.4 → C25.2 | 4,62 / 9,25 mm | Đặt 100 nF bên từng chân nguồn và via GND ngay bên cạnh pad, đặc biệt chân 4. Xem [TI mục 7.2 và 7.3](https://www.ti.com/lit/ds/symlink/ne5532.pdf) |
| U3.6 → R20.1 / C21.1 | 9,72 / 13,12 mm | Đưa cặp 120 kΩ và 10 pF sát chân 6–7. Gom R18–R20 và đi vòng hồi tiếp ngắn ở mặt trên |
| R23.1 → J7.2 | 36,52 mm | Đưa chân dưới bộ chia và điểm hồi LO gần nhau, tránh đường dòng cuộn hút và DC/DC chung trở kháng với điện áp mV |

Các số trên là khoảng cách thẳng, không phải chiều dài đường mạch. Xem [bảng khoảng cách](distances.csv) và [thống kê từng net](nets_pcb.csv). Chiều dài dưới đây cộng các đoạn trên cả hai lớp, có tính các nhánh, chưa tính chiều sâu via. Bốn đoạn trùng hoàn toàn đã được đánh dấu trong [kết quả đối chiếu](comparison.txt).

- **Mặt dưới.** Có khoảng 950 mm đường mạch trên B.Cu, gồm cả các đoạn GND. SCK 41,83 mm/5 via, MOSI 59,34 mm/5 via, LDAC 50,34 mm/5 via. Ưu tiên đặt U2 gần J4, đi SPI ở mặt trên với nền GND liên tục, hạn chế đổi lớp và thêm via hồi GND cạnh chỗ buộc phải đổi lớp. Kiểm tra dạng xung tại U2 ở 20 MHz. Chiều dài tự nó chưa chứng minh sai tín hiệu.
- **Analog.** VREF dài tổng 58,56 mm/4 via, nút đảo U3B dài 17,34 mm/2 via. TAP_DIV100 dài 64,11 mm, trong đó 49,06 mm ở B.Cu. K3_COIL_N có 8 via, OUT_FB_N có 11 via. Tách đường kích và LED D13 khỏi cụm R21–R23. Đặt K2 cạnh chân chia nhỏ, K1 tiếp theo, R24 và K3 sát J7. Hướng các chân tiếp điểm về vùng analog, cuộn và diode dập xung về phía nguồn. Kiểm tra trở kháng chung giữa R23 và LO ngay cả khi DRC sạch.

![Bản đồ các via giao với pad, phóng to U2 và U3](via_map.png)

**Lắp ráp.** Đối chiếu lỗ khoan 0,30 mm với hình đồng pad SMD của KiCad, có 40 tâm nằm trong pad và 8 lỗ cắt mép. Q3.3 có hai lỗ nên tổng là 48 lỗ trên 47 pad. U2 bị ở chân 3/4/5/8/11/12/13 và U3 ở 6/7/8. Có nguy cơ hút thiếc hoặc khó kiểm soát mối hàn. Với mục tiêu bo hai lớp giá thấp, dời via ra khỏi cửa sổ mask, kéo đoạn ngắn ra via. Nếu giữ via trong pad, thống nhất dịch vụ [lấp và mạ phủ via với nhà sản xuất](https://jlcpcb.com/help/article/pcb-via-covering). [Danh sách lỗ và tọa độ](via_pad.csv).

**Cơ khí và nhãn.** J1 và J2 quay cửa dây về phía trong bo, J7 hướng ra ngoài. Nếu đấu dây từ mép, xoay J1/J2 và in rõ cực tính ngay cạnh chân thật. Bổ sung HI/LO, ARM, dấu pin 1, chiều USB, thứ tự OLED và tên TP. J3/J4 cách nhau 25,4 mm, bước 2,54 mm. Ảnh 3D thiếu thân ESP32, OLED, PS1 và encoder. Đo trên đúng module 30 chân, kiểm khoảng cắm cáp USB với SW1, mô-đun OLED với đầu antenna và vít H1, khả năng tháo J6. Với K1–K3, lỗ CAD 0,70 mm trong khi [bản vẽ G5V-2 trang 4](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf) chỉ Ø1 mm. Kiểm lỗ thành phẩm, dung sai chân và vành đồng trước khi sửa footprint. Không thể kết luận vừa cơ khí từ ảnh 3D hiện có.

**Hồ sơ.** Các khối schematic trên trang A1 tách rõ nhưng dây V_DRV chạy qua khung bên phải, tiêu đề bị cắt và nhãn quanh J3/J4 chật. Nên dùng nhãn net cục bộ, ký hiệu op-amp và tiếp điểm có hình chuẩn để dễ soát. CPL khớp bản KiCad xuất lại cho đủ 89 vị trí lắp trên bo. 4 lỗ và 5 test pad không phải linh kiện lắp. Hai dòng 2–3 của BOM có 10 trường thay vì 9 vì dấu phẩy trong tên footprint J1/J2/J7. Đặt trường trong nháy kép. Tổng cộng theo cột tiền cuối là **429.700 đ**, chênh 7.100 đ so với 422.600 đ trong README. Đây là phép cộng từ hồ sơ, chưa lấy báo giá.

## 4. Độ chính xác và giới hạn mô phỏng

Ba bảng CSV do `03_Mo_phong/run_sim.py` sinh lại khớp từng byte với bản bàn giao. Kết quả 105/105 đúng trong phạm vi mô hình. Quét DC dùng điện áp DAC liên tục, quét AC dùng phân tích tín hiệu nhỏ, chỉ 5 ca quá độ dùng mẫu lượng tử. Mô hình tự viết kẹp tại ±16 V, không mô phỏng nguồn DC/DC, phụ thuộc rail thực, dòng bias, sai số linh kiện, nhiễu và tải tiếp điểm đầy đủ. Phép THD chỉ xét hài 2–9 của chu kỳ cuối. Số 61,886 mA ở tải 0,1 Ω đến từ hàm giới hạn mềm, chưa chứng minh chịu được ngắn mạch.

### 3 mV là phép thử quyết định

Mục tiêu 0,5–1% tương ứng **15–30 µV**. Bước kênh B tính theo sơ đồ là `2,5/4096 × 12/11 × 0,01 = 6,66 µV`, khác 7,32 µV trong hướng dẫn. Bước mã chỉ mô tả độ phân giải.

- Tại DC, U3A nhìn thấy `R16 + (R14 song song R15) = 19,09 kΩ` ở đầu vào không đảo. Với 200 nA điển hình ở điều kiện [TI mục 5.5](https://www.ti.com/lit/ds/symlink/ne5532.pdf), độ lệch quy ra cọc /100 xấp xỉ **458 µV**, tương đương khoảng 15,3% của 3 mV trước hiệu chỉnh. R17 bù phía U3B, không bù điện trở nguồn U3A.
- **Thử độ nhạy bằng ngspice.** Giữ mã 2048/2499, tải 1 MΩ, thêm nguồn dòng hút 200 nA bằng nhau tại bốn đầu vào op-amp. Kết quả +3,0008 mV chuyển thành +2,5427 mV. Đây là kịch bản cô lập một nguyên nhân trong mô hình, chưa dự đoán dấu hoặc độ lệch của bo thật. Sai số DC tĩnh có thể hiệu chỉnh một phần. Cần đo độ trôi nhiệt và lặp lại sau đổi thang. [Netlist phép thử](bias_200nA.cir) và [bảng kết quả](bias_sweep.csv).
- 3 mV DC trên 1 MΩ chỉ tạo **3 nA** ở tải. [Omron](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_2.pdf) nêu phép thử độ tin cậy tiếp điểm ở 10 µA và 10 mV DC. Đây là điều kiện tham chiếu. Thử lặp sau nhiều lần đóng nhả, đo sức điện động nhiệt do cuộn nóng, rò D11 và sai khác giữa các thang. Phản hồi K3 đọc cực phụ, không đo được điện áp HI.
- **Chốt tải.** Theo mô hình, 10 V DC ở 1 kΩ chỉ ra 9,547 V, hụt 4,53%. Nên công bố theo tải đo cụ thể. Nếu dùng ≥100 kΩ như hướng dẫn, cần bổ sung ca 100 kΩ, vì 105 ca hiện chỉ dùng 1 MΩ hoặc 10 MΩ. Điện trở nguồn lý tưởng trước tiếp điểm xấp xỉ 47 Ω ở x1, 317 Ω ở /10 và 76,7 Ω ở /100. Ở /10, tải 100 kΩ đã gây sai số khoảng 0,316%.

## 5. Firmware và lỗi chuyển thang đã tái hiện

[Unit test C++17](host_test.txt) biên dịch lại và đạt. Test đó kiểm tra phép tính mã DAC và lớp rơ-le riêng. Tôi chạy thêm `main.cpp` thật trên máy tính, thay GPIO, SPI, Serial và delay bằng mô phỏng. Các thời gian sau là tổng delay trong mã. Điện áp là giá trị lý tưởng suy từ mã DAC và thang đã chọn, chưa đo ở J7.

| Tình huống | Điều đã thấy | Sửa và kiểm thử lại |
|---|---|---|
| [Hai lệnh trong cùng bộ đệm](serial_mock.txt) | Đầu ra đang tắt ở mức đặt 5 V. Gửi `SET DC 0.003` rồi `OUT ON` trong cùng lần đọc. GPIO14 lên 1 khi DAC còn tương ứng 4,9998 V. Sau 25 ms mã mới đưa DAC về giữa và ngắt K3 để chuyển thang | `include/serial_cmd.h:65–73`, `src/main.cpp:129–144`. Xếp yêu cầu bật vào hàng đợi. Chỉ cho phép một nơi đóng K3 sau khi đúng thang, đúng mã và đã ổn định |
| [Giả lập phản hồi kẹt LOW](lockout_mock.txt) | Đang x1 5 V, đặt 30 mV. Khi K3 không xác nhận mở, bộ điều khiển báo FAULT nhưng mã vẫn ghi DAC tương đương **3,0003 V trên thang x1 cũ**. Nếu cực tín hiệu còn dính, điện áp có thể đến tải. `OUT OFF` vẫn trả OK và banner SAFE OFF trong khi STATUS còn báo FAULT | `src/main.cpp:44–70,117` bỏ qua kết quả đổi thang hoặc tắt. `include/serial_cmd.h:74–77` bỏ qua kết quả tắt. Khi lỗi, dừng AC, giữ DAC ở mức zero, nhả K3 và chặn mọi lần ghi khác đến khi khôi phục có kiểm tra. Mọi giao diện phải báo cùng trạng thái |

**AC 40 kHz cần xác minh riêng.** `main.cpp:33–38` gọi `write_pair()` từ ISR mỗi 25 µs. `dac_mcp4922.h:31–39` gọi SPI transaction. Ví dụ [Arduino-ESP32 2.0.17](https://github.com/espressif/arduino-esp32/blob/2.0.17/libraries/SPI/src/SPI.cpp#L165) dùng mutex khi bật khóa HAL, trong khi [FreeRTOS của Espressif](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/system/freertos_idf.html) cấm mutex trong ISR. `platformio.ini` chưa khóa phiên bản. Chốt toolchain, chuyển sang đường truyền SPI phù hợp với thời gian thực, đồng bộ cập nhật buffer và ngừng ghi NVS khi phát nếu chưa chứng minh an toàn. Đo SCK/CS/LDAC khi OLED cập nhật, Serial hoạt động và lúc lưu CAL.

**Các chỗ cần đồng bộ.** Ngưỡng thực là 105 mV và 1,050 V, khác 100 mV và 1 V trong tài liệu. Ở 105 mV RMS /100, đỉnh yêu cầu đã khoảng 14,85 V trước bù. Phải kiểm mã bão hòa tại biên, kể cả sau CAL. Chặn số không hữu hạn hoặc chuỗi lỗi ở lệnh SET/CAL. `STATUS fb_ok` hiện suy từ trạng thái phần mềm. Cần theo dõi phản hồi khi đang bật và xử lý cả trường hợp tháo J6.

## 6. Thứ tự sửa và điều kiện thử

1. Chốt lại op-amp, nguồn, dòng và mã linh kiện. Chốt tải và sai số riêng cho DC và AC. Sửa hướng dẫn đo nguồn vì khi ESP32 chưa cắm, J1 không tự sinh +3V3. Không dùng mức ±18,5 V làm tiêu chí đạt cho NE5532DR.
2. Đặt lại tụ, hồi tiếp, cuộn và tiếp điểm. Giải quyết via trong pad, hướng đầu nối, lỗ và nhãn. Sửa quy trình lưu zone và kiểm ZIP cuối. Chưa có bộ Gerber được phê duyệt trong lần đánh giá này.
3. Sửa trình tự rơ-le, khóa lỗi và cập nhật DAC. Kiểm thử lại hai tình huống ở mục 5, mất nguồn, reset, J6 mở và đổi thang hai chiều. Tách thiết bị cần thử khỏi J7 trong giai đoạn này.
4. Trên bo đã sửa, thử với nguồn giới hạn dòng và tải giả. Đo trực tiếp HI–LO lúc khởi động và chuyển thang. Kiểm DC hai dấu, AC 50/400/1.000 Hz ở các biên thang và tải thực. Đo offset, nhiễu theo băng thông xác định, THD, điện áp đỉnh và độ trôi sau khi rơ-le nóng. Chỉ xác nhận độ chính xác sau khi có số đo và độ không đảm bảo đo tương ứng.

Phạm vi giới hạn ở bo LV10 thấp áp. Đánh giá này không xác nhận an toàn cao áp, cách ly với máy tính hay khả năng cấp công suất cho tải. [Mã kiểm thử mô phỏng firmware](repro/check_main.cpp) và [cách chạy lại](repro/README.md) được lưu cùng báo cáo.

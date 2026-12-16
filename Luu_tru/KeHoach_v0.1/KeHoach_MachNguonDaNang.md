# Nguồn điện áp AC/DC đa thang

**Kế hoạch thực hiện  •  MachNguonDaNang  •  Bản 0.1  •  16/12/2026**

Thiết bị cần phát điện áp từ **3 mV đến 300 V**, có ba tần số AC và hai cực tính DC. Mốc đầu tiên là chứng minh có thể phát và đo đúng 3 mV trên tải thực. Sau đó mới quyết định giải pháp cho 300 V.

| Nội dung | Những gì đã biết | Việc cần xác nhận |
|---|---|---|
| Điện áp | 3 mV đến 300 V theo trao đổi gốc [[01](https://share.gemini.google/OldJtr3dNfMy)]. | Toàn dải cho từng chế độ hay chỉ một số điểm đặt? |
| AC | 50 Hz, 400 Hz và 1.000 Hz. | Dạng sin? Trị hiệu dụng (RMS), đỉnh hay đỉnh-đỉnh? |
| DC | Có DC+ và DC−. | Đảo dấu trên cùng hai cọc hay cần hai đầu ra đồng thời? |
| Mục đích | Phát điện áp đặt trước. | Kiểm tra chức năng, hiệu chuẩn đồng hồ hay cấp công suất cho tải? |

## Lộ trình đề xuất

| Mốc | Sản phẩm cần có | Điều kiện chuyển tiếp |
|---|---|---|
| G0 • Yêu cầu | Phiếu thông số trang 2 và tài liệu của tải. | Biết cần phát gì, cho tải nào, ai sẽ xác nhận kết quả. |
| G1 • Mô hình | Sơ đồ khối, dự toán sai số, mô phỏng và dự toán chi phí. | Có phương pháp đo đủ nhạy ở 3 mV và phương án dự phòng. |
| G2 • Mẫu thấp áp | Mẫu độc lập 3 mV đến 10 V, có AC và DC hai dấu. | Qua thử chức năng, sai số và trạng thái lỗi ở dải đã chốt. |
| G3 • An toàn | Hồ sơ thiết kế, thẩm định và kế hoạch thử cao áp. | Người có chuyên môn duyệt từng phép thử và điều kiện phòng thử. |
| G4 • Bàn giao | Báo cáo đo độc lập, giới hạn sử dụng, mã nguồn và hồ sơ thiết kế. | Mỗi điểm yêu cầu đều có kết luận và bằng chứng đi kèm. |

> **Phạm vi hiện tại** • Đây là kế hoạch kỹ thuật. Chưa có mạch được kiểm chứng, kết quả đo hay chứng nhận hiệu chuẩn. Khi chưa qua G3, chỉ làm mô hình, phần mềm và mẫu thấp áp tách rời hoàn toàn khỏi cao áp.

## Cách dùng tài liệu

Điền trang 2 cùng người sử dụng. Dùng trang 3 đến 7 để chọn phương án và rà soát thiết kế. Trang 8 và 9 quy định cách thử và xử lý sai số. Trang 10 có lịch, đầu việc và dự toán. Các số trong ngoặc vuông dẫn đến tài liệu ở trang 11.

---

# Phiếu chốt thông số

**G0  •  Người sử dụng và người thiết kế cùng điền**

Xin mã thiết bị cần kiểm tra, ảnh nhãn và trang tài liệu ghi trở kháng đầu vào cho từng thang AC/DC. Nếu chưa có số liệu, ghi người sẽ xác minh và ngày hẹn. Các lựa chọn trong bảng chỉ là gợi ý để trao đổi.

| Mã | Câu hỏi cần trả lời | Ghi câu trả lời |
|---|---|---|
| R01 | Chú muốn kiểm tra đồng hồ nào, hiệu chuẩn có truy xuất chuẩn hay cấp điện cho một tải? Ghi hãng và mã máy. | Mục đích, mã máy … |
| R02 | 300 V AC có nghĩa là RMS, đỉnh hay đỉnh-đỉnh? Có cần sin thuần ở cả ba tần số trên toàn dải 3 mV đến 300 V không? | Đơn vị, dạng sóng, các điểm … |
| R03 | DC+ và DC− có cùng dải không? Đảo cực hay xuất đồng thời? Có cần 0 V hoặc AC cộng thêm mức DC không? | Cực tính, dải, số kênh … |
| R04 | Trên từng thang, tải có điện trở và điện dung bao nhiêu, kể cả dây đo? Dòng liên tục, dòng đỉnh và thời gian giữ mức lớn nhất? | Ω, pF, mA, phút … |
| R05 | Chấp nhận lệch bao nhiêu tại 3 mV, 1 V và 300 V? Cần bước đặt nhỏ nhất nào? Quy định theo từng thang và từng chế độ. | % giá trị đặt + µV hoặc mV … |
| R06 | Sai số tần số, méo hài tổng (THD), nhiễu, độ lệch DC trên AC, quá độ khi đổi thang và thời gian ổn định tối đa là bao nhiêu? | Hz, %, µV, giây và băng đo … |
| R07 | Cọc thấp có nối đất không? Tải có nguồn riêng hoặc nối với máy tính không? Cần cách ly với lưới, vỏ, USB và đất ở mức nào? | Sơ đồ nối đất, mức cách ly … |
| R08 | Máy dùng ở đâu, ai vận hành? Nguồn cấp, nhiệt độ, độ ẩm, độ cao, thời gian làm nóng, độ trôi, kích thước và kiểu điều khiển? | Môi trường, giao diện … |
| R09 | Có sẵn máy đo nào, còn hạn hiệu chuẩn không? Ai phụ trách cao áp? Ngân sách tối đa, hạn giao và số máy cần làm? | Thiết bị, người, tiền, ngày … |

> **Ba câu cần hỏi trước** • Chú sẽ nối máy vào tải gì và cần bao nhiêu dòng? Cho phép sai bao nhiêu ở mức nhỏ nhất và lớn nhất? Hai cọc đầu ra cần cách ly với những gì? Xác nhận thêm cách hiểu RMS và hai cực DC trước khi tính tầng công suất.

**Người chốt**  …………………………     **Ngày**  ……………………     **Phiên bản yêu cầu**  ………………

---

# Bốn phép tính để chọn kiến trúc

**G1  •  Các số dưới đây là ví dụ tính toán có điều kiện**

Giả sử dùng một kênh, AC hình sin ghi theo RMS, DC có thể đổi dấu, tải là đầu vào thiết bị đo. Sửa mọi phép tính liên quan nếu phiếu G0 cho kết quả khác.

## 1. Biên độ và tốc độ thay đổi điện áp

Với sin 300 V RMS, điện áp đỉnh bằng 300 × √2 ≈ **424,3 V**, tương ứng khoảng **848,5 V đỉnh-đỉnh**. Ở 1.000 Hz, độ dốc cực đại 2πf × Vđỉnh ≈ **2,67 V/µs** [[02](https://www.ti.com/lit/an/sboa126/sboa126.pdf)]. Đây là mức lý thuyết của tín hiệu. Cần xét thêm tải, dự trữ biên độ, nhiệt và độ méo khi chọn bộ khuếch đại.

Nếu yêu cầu là 300 V đỉnh, giá trị hiệu dụng chỉ khoảng 212,1 V. Ngay ở mẫu thấp áp, sin 10 V RMS cũng cần khoảng ±14,14 V đỉnh. Một tầng chỉ ra được ±10 V sẽ bị cắt đỉnh.

## 2. Tải quyết định công suất

| Ví dụ tại 300 V RMS | Kết quả lý tưởng | Hệ quả cần kiểm tra |
|---|---|---|
| Thuần trở 10 MΩ | 30 µA và 9 mW | Kiểm tra cả trở kháng của thiết bị đo mắc song song. |
| Thuần trở 100 kΩ | 3 mA và 0,9 W | Đánh giá khả năng giữ áp liên tục và phát nhiệt. |
| Thuần trở 10 kΩ | 30 mA và 9 W | Tính lại tầng công suất, giới hạn dòng và tản nhiệt. |
| Thuần dung 1 nF tại 1.000 Hz | 1,885 mA RMS | Tải dung do cáp và đầu vào có thể chi phối dòng AC [[03](https://www.advancedenergy.com/getmedia/e7161b12-99c2-4f7c-8830-47823c819db5/en-hv-amplifier-capacitive-loads.pdf)]. |

Dùng I = V/R, P = V²/R cho tải thuần trở và I = 2πfCV cho tải thuần dung. Với R song song C lý tưởng, cộng hai thành phần dòng theo vectơ. Các con số này không phải chỉ dẫn lắp tải thử cao áp.

## 3. Vì sao cần chia thang

Tỷ số 300 V / 0,003 V = 100.000, tương đương **100 dB** theo điện áp. Nếu dùng một bộ chuyển đổi số sang tương tự (DAC) 16 bit cho dải ±300 V, bước lý tưởng là 600 / 65.536 ≈ 9,16 mV. Với thang ±30 mV DC, bước còn 0,916 µV. Độ phân giải và độ chính xác phải được đánh giá riêng.

## 4. Sai số ở đầu dải

Nếu chỉ cho phép ±0,1% giá trị đặt, giới hạn ở 3 mV là **±3 µV**, còn ở 300 V là **±0,3 V**. Chỉ riêng nhiễu nền hoặc điện áp nhiệt điện tại đầu nối đã cần được kiểm tra ở thang mV [[04](https://www.tek.com/en/documents/product-article/keithley-low-level-measurements-handbook---eighth-edition)]. Đây là ví dụ để chốt R05, chưa phải cam kết của máy.

---

# Chọn phần tự làm và phần dùng lại

**G1  •  Phương án cơ sở để so sánh**

Tự phát triển phần điều khiển, tạo tín hiệu thấp áp và hiệu chỉnh theo thang. Ưu tiên đánh giá một bộ khuếch đại cao áp thương mại đặt ngoài cho lần tích hợp đầu. Nếu mục tiêu là hiệu chuẩn có truy xuất chuẩn ngay, hãy so cả chi phí thuê máy chuẩn hoặc thuê phòng đo.

## Sơ đồ chức năng đề xuất

```text
                                ┌─ Nhánh 3 mV đến 10 V ─── Cổng thấp áp
Điều khiển ── Tạo AC/DC ── Chọn ┤
                                └─ Nhánh 10 đến 300 V ─── Cổng cao áp
       Giám sát độc lập và khóa chéo hai nhánh đầu ra
```

| Khối | Đầu vào và nhiệm vụ | Kết quả cần kiểm tra |
|---|---|---|
| Điều khiển | Núm xoay, màn hình và vi điều khiển kiểm tra chế độ, mức đặt, tần số và trạng thái cho phép. | Lệnh không hợp lệ bị từ chối. Mở máy luôn ngắt đầu ra. |
| Tạo tín hiệu | Điện áp tham chiếu và DAC cho DC hai dấu. Tạo sin bằng bảng mẫu hoặc bộ tổng hợp số trực tiếp (DDS), kèm lọc. | Đo mức DC, tần số, méo và nhiễu trước khi khuếch đại. |
| Nhánh thấp áp | Chọn thang, suy giảm chính xác, đệm tải. Tách đường mV khỏi đường số và đường cao áp. | Giữ được 3 mV trên tải đã chốt, đủ biên độ ở 10 V RMS. |
| Nhánh cao áp | Chỉ nhận tín hiệu điều khiển trong giới hạn sau khi G3 được duyệt. Xem xét bộ khuếch đại lưỡng cực ghép DC. | Xác minh biên độ, dòng liên tục, tải dung, sai số, đất và cách ly. |
| Đầu ra và giám sát | Ưu tiên cổng riêng cho hai nhánh, khóa chéo và có phản hồi độc lập. Nếu dùng chung cọc, đánh giá lại mọi trạng thái lỗi. | Không thể bật đồng thời. Không cho điện áp cao truyền ngược sang nhánh mV. |

## Thiết kế tham khảo đáng xem trước

| Nguồn | Có thể học hoặc dùng lại | Giới hạn cần nhớ |
|---|---|---|
| TI TIPD194 [[05](https://www.ti.com/tool/TIPD194)] | Sơ đồ và danh mục linh kiện nguồn tham chiếu ±10 V, 16 bit. | Dùng để khảo sát DC. Kiểm chứng lại nhiễu, độ trôi và dải AC. |
| ADI CN0304 [[06](https://www.analog.com/en/resources/reference-designs/circuits-from-the-lab/cn0304.html)] | Xem cách tạo sin với AD9834 và tầng đệm. | Phải xử lý lệch DC, biên độ, lọc và méo theo tải riêng. |
| XuNeo [[07](https://github.com/XuNeo/ad5791-voltage-source)] | Nghiên cứu nguồn lập trình LM399 và AD5781/5791. Kho ghi giấy phép MIT. | Đo lại thông số. Xác minh phạm vi giấy phép trước khi sao chép. |
| TU Darmstadt [[08](https://github.com/TU-Darmstadt-APQ/Voltage_reference)] | Xem bố trí PCB KiCad cho mạch tham chiếu âm, giấy phép CERN-OHL-W-2.0. | Có thư viện phụ thuộc. Ghi phiên bản, điều kiện phân phối và thay đổi. |

> **Quy tắc chọn** • Ghi nguồn, phiên bản, giấy phép, điều kiện thử và phần phải thiết kế lại cho từng khối. Chỉ đưa một khối vào mẫu khi đã xác minh được thông số liên quan đến tải của dự án.

---

# Mẫu thấp áp từ 3 mV đến 10 V

**G1 đến G2  •  Làm mẫu độc lập, chưa kết nối bất kỳ khối cao áp nào**

## Chia thang thử nghiệm

| Thang dự kiến | Điểm đặt gợi ý | Rủi ro cần đo trước |
|---|---|---|
| L1 • 3 đến 30 mV | 3, 10 và 30 mV | Nhiễu 50 Hz, điện áp nhiệt điện, độ phân giải và mức nền của máy đo. |
| L2 • 30 đến 300 mV | 30, 100 và 300 mV | Sai số tỷ lệ, rò và độ lệch khi đổi giữa hai thang. |
| L3 • 0,3 đến 3 V | 0,3, 1 và 3 V | Độ tuyến tính, méo hài ở 1.000 Hz và sụt áp theo tải. |
| L4 • 3 đến 10 V | 3, 5 và 10 V | Cắt đỉnh AC, nhiệt, thời gian ổn định và khả năng cấp dòng. |

Các mức AC ghi theo RMS nếu R02 xác nhận. Thiết kế vùng chồng lấn có dự trữ ở các mốc 30 mV, 300 mV và 3 V. Kiểm tra cùng một mức trên cả hai thang. Chỉ giữ số thang cần thiết sau khi có kết quả đo.

## Thứ tự triển khai

1. **Kiểm tra khả năng đo trước.** Dùng nguồn đối chứng phù hợp để đánh giá độ lặp lại và nhiễu của bộ đo tại 3 mV DC và AC ở cả ba tần số. Ghi băng đo, dây, tải và điều kiện nhiệt. Nếu thiếu chuẩn, thuê phép đo trước khi đặt PCB.
2. **Mô phỏng từng khối.** Trong ngspice, quét DC hai dấu và tải, quét đáp ứng AC, mô phỏng quá độ ở ba tần số, xem phổ và nhiễu trong băng đã chốt. Biến thiên dung sai, nhiệt độ và tải R song song C. Ghi rõ phần mô hình bỏ qua [[09](https://docs.kicad.org/8.0/en/eeschema/eeschema.html)].
3. **Chứng minh đường DC.** Dùng nguồn thấp áp cách ly có giới hạn dòng và bo đánh giá phù hợp. Kiểm tra 0 V nếu có, độ lệch, hệ số khuếch đại và cực tính tại 1 V, rồi kiểm tra L1 và L4.
4. **So sánh hai cách tạo sin.** Đo DAC phát bảng mẫu và DDS trên cùng tải tại 1 V. Chọn theo độ méo, mức nền, sai số tần số và công sức hiệu chỉnh. Chạy lại ở hai đầu dải.
5. **Ghép phần chuyển thang.** Khi đầu ra đang ngắt, xác minh thứ tự chuyển, độ ổn định và mức quá độ bằng thiết bị đo phù hợp. Thử khởi động, mất điều khiển và khôi phục ở mẫu thấp áp.

> **Điều kiện qua G2** • Lưu dữ liệu gốc và báo cáo cho mọi điểm thấp áp trong phạm vi đã chốt. Nếu số đo 3 mV còn bị giới hạn bởi máy đo, ghi “chưa đủ bằng chứng” và xử lý nguyên nhân trước khi mở rộng.

## Nếu không đạt 3 mV

So mức nền của hệ đo với tín hiệu từ nguồn đối chứng. Nếu cả hai nguồn cùng sai, kiểm tra thang đo, dây và nhiễu môi trường. Nếu chỉ mẫu thử sai, tách phép đo trước và sau bộ suy giảm để tìm phần gây lỗi. Đánh giá lại số thang, độ trôi và che chắn trước khi tăng số bit của DAC.

---

# KiCad, phần mềm và vỏ máy

**G1 đến G3  •  Hồ sơ cần tạo ở giai đoạn thiết kế**

Máy hiện có KiCad 8.0.5 và thư viện ngspice đi kèm. Dùng KiCad làm nơi quản lý sơ đồ nguyên lý, mạch in và mô hình 3D. Chỉ chuyển một khối sang LTspice khi mô hình của hãng cần môi trường đó.

## Từ nguyên lý đến đặt bo

| Bước | Công việc | Hồ sơ đầu ra |
|---|---|---|
| 1 • Sơ đồ | Tách trang nguồn, tham chiếu, DAC/DDS, các thang, điều khiển và giám sát. Đặt tên tín hiệu, điểm đo, trạng thái mặc định. | Tệp .kicad_pro, .kicad_sch và danh sách lỗi kết nối điện (ERC) đã xử lý [[09](https://docs.kicad.org/8.0/en/eeschema/eeschema.html)]. |
| 2 • Linh kiện | So mã đặt hàng, sơ đồ chân, kích thước và tải định mức với tài liệu hãng. Ghi dung sai, hệ số nhiệt, nguồn hàng và mã thay thế. | Bảng vật tư (BOM), thư viện ký hiệu, chân linh kiện, mô hình và phiên bản. |
| 3 • PCB | Làm bo thấp áp trước. Xác định dòng hồi, vùng nhạy mV, đường số, nhiệt và che chắn. Tạo luật theo vùng, kiểm tra khoảng cách thực và lỗi bố trí (DRC). | .kicad_pcb, .kicad_dru, báo cáo DRC, giải trình ngoại lệ và bản rà soát độc lập [[10](https://docs.kicad.org/8.0/en/pcbnew/pcbnew.html)]. |
| 4 • Vỏ máy | Kiểm tra mô hình 3D, xuất STEP sang FreeCAD hoặc công cụ cơ khí tương đương. Kiểm tra cọc, vách ngăn, đầu cắm, lỗ vít, dây và tản nhiệt. | Tệp STEP, bản vẽ mặt máy và biên bản kiểm tra va chạm khi lắp. |
| 5 • Sản xuất | Chỉ phát hành phiên bản đã duyệt. Mở lại Gerber và tệp khoan để kiểm tra. Đối chiếu mặt lắp, cực tính và danh sách tọa độ linh kiện. | Bộ Gerber, tệp khoan, BOM, tọa độ lắp, bản vẽ và mã phiên bản. |

## Phần mềm điều khiển

- **Trạng thái.** Mở máy ở chế độ ngắt đầu ra, tự kiểm tra rồi chờ xác nhận. Hiển thị rõ mức đặt, đơn vị, AC RMS hoặc dấu DC, tần số, thang và trạng thái đầu ra thực tế.
- **Đổi chế độ.** Ngắt phát, xác nhận trạng thái an toàn, đổi thang, kiểm tra phản hồi rồi mới cho phép phát lại. Quá thời gian, mất phản hồi hay dữ liệu lỗi phải khóa đầu ra. Sau mất nguồn cần xác nhận mới.
- **Hiệu chỉnh.** Lưu hệ số theo số máy, phiên bản bo, thang, chế độ và tần số. Kiểm tra toàn vẹn dữ liệu, giữ bản trước để phục hồi. Ghi nhật ký lệnh, số đo và lỗi.

> **Thử trước trên mô hình** • Mô phỏng lệnh vượt dải, mất liên lạc, sai dữ liệu, mất nguồn và phản hồi kẹt. Bảo vệ phần cứng phải hoạt động độc lập khi phần mềm treo.

---

# Quyết định cho dải 10 đến 300 V

**G3  •  Thẩm định an toàn trước khi cấp điện**

> **Nguy cơ điện giật chết người** • Với giả thiết 300 V RMS, đỉnh sin vượt 424 V. Chỉ người có chuyên môn cao áp tại khu thử phù hợp được thực hiện phần này theo quy trình đã duyệt. Khi chưa có người phụ trách hoặc chưa chứng minh được an toàn, dừng ở G2 [[11](https://webstore.iec.ch/en/publication/59769), [12](https://webstore.iec.ch/en/publication/75915), [13](https://www.hse.gov.uk/pubns/indg354.pdf), [14](https://www.tek.com/en/documents/technical-brief/floating-oscilloscope-measurements-and-operator-protection)].

## So sánh phương án

| Phương án | Điểm có lợi | Điều kiện quyết định |
|---|---|---|
| Thuê hoặc mua bộ khuếch đại lưỡng cực | Có thể phục vụ AC và DC. Giảm phần cao áp phải tự phát triển. | Kiểm tra tải thực, độ méo, nhiễu, đất, cách ly, giới hạn dòng liên tục và tài liệu an toàn. |
| Biến áp cho AC, đường DC riêng | Có thể cân nhắc khi chỉ cần vài mức AC cố định. | Biến áp thông thường không truyền DC ổn định. Phải xác minh đáp ứng 50 đến 1.000 Hz và sai số theo tải của cả hai đường. |
| Tự thiết kế tầng cao áp | Có thể tùy biến công suất và giao diện theo tải. | Chỉ xem xét nếu hai cách trên không đáp ứng và có nguồn lực thẩm định điện, nhiệt, cách điện và lỗi đơn. Lập lịch riêng. |

Ví dụ đối chiếu là Trek 2205 [[15](https://www.advancedenergy.com/getmedia/8f7be06a-586c-43c4-bb38-2267ff0237c8/ENG-HV-Amplifier-Trek-2200-Series-11-11-2025.pdf)]. Hãng ghi ±500 V DC hoặc đỉnh AC, hệ số khuếch đại danh định 50 V/V. Mức 300 V RMS cần khoảng 8,49 V đỉnh ở đầu vào lý tưởng. Đây mới là phép kiểm tra biên độ. Độ chính xác DC theo toàn thang của hãng chưa đủ để kết luận đạt R05 trên mọi thang hoặc có đầu ra cách ly.

## Hồ sơ bắt buộc trước mỗi đợt thử cao áp

- **Phạm vi và cách điện.** Người thẩm định xác định tiêu chuẩn áp dụng [[11](https://webstore.iec.ch/en/publication/59769), [12](https://webstore.iec.ch/en/publication/75915)], sơ đồ nối đất, điện áp làm việc, quá áp, độ cao, vật liệu, ô nhiễm, khoảng cách qua không khí và đường rò bề mặt. Rà cả cổng USB, vỏ, đầu nối, dây và vít.
- **Bảo vệ độc lập.** Rà soát giới hạn dòng, ngắt khi quá nhiệt, liên động nắp, dừng khẩn, xả điện tích và xác nhận hết điện bằng phép đo độc lập. Kiểm tra tình huống tiếp điểm kẹt, mất hồi tiếp, mất đất bảo vệ và sai thang trên mô hình trước.
- **Điều kiện đo.** Có vùng hạn chế tiếp cận, che chắn, thiết bị đo và phụ kiện đúng điện áp, tần số, điện áp chế độ chung và môi trường. Giữ nguyên nối đất bảo vệ của máy hiện sóng. Dùng phương pháp đo vi sai hoặc cách ly đã được duyệt [[13](https://www.hse.gov.uk/pubns/indg354.pdf), [14](https://www.tek.com/en/documents/technical-brief/floating-oscilloscope-measurements-and-operator-protection)].
- **Quyền dừng.** Ngắt và cô lập khi mất liên động, quá dòng, quá nhiệt, dao động hoặc điện áp dư chưa xác định. Không chạm chỉ vì màn hình báo tắt. Ghi nguyên nhân và yêu cầu duyệt lại trước khi tiếp tục.

---

# Ma trận thử và tiêu chí nghiệm thu

**G2 và G4  •  Chỉ áp dụng hàng cao áp sau G3**

Chuẩn hóa mỗi phép thử theo chế độ, thang, tải, điều kiện môi trường và thời gian ổn định. Các điểm dưới đây là đề xuất lấy mẫu. Sau G0, bổ sung mọi điểm khách hàng yêu cầu. Phép đo hữu hạn chỉ chứng minh kết quả tại điều kiện đã thử.

| Mã thử | Phạm vi và cách đánh giá | Điều kiện đạt |
|---|---|---|
| T01 • R03, R07 | Trên mô hình và bo thấp áp, thử khởi động, mất nguồn, lệnh ngoài dải, dữ liệu lỗi, phản hồi sai và khôi phục. | Đầu ra bị khóa khi có lỗi. Không tự phát lại. Có nhật ký. |
| T02 • R03, R05 | DC ở 3, 10, 30, 100, 300 mV và 1, 3, 5, 10 V. Kiểm tra từng dấu. Kiểm tra 0 V riêng nếu được yêu cầu. | Đúng cực tính. Mỗi điểm đạt giới hạn sau khi xét độ không đảm bảo đo. |
| T03 • R02, R05, R06 | AC tại chín mức T02, mỗi mức đo 50, 400 và 1.000 Hz. Ghi RMS, tần số, THD, thành phần DC và nhiễu. | Đạt từng chỉ tiêu đã chốt. Kiểm tra riêng mức nền 50 Hz tại 3 mV. |
| T04 • R04, R06 | Đo hai phía ranh giới thang và cùng một mức trên hai thang. Thử các tải đã phê duyệt, theo dõi quá độ và thời gian ổn định. | Không vượt giới hạn quá độ, sai số giữa hai thang và thời gian chờ đã chốt. |
| T05 • R04, R08 | So khi mới bật và sau làm nóng, lặp theo thời gian giữ mức. Ghi nhiệt độ vỏ, môi trường, tải và độ trôi. | Đạt giới hạn nhiệt và độ trôi theo điều kiện vận hành. |
| T06 • R07 | Đơn vị có chuyên môn xác minh bảo vệ và lỗi đơn theo hồ sơ G3. Dùng mô phỏng hoặc bộ thử phù hợp cho lỗi nguy hiểm. | Có biên bản cho từng cơ chế bảo vệ. Lỗi nghiêm trọng phải được xử lý và thử lại. |
| T07 • R02 đến R07 | Sau G3, phòng thử đánh giá các mốc đề xuất 10, 30, 100, 200 và 300 V trong từng chế độ được duyệt. Kiểm tra cả vùng giao 10 V. | Đạt từng mức và từng tải. Có dữ liệu độc lập ở 300 V, 1.000 Hz nếu thuộc phạm vi. |

## Khối lượng của một lượt thử biên độ

Nếu đủ năm chế độ, chín mức thấp áp tạo **45 tổ hợp**. Năm mức còn lại tạo **25 tổ hợp** cho nhánh cao áp, gồm phép đối chiếu riêng ở 10 V. Với hai điều kiện tải và ba lần lặp, cần 420 số đo trước khi tính thêm điểm 0 V, vùng giao nội bộ, thử lỗi và thử nhiệt.

> **Điều kiện thử lại** • Khi thay bo, firmware, hệ số hoặc phương pháp đo, đánh dấu dữ liệu cũ, xác định các phép thử chịu ảnh hưởng và chạy lại. Không xóa các kết quả bất lợi.

---

# Hiệu chỉnh và kiểm chứng độc lập

**G2 và G4  •  Kiểm tra từng mức trên từng tải**

## Trước khi ghi hệ số

Chọn thiết bị tham chiếu có hồ sơ hiệu chuẩn và độ không đảm bảo đo phù hợp tại đúng mức và tần số cần thử. Với đồng hồ đo giá trị hiệu dụng thực (True RMS), kiểm tra thêm mức tín hiệu tối thiểu, băng thông, sai số theo thang và ảnh hưởng của tải. Đo THD bằng bộ phân tích phù hợp. Ghi băng đo và số bậc hài.

| Nguồn sai lệch | Cách đánh giá | Quyết định |
|---|---|---|
| Bản thân nguồn phát | Xét bước DAC, độ phi tuyến, lệch DC, sai số tỷ lệ, trôi nhiệt và độ ổn định theo tải. | Lập dự toán sai số thiết kế cho từng thang. Ưu tiên sửa nguyên nhân không ổn định. |
| Hệ thống đo | Dùng chứng chỉ, thông số theo mức và tần số, độ phân giải, độ lặp lại, dây, tải và bộ chia nếu có. | Quy đổi về cùng đơn vị tại cọc ra. Tránh tính trùng một thành phần. |
| Phương pháp | Đo lặp khi tắt và bật tín hiệu, so dây và tải, theo dõi nhiệt độ và nhiễu môi trường. | Ghi rõ điều kiện ảnh hưởng đến số đo và phạm vi hiệu lực. |

## Tách hiệu chỉnh khỏi nghiệm thu

1. **Ghi trước hiệu chỉnh.** Thu số liệu gốc sau thời gian làm nóng đã chốt. Với DC, ước lượng sai lệch điểm không và hệ số tỷ lệ theo thang. Với AC, đánh giá tỷ lệ theo thang và từng tần số.
2. **Khóa hệ số theo phiên bản.** Ghi người thực hiện, ngày, số máy, nguồn chuẩn và các điểm dùng để hiệu chỉnh. Giữ bản gốc. Không dùng hệ số để che dao động, cắt đỉnh hoặc lỗi phần cứng.
3. **Đo kiểm chứng.** Đo lại bằng lượt độc lập, gồm cả các điểm chưa dùng để khớp hệ số, ví dụ 7 mV, 70 mV, 0,7 V và 7 V. Kiểm tra lại hai đầu dải sau khi thay đổi tải.

## Quy tắc ra quyết định đề xuất

Gọi e là giá trị đo đã hiệu chính trừ giá trị đặt, T là giới hạn sai số cho phép tại điểm đó. Tính độ không đảm bảo chuẩn tổng hợp (uc), có xét tương quan. Ghi hệ số phủ k và độ không đảm bảo đo mở rộng U = k × uc [[16](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-5-combined-standard-uncertainty), [17](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-6-expanded-uncertainty)]. Thống nhất quy tắc sau trước khi thử [[18](https://ilac.org/publications-and-resources/ilac-guidance-series/)].

> **Đạt** khi trị tuyệt đối của e cộng U không vượt T. **Không đạt** khi trị tuyệt đối của e trừ U lớn hơn T. Các trường hợp còn lại ghi **chưa đủ bằng chứng**. Ví dụ ở 3 mV, nếu T = 3 µV và U = 1 µV, sai lệch 1,5 µV đạt, còn 2,5 µV chưa đủ bằng chứng.

**Mỗi dòng nhật ký** ghi mã thử, phiên bản bo và phần mềm, bộ hệ số, thiết bị chuẩn, ngày giờ, nhiệt độ, tải, thang, chế độ, tần số, giá trị đặt, giá trị đo, e, T, U, k, kết luận và tệp dữ liệu gốc.

---

# Lịch làm việc và kinh phí

**Ước tính ban đầu  •  Tính từ khi bắt đầu, chưa có ngày giao cam kết**

Dự kiến một người thiết kế chính, có hỗ trợ đo lường và chuyên gia cao áp theo mốc. Lịch giả định tiếp cận được máy chuẩn, một vòng PCB thấp áp và bộ cao áp thương mại. Thời gian đặt hàng, sửa bo, chờ phòng thử và chứng nhận bên ngoài cần cộng riêng.

| Thời gian | Người phụ trách và công việc | Mốc bàn giao |
|---|---|---|
| Tuần 1 | Người dùng và thiết kế thu tài liệu tải, chốt R01 đến R09 và xác nhận nơi đo. | G0 • Phiếu yêu cầu có phiên bản. |
| Tuần 2 | Thiết kế và đo lường lập mô hình R, C, ngân sách sai số và thử khả năng đo 3 mV. Xin báo giá. | G1 • Chọn thang và phương án dự phòng. |
| Tuần 3 và 4 | Thiết kế kiểm tra mẫu DC và AC trên bo đánh giá. Viết phần mềm mô phỏng và thiết kế PCB thấp áp. | Báo cáo so sánh DAC/DDS, sơ đồ, BOM và hồ sơ đặt bo. |
| Tuần 5 và 6 | Lắp bo khi đã nhận, kiểm tra từng khối, ghép phần mềm, thử T01 đến T05, sửa và đo lại. | G2 • Mẫu thấp áp và báo cáo điểm chưa đạt. |
| Tuần 7 và 8 | Chuyên gia cao áp cùng thiết kế rà tải, nguồn, vỏ, lỗi đơn, dụng cụ và phương án thử. | G3 • Quyết định cho phép thử có điều kiện hoặc dừng. |
| Tuần 9 đến 12 | Nếu qua G3, phòng thử thực hiện T06, T07, xác nhận tích hợp, hiệu chỉnh, đo độc lập và rà hồ sơ. | G4 • Bàn giao theo phạm vi đã chứng minh. |

## Việc làm ngay trong ba ngày đầu

- [ ] **Ngày 1.** Điền phiếu trang 2, xin thông số tải và chọn ba điểm quan trọng nhất cần chứng minh.
- [ ] **Ngày 2.** Lập bảng tải và dung sai theo chế độ. Đối chiếu khả năng đo 3 mV AC ở cả ba tần số với tài liệu của máy chuẩn. Liệt kê thiết bị còn thiếu.
- [ ] **Ngày 3.** Vẽ sơ đồ khối, so sánh chi phí mua hoặc thuê, phân công người thẩm định. Nếu G0 còn mở, chỉ mô phỏng các kịch bản và ghi rõ giả định.

## Kinh phí và hồ sơ giao nhận

Xin báo giá riêng cho bo thử, linh kiện, PCB và lắp ráp, cơ khí, bộ cao áp, thiết bị chuẩn, giờ phòng thử và nhân công. So tổng chi phí thuê với mua theo số ngày sử dụng. Dự trù một lần sửa bo, vận chuyển và thuế. Đặt trần chi phí tại G0, cập nhật báo giá tại G1 và duyệt lại trước G3.

**Bàn giao** gồm yêu cầu, sơ đồ, PCB, BOM, mô hình, bản vẽ vỏ, mã nguồn, hướng dẫn dựng lại, hệ số theo số máy, dữ liệu thô, báo cáo an toàn, hướng dẫn vận hành và danh sách giới hạn. Ghi riêng chế độ bị khóa nếu chưa đạt.

---

# Tài liệu đối chiếu

**Tra cứu ngày 16/12/2026  •  Chọn tên tài liệu để mở liên kết**

## Yêu cầu và tính toán

[01] [Gemini • Thiết Kế Mạch Nguồn Đa Năng](https://share.gemini.google/OldJtr3dNfMy) — Trao đổi gốc về dải điện áp, AC, DC và KiCad.

[02] [Texas Instruments • SBOA126](https://www.ti.com/lit/an/sboa126/sboa126.pdf) — Quan hệ giữa tần số, biên độ đỉnh và tốc độ thay đổi điện áp.

[03] [Advanced Energy • Driving Capacitive Loads](https://www.advancedenergy.com/getmedia/e7161b12-99c2-4f7c-8830-47823c819db5/en-hv-amplifier-capacitive-loads.pdf) — Dòng cần thiết khi kích tải điện dung.

[04] [Keithley • Low Level Measurements Handbook](https://www.tek.com/en/documents/product-article/keithley-low-level-measurements-handbook---eighth-edition) — Nhiễu, ảnh hưởng nhiệt và phép đo tín hiệu nhỏ.

## Mạch tham khảo và công cụ

[05] [Texas Instruments • TIPD194](https://www.ti.com/tool/TIPD194) — Thiết kế tham chiếu DC, sơ đồ và bảng vật tư.

[06] [Analog Devices • CN0304](https://www.analog.com/en/resources/reference-designs/circuits-from-the-lab/cn0304.html) — Bộ tạo dạng sóng DDS dùng AD9834 và tầng đệm.

[07] [XuNeo • ad5791-voltage-source](https://github.com/XuNeo/ad5791-voltage-source) — Dự án nguồn điện áp sử dụng LM399 và DAC.

[08] [TU Darmstadt APQ • Voltage_reference](https://github.com/TU-Darmstadt-APQ/Voltage_reference) — Tệp KiCad, thư viện và điều kiện sử dụng.

[09] [KiCad 8.0 • Schematic Editor](https://docs.kicad.org/8.0/en/eeschema/eeschema.html) — Sơ đồ, kiểm tra kết nối và mô phỏng ngspice.

[10] [KiCad 8.0 • PCB Editor](https://docs.kicad.org/8.0/en/pcbnew/pcbnew.html) — Luật thiết kế, kiểm tra PCB, xuất STEP và tệp sản xuất.

## An toàn và lựa chọn thiết bị

[11] [IEC 61010-1 • Bản hợp nhất 3.1](https://webstore.iec.ch/en/publication/59769) — Yêu cầu an toàn chung cho thiết bị đo và phòng thí nghiệm.

[12] [IEC 61010-2-030 • Bản 2023](https://webstore.iec.ch/en/publication/75915) — Phạm vi yêu cầu riêng cho mạch thử hoặc đo nối ra bên ngoài.

[13] [HSE • Safety in electrical testing at work](https://www.hse.gov.uk/pubns/indg354.pdf) — Đánh giá rủi ro và tổ chức khu thử điện.

[14] [Tektronix • Floating Oscilloscope Measurements](https://www.tek.com/en/documents/technical-brief/floating-oscilloscope-measurements-and-operator-protection) — Đo vi sai và bảo vệ người vận hành.

[15] [Advanced Energy • Trek 2200 Series](https://www.advancedenergy.com/getmedia/8f7be06a-586c-43c4-bb38-2267ff0237c8/ENG-HV-Amplifier-Trek-2200-Series-11-11-2025.pdf) — Bảng thông số bộ khuếch đại, xem cột 2205 ở trang 2.

## Đo lường và kết luận

[16] [NIST • TN 1297, mục 5](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-5-combined-standard-uncertainty) — Độ không đảm bảo chuẩn tổng hợp.

[17] [NIST • TN 1297, mục 6](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-6-expanded-uncertainty) — Hệ số phủ và độ không đảm bảo đo mở rộng.

[18] [ILAC • G8:09/2019](https://ilac.org/publications-and-resources/ilac-guidance-series/) — Hướng dẫn lập quy tắc quyết định và công bố sự phù hợp.

> **Giới hạn áp dụng** • Các trang IEC công khai nêu phạm vi tiêu chuẩn. Người thẩm định cần tra toàn văn và phiên bản áp dụng tại nơi sử dụng trước khi duyệt. Thông số của thiết kế mẫu hoặc thiết bị thương mại không tự động trở thành thông số của dự án.

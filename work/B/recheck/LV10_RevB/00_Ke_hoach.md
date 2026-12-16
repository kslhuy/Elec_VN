# LV10 Rev B | Nguồn áp độc lập dùng một bộ sạc

**Mục tiêu** — Cắm một bộ cấp USB-C 5 V ổn áp rồi chọn chế độ và biên độ ngay trên thiết bị. Giữ dải thử 3 mV đến 10 V của Rev A. Tải thiết kế tạm thời là ngõ đo từ 1 MΩ, tổng điện dung đến 1 nF. Đây là bản thử thấp áp, không nối vào điện lưới hay khối 300 V.

| Mốc | Công việc | Cách nghiệm thu |
|---|---|---|
| 1. Nguồn | USB-C 5 V, hạn chế dòng nạp tụ, nguồn logic 3,3 V và module DC/DC đối xứng. | Kiểm tra chiều chân, ngân sách dòng và biên độ đỉnh 10 V RMS. Đo lại cả hai nhánh khi khởi động và mất nguồn. |
| 2. Điều khiển | STM32F401RET6, dao động 8 MHz, SWD, UART, OLED 3,3 V qua đầu cắm và năm phím. | Khởi động ngắt đầu ra, chỉnh điện áp và chuyển chế độ không cần máy tính sau khi nạp. |
| 3. Tạo áp | Giữ DAC và bốn thang, tăng điện trở nối tiếp, giám sát hai nguồn, rơ-le có hồi tiếp. | Kiểm tra tính toán suy hao, mô phỏng tín hiệu và thử tình huống lỗi. |
| 4. KiCad | Dựng sơ đồ, PCB 4 lớp, bản lắp, STEP, danh sách linh kiện và gói làm mẫu riêng. | Kiểm tra ERC, DRC, đối chiếu sơ đồ, tọa độ và lỗ khoan. |
| 5. Mã điều khiển | Biên dịch chương trình ARM, thử trên máy tính, kiểm tra các điểm đặt và tự ngắt. | Lưu kết quả và các giới hạn chưa thử được trên máy tính. |
| 6. Bo thật | Sau khi duyệt thiết kế và đặt mẫu, thử nguồn khi J4 hở, kiểm tra nhiễu, tải, thang và hiệu chỉnh. | Chỉ duyệt sau khi có số đo thực. Không tự động gửi file đi đặt hàng. |

**Quyết định nguồn** — Dùng bộ sạc 5 V / 2 A, không đàm phán điện áp cao. Chọn TMR 1-0523 cho ±15 V thay vì ±16 V. Mức 10 V RMS cần đỉnh 14,142 V. Phải kiểm chứng giới hạn này ở đầu ra khi có tải, ở cả ba tần số. USB-C chỉ cấp nguồn. Cổng UART 3,3 V dành cho máy tính khi cần. Mass logic và LO nối chung.

# Hồ sơ để xưởng rà soát mẫu đầu tiên

**Chưa duyệt sản xuất.** Gói LV10_B_Gerber_Drill.zip dành cho PCB trần. Mở và so lại bản xem trước của xưởng trước khi chấp thuận. Bản hiện tại có kích thước 148 × 92 mm, dày danh định 1,6 mm, bốn lớp đồng. Hai lớp trong là mặt phẳng GND. Đối chiếu biên dạng, bốn lỗ M3 không mạ, lỗ mạ chân linh kiện và bốn rãnh mạ ở J1. KiCad dùng khoảng cách tối thiểu 0,15 mm và lỗ via 0,30 mm.

## Hồ sơ lắp ráp

- BOM.csv có mã **đề xuất** cho 91 vị trí trên PCB, không gồm 15 điểm đo đồng trần và 4 lỗ bắt vít. Sources.csv dẫn tới nguồn tra cứu của 27 mã cho 66 vị trí tụ và điện trở. Điện áp ghi cho tụ là mức yêu cầu tối thiểu. Kiểm tra tồn kho, quy cách đóng gói, chiều cao và điện dung hiệu dụng trước khi thay mã.
- LV10_B_All.csv là bảng gốc. Ba tệp SMD, Hybrid và THT tách từ cùng bảng. Không cộng số lượng của bảng gốc vào các bảng tách. Cả 91 vị trí nằm mặt trên. Đơn vị mm theo tọa độ KiCad, trục Y mang dấu âm. Phần mềm xưởng có thể dùng gốc hoặc quy ước góc xoay khác. Đối chiếu ảnh xưởng với [mặt lắp](../07_3D/LV10_B_Top.png) và [bản vẽ](../02_Ho_so/LV10_B_Assembly.pdf). J1 có cả chân tiếp xúc dán và tai xuyên lỗ.
- Kiểm tra chấm chân 1 của U1, U3, U7, Y1, Q1, cực D1 và hướng giắc. J3 phải cho dây đi ra cạnh dưới. Kiểm tra vỏ USB-C có cắm hết chiều sâu khi có vỏ máy. Xác nhận PS1 loại hai đầu ra ±15 V, K1 đúng loại xuyên lỗ 5 V và Y1 là bộ dao động chủ động. Không thay bằng thạch anh thụ động dựa trên hình dựng Y1.
- R4–R10 và R14–R15 cần điện trở màng mỏng 0,05% với hệ số nhiệt không quá 10 ppm/K. C5 và C6 dùng C0G 2%. Giữ R16 đúng công suất, kiểm tra đặc tính xung và mức giảm công suất theo nhiệt độ. Đối chiếu C28 với yêu cầu VCAP của STM32.
- Đặt nắp nối J4 **rời khỏi bo** khi bàn giao để thử nguồn. Chuẩn bị OLED, dây và nắp nối theo [quy trình thử](../02_Ho_so/Thu_bo_dau_tien.md). Nếu xưởng nạp trước, dùng LV10_B.hex, đọc lại để xác minh và không tự bật đầu ra.

## Điểm cần duyệt trước khi làm nhiều bo

Kiểm tra lắp cơ khí, dòng lúc bật máy, mức áp khi rút/cắm, nhiễu nguồn chuyển mạch và sai lệch do nhiệt tại thang 3 mV. Kiểm tra méo ở 10 V RMS tại cả ba tần số. Xác nhận chức năng tự ngắt và cách khởi động lại. Chưa có kết quả đo thực tế hay chứng nhận độ chính xác, EMC, an toàn điện hoặc độ bền.

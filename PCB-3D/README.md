# PCB Viewer cho LV10

Nhấp đúp vào [Xem-3D.html](../Xem-3D.html) để mở bằng Chrome hoặc Edge có WebGL 2. Có thể chép riêng tệp HTML sang máy khác. Tệp chứa sẵn ba mô hình, ảnh thu nhỏ, phông chữ và mã trình xem. Không cần cài KiCad, Node.js hay chạy máy chủ để xem.

| Bo mạch | Kích thước | Lớp đồng | Mã có mô hình 3D |
| --- | --- | ---: | ---: |
| LV10 ESP32 Proto v1.1 | 140 × 90 mm | 2 | 103 |
| LV10 Rev B | 148 × 92 mm | 4 | 91 |
| LV10 Rev A | 106 × 68 mm | 4 | 46 |

## Thao tác

- Kéo để xoay, kéo chuột phải để di chuyển, cuộn để thu phóng. Trên màn hình cảm ứng, dùng một ngón để xoay hoặc hai ngón để di chuyển và thu phóng.
- Bấm **1**, **2**, **3**, **4** để chuyển giữa góc 3D, mặt trên, mặt dưới và cạnh. Bấm **R** để đưa bo về vừa khung, **F** để bật hoặc thoát toàn màn hình.
- Nhấn **/** rồi nhập mã, giá trị hoặc tên footprint. Nhấn **Enter** để đến kết quả đầu tiên. Có thể nhấp vào linh kiện trên bo để xem thông tin hoặc nhấp đúp để phóng to.
- Mở **Đường đồng** để xem riêng đường mạch và vùng đồng của từng lớp. Chọn **Tất cả** để trở về. Ở chế độ riêng, trình xem ẩn pad và via vì KiCad xuất chúng thành nhóm riêng. Nút mũi tên cạnh **Hiển thị** khôi phục các lớp và đưa linh kiện về vị trí gốc.
- Nút máy ảnh lưu PNG nền trong suốt theo góc hiện tại. **Tải GLB** lưu nguyên mô hình xuất từ KiCad, độc lập với màu hiển thị, trạng thái ẩn lớp và khoảng tách linh kiện.

## Nguồn mô hình

Mỗi bo được xuất trực tiếp từ tệp `.kicad_pcb` trong thư mục `01_KiCad` của dự án tương ứng. Số linh kiện tính theo mã tham chiếu duy nhất có mô hình. Lỗ gá và điểm đo không có khối 3D riêng vẫn nằm trên hình học của bo. Ở bản ESP32, J3 gồm cả đế cắm và khối module. J3, PS1 và SW1 dùng hình khối giản lược từ thư mục `Envelopes`.

## Cập nhật sau khi sửa KiCad

Trình xem lưu bản xuất tại thời điểm đóng gói. Để cập nhật, dùng Node.js 22 trở lên, KiCad 10 với thư viện 3D chuẩn và chạy các lệnh dưới đây từ thư mục `PCB-3D`. Trên Windows, nếu cài KiCad ở đường dẫn khác mặc định, đặt biến môi trường `KICAD_CLI` trỏ đến `kicad-cli.exe`.

```powershell
npm.cmd ci
npm.cmd run refresh
npm.cmd test
```

- `refresh` xuất GLB, ảnh thu nhỏ vào `build` rồi tạo lại `../Xem-3D.html`. Công cụ chỉ đọc các dự án KiCad.
- `npm.cmd run build` dùng lại bản xuất trong `build` để đóng gói nhanh sau khi chỉnh giao diện. Dùng `refresh` sau khi thay đổi bo mạch.
- `npm.cmd test` kiểm tra hình học và chạy Chrome ngoại tuyến. Có thể đặt `BROWSER` thành `msedge` để thử bằng Edge.
- Danh sách bo ở `build.mjs`. Bộ đọc hiện dành cho ba PCB hình chữ nhật và định dạng GLB từ KiCad 10.0.9. Khi thêm bo hoặc thay đổi thiết kế, cập nhật các thông số kiểm thử tương ứng trong `test.mjs`.
- Trình xem dùng Three.js theo giấy phép MIT và Inter theo SIL Open Font License. Các thông báo giấy phép nằm trong tệp HTML.

# Trình xem PCB của LV10 S3

## Xem vỏ và PCB trong cùng cảnh

Mở [May-3D.html](../LV10_S3/07_3D/May-3D.html) hoặc [trang trực tuyến](https://lv10-s3-explorer.huyq1471.chatgpt.site). [Hướng dẫn](../LV10_S3/Web-3D.md) có cách gửi góc nhìn, cập nhật mô hình và tạo gói web độc lập. Trình xem dùng dữ liệu hình học của vỏ đã bỏ bo STEP, đưa PCB đầy đủ từ KiCad vào cùng hệ tọa độ và kiểm tra vị trí đế khi tải.

## Trình xem PCB riêng

Nhấp đúp vào [trình xem LV10 S3](../LV10_S3/07_3D/PCB-3D.html) để mở bằng Chrome hoặc Edge có WebGL 2. Có thể chép riêng tệp HTML sang máy khác. Các mô hình, thông tin đường mạch, ảnh thu nhỏ, phông chữ và mã trình xem đều được nhúng sẵn. Không cần cài KiCad hay chạy máy chủ để xem.

| Bo mạch | Kích thước | Lớp đồng | Mã có mô hình 3D |
| --- | --- | ---: | ---: |
| LV10 ESP32-S3 v2.0 | 140 × 90 mm | 4 | 135 |

## Thao tác

- Kéo để xoay, kéo chuột phải để di chuyển, cuộn để thu phóng. Trên màn hình cảm ứng, dùng một ngón để xoay hoặc hai ngón để di chuyển và thu phóng.
- Bấm **1**, **2**, **3**, **4** để chuyển giữa góc 3D, mặt trên, mặt dưới và cạnh. Bấm **R** để đưa bo về vừa khung, **F** để bật hoặc thoát toàn màn hình.
- Nhấn **/** rồi nhập mã, giá trị, tên footprint hoặc tên tín hiệu. Nhấn **Enter** để đến kết quả đầu tiên. Có thể nhấp vào linh kiện trên bo để xem thông tin hoặc nhấp đúp để phóng to.
- Mở **Đường đồng** để xem riêng đường mạch và vùng đồng của từng lớp. Chọn **Tất cả** để trở về. Ở chế độ riêng, trình xem ẩn pad và via gốc vì KiCad xuất chúng thành nhóm riêng. Các pad và via được tô theo tín hiệu vẫn xuất hiện trên lớp tương ứng. Nút mũi tên cạnh **Hiển thị** khôi phục các lớp và đưa linh kiện về vị trí gốc.
- Nút máy ảnh lưu PNG nền trong suốt theo góc hiện tại. **Tải GLB** lưu nguyên mô hình xuất từ KiCad, độc lập với màu hiển thị, trạng thái ẩn lớp và khoảng tách linh kiện.

## Theo dấu một tín hiệu

1. Trên LV10 S3, chọn **Tô đường mạch → OUT_HI**, hoặc tìm `OUT_HI` bằng **/**. Cũng có thể nhấp vào J7 rồi chọn chân 1 trong thẻ linh kiện. Trên điện thoại mở bảng tùy chọn bằng nút menu.
2. Trình xem phóng to đường ra từ K3 tới J7, TP5, D11 và U8. Vàng là F.Cu, xanh ngọc là B.Cu. Hai via hồng đánh dấu chỗ chuyển lớp. Pad màu kem. Hiệu ứng xuyên vật thể giúp thấy cả phần nằm dưới linh kiện. Chọn **3D** để xoay, hoặc chọn từng lớp đồng để tách hai mặt.
3. Nút tên chân ở thanh bên đưa tới linh kiện có mô hình. Tên chân màu xám chỉ pad không có khối 3D riêng. Nhấn tên tín hiệu ở khung hình để trở lại toàn bộ đường nối. Dấu × bên cạnh sẽ bỏ tô.

Ví dụ này có 5 pad, 2 via và tổng chiều dài các đoạn tâm đường mạch khoảng 50,59 mm. Số đo cộng cả các nhánh, không tính chiều sâu via hay vùng đổ đồng. Với GND, trình xem ghi rõ các lớp có vùng đồng. Chỉ đoạn dây, pad và via có lớp màu phủ riêng. Xem mặt phẳng đồng gốc bằng mục **Đường đồng**. Dữ liệu dùng để lần mạch và đối chiếu sơ đồ. Kiểm tra dung sai, kết nối điện và sản xuất trong KiCad.

## Nguồn mô hình

Mô hình xuất trực tiếp từ [PCB trong KiCad](../LV10_S3/01_KiCad/LV10_S3.kicad_pcb). Số linh kiện tính theo mã tham chiếu duy nhất có mô hình. Lỗ gá và điểm đo không có khối 3D riêng vẫn nằm trên hình học của bo. U6 là module hàn trực tiếp. Dùng kích thước linh kiện thực để kiểm tra lắp ráp.

[nets.py](nets.py) đọc tọa độ, lớp, bề rộng đường, hình dạng và góc pad, lỗ khoan, liên kết chân và via từ pcbnew của KiCad 10. Dữ liệu bỏ qua pad không gán tín hiệu và các chân đánh dấu unconnected. Mặt phẳng vẽ theo cao độ thật của từng lớp đồng trong GLB. Viền tối quanh đường tô giúp đọc rõ, không phải khoảng cách cách điện.

## Dựng lại trình xem

Giữ hai thư mục `PCB-3D` và `LV10_S3` cạnh nhau, gồm cả [mô hình PS1](../LV10_S3/01_KiCad/Envelopes/PS1.step). Cần Node.js 22 trở lên, KiCad 10 với thư viện mô hình 3D và Python có pcbnew. Nếu cần, đặt `KICAD_CLI` và `KICAD_PYTHON` theo đường dẫn cài đặt. Chạy từ thư mục gốc của dự án.

```powershell
npm.cmd ci --prefix PCB-3D
npm.cmd run build --prefix PCB-3D
npm.cmd test --prefix PCB-3D
```

- Lệnh dựng tạo `LV10_S3/07_3D/PCB-3D.html` và dùng lại dữ liệu trong `PCB-3D/build` khi mã SHA-256 của PCB khớp. Nếu chỉ thay mô hình STEP, chạy `npm.cmd run refresh --prefix PCB-3D` để xuất lại.
- Lệnh kiểm thử kiểm tra hình học và các thao tác ngoại tuyến bằng Chrome. Đặt biến môi trường `BROWSER` thành `msedge` để dùng Edge.
- Khi thay đổi PCB hoặc vỏ, [dựng lại trang xem cả cụm](../LV10_S3/Web-3D.md) sau khi cập nhật mô hình và dây.
- Trình xem dùng Three.js theo giấy phép MIT và Inter theo SIL Open Font License. Thông báo giấy phép nằm trong tệp HTML.

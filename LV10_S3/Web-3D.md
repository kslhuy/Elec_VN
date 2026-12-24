# Chia sẻ mô hình LV10 S3

**[Mở trình xem trực tuyến](https://lv10-s3-explorer.huyq1471.chatgpt.site/)** · [Xem ngoại tuyến](07_3D/May-3D.html) · [Thử mặt điều khiển riêng](Thu-may.html)

Trang trực tuyến đã được đặt công khai. Người có liên kết có thể xem và lưu dữ liệu mà trình duyệt nhận được, bao gồm bề mặt 3D, tên linh kiện và dữ liệu đường mạch. Các tệp KiCad, STEP, Gerber, BOM và firmware nằm riêng trong dự án.

## Gửi một góc nhìn

1. Mở trang trực tuyến. Kéo để xoay, cuộn hoặc chụm hai ngón để thay đổi độ phóng đại. Chọn một mặt trên khối định hướng để nhìn thẳng.
2. Chọn chế độ, bật hoặc tắt từng cụm bằng biểu tượng con mắt. Dùng **Vỏ trong** để nhìn xuyên tấm vỏ. Trên điện thoại, chạm biểu tượng các lớp ở góc trên trái để mở bảng.
3. Nhấn **/** hoặc chọn ô tìm kiếm. Nhập U6 để tìm ESP32-S3 hoặc OUT_HI để xem tín hiệu. Chọn tên chân để chuyển từ linh kiện sang đường đồng. Chọn tên linh kiện trong danh sách chân để quay lại.
4. Nhấn **Chia sẻ**, chọn **Sao chép liên kết** rồi gửi liên kết đầy đủ, bao gồm phần sau dấu #. Trình xem lưu trạng thái trong liên kết tại thời điểm sao chép. Sau khi đổi góc nhìn, sao chép lại để gửi trạng thái mới.

| Nội dung muốn gửi | Đường dẫn ngắn |
|---|---|
| Máy đã đóng nắp | [Nguyên máy](https://lv10-s3-explorer.huyq1471.chatgpt.site/#whole) |
| Bo ở vị trí lắp trong khay | [Mở nắp](https://lv10-s3-explorer.huyq1471.chatgpt.site/#open) |
| Nắp, PCB, mặt điều khiển và khay | [Tách cụm](https://lv10-s3-explorer.huyq1471.chatgpt.site/#apart) |
| PCB riêng, có thể chọn từng lớp đồng | [Bo mạch](https://lv10-s3-explorer.huyq1471.chatgpt.site/#board) |
| Module ESP32-S3 | [U6](https://lv10-s3-explorer.huyq1471.chatgpt.site/#part=U6) |
| Bó dây và danh sách từng chân | [Dây kết nối](https://lv10-s3-explorer.huyq1471.chatgpt.site/#wires) |
| Từ cầu đấu J7 đến cọc đỏ | [J7.1 → HI](https://lv10-s3-explorer.huyq1471.chatgpt.site/#wire=J7.1) |
| Tín hiệu đầu ra | [OUT_HI](https://lv10-s3-explorer.huyq1471.chatgpt.site/#net=OUT_HI) |

## Xem đường đi của dây

Chọn **Dây kết nối** để xem máy mở nắp. Chọn J1, J4, J6, J7 hoặc J8 rồi bấm vào một dòng để phóng gần cả hai đầu. Có thể chạm thẳng vào sợi dây trong mô hình hoặc tìm theo số chân như J4.7. Chọn **Tô mạch** để xem tín hiệu trên PCB. Bấm nút con mắt cạnh **Dây kết nối** để xem phần bo bị khuất.

Đặt **Tách cụm** về 0% để xem đường đi khi lắp. Khi tách cụm, dây giãn theo mô hình để chỉ rõ kết nối. Chiều dài ghi trên màn hình luôn là chiều dài đoạn tự do ở 0%. Xem [bảng dây](02_Ho_so/Day-noi.csv) và [quy ước mô hình](Co-khi.md#bộ-dây-trong-máy) trước khi làm dây.

Dùng trình duyệt hỗ trợ WebGL 2 và giải nén gzip. Thanh tách cụm thay đổi khoảng cách để quan sát. Màn hình là hình minh họa. Màu dây và các chân phía vỏ mang tính minh họa. Một số linh kiện dùng kích thước bao. Các vùng đồng đổ xem theo lớp. Độ dài đường tô tính trên đường tâm của các đoạn đi dây.

## Đưa lên máy chủ của bạn

Trang chỉ gồm một tệp HTML có sẵn mã hiển thị, phông chữ và dữ liệu mô hình. Có thể dùng trực tiếp bản đã đăng trên Sites. Nếu muốn tự lưu trữ, dùng gói **LV10_S3_Web.zip** ở thư mục gốc, trong đó chỉ có **index.html**. Giữ kín gói kỹ thuật đầy đủ khi chỉ muốn chia sẻ bản xem.

- Với hosting tĩnh có sẵn, giải nén và chép index.html vào thư mục web riêng. Dùng HTTPS để nút sao chép hoạt động ổn định.
- Với [Cloudflare Pages Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/), vào Workers & Pages, chọn Create application, Get started, Drag and drop your files. Đặt tên dự án, thả gói web và chọn Deploy site. Kiểm tra link được cấp bằng cửa sổ riêng tư.
- Nếu chỉ cần gửi ngoại tuyến, có thể gửi riêng May-3D.html, không kèm thư mục dự án. Nút chia sẻ góc nhìn được dùng trên trang trực tuyến.

## Tạo lại bản web sau khi sửa thiết kế

Sau khi cập nhật PCB, xuất lại STEP và chạy [quy trình dựng vỏ](Co-khi.md) để cập nhật Lap-rap-3D.html. Chạy các lệnh sau từ thư mục chứa LV10_S3 và PCB-3D. Nếu đã có đúng hai trình xem thành phần, có thể bỏ qua lệnh dựng lại PCB. Cài phụ thuộc trong PCB-3D bằng npm ci khi cần.

```powershell
node PCB-3D/build.mjs
node PCB-3D/wiring.mjs
node LV10_S3/07_3D/Case/viewer.mjs
node PCB-3D/fusion.mjs
node PCB-3D/fusion-test.mjs
py -3.11 LV10_S3/scripts/web_zip.py
```

Lệnh dựng tạo May-3D.html và bản giống hệt tại sites/lv10-explorer/dist/index.html. Kiểm thử dùng Chrome và dữ liệu cục bộ. Khi thay kích thước hoặc vị trí bo, cập nhật cả tọa độ trong fusion-scene.js. Các lệnh trên chỉ tạo tệp trên máy. Để thay đổi trang đang chia sẻ, triển khai bản web mới lên đúng dự án lưu trữ.

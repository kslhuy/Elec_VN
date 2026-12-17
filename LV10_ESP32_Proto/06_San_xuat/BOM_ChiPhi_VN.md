# LV10 v1.1 · Vật tư cho một bo

[BOM](BOM.csv) gồm 103 vị trí trên CPL, trong đó có 84 SMD và 19 xuyên lỗ. Ngoài ra có một DevKit, một OLED nối dây và PCB. Bốn lỗ gá và năm test pad nằm trên PCB. Chọn bản lắp PS1 trong danh sách mặc định. Nếu dùng nguồn đối xứng ngoài qua J2, bỏ PS1.

**Tạm tính phần có đơn giá là 405.300 đ.** Giá tham khảo lấy từ hồ sơ cũ cho các dòng cùng chủng loại, chưa có báo giá mới. Các ô trống chưa được tính vào số trên. Cần báo giá cho C1, C2, C3, C4, C9, C15, C27, C28, D4, D7, D8, F1, F2, R28, R30, R29, R31, U3, U4, U5. Chưa tính công lắp, phí vận chuyển, nguồn bàn và hiệu chuẩn.

Cột Footprint dùng tên thư viện KiCad. Các trường có dấu phẩy được đặt trong ngoặc kép. [CPL](LV10_ESP32_Proto_CPL.csv) dùng gốc góc trên trái, Y âm xuống dưới, mọi linh kiện ở mặt trên. Đây là tọa độ neo footprint của KiCad. Với lắp máy cần xác nhận tâm gắp, góc xoay, mã hàng và hướng chân 1 theo thư viện của xưởng, đặc biệt đầu nối và linh kiện THT.

U4 và U5 cùng vỏ nhưng chân khác nhau. Xác nhận đúng nhà sản xuất, biến thể và dung sai trước khi mua. Dùng đúng module hai đầu ra và đúng relay đã ghi. Xem [hướng dẫn](../02_Ho_so/HuongDan_LV10_ESP32_Proto.md).

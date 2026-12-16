# Kiểm tra lại hồ sơ Rev B

Giải nén cả thư mục rồi dùng KiCad 10 mở `01_KiCad/LV10_B.kicad_pro`. Tệp bản vẽ và PCB đã có sẵn. **Chỉ chạy các chương trình tái tạo trên bản sao** vì chúng có thể ghi đè bản vẽ, mã biên dịch, mô phỏng và báo cáo. Tách các số đo thật theo số máy.

## Kiểm tra độc lập

1. Từ thư mục LV10_RevB, dùng Python 3 chạy `python -B 08_Source/verify.py`. Chương trình đọc báo cáo KiCad đã xuất và đối chiếu chân, vị trí, lớp, lỗ, chương trình và dữ liệu mô phỏng. Nó tạo lại bảng BOM đề xuất, nguồn tra mã, bảng chân, tọa độ theo kiểu lắp, ZIP Gerber và Verification.txt. Các vị trí kiểm tra lấy từ parts.py và pads.txt. Tệp kiểm tra chỉ đối chiếu dữ liệu, không thay KiCad chạy ERC hoặc DRC.
2. Nếu thay đổi bản vẽ, xuất mới bằng `pwsh -File 08_Source/export.ps1` trên Windows có KiCad 10.0 với thư viện footprint và mô hình 3D đầy đủ. Xem báo cáo ERC, Parity và As_saved. Chạy lại verify.py. Các báo cáo có danh sách các phép kiểm tra mà cấu hình dự án bỏ qua. Kết quả không có vi phạm chỉ áp dụng cho quy tắc hiện hành.
3. Muốn kiểm tra khối bao, dùng `kicad-cli pcb export glb --subst-models -o check.glb 01_KiCad/LV10_B.kicad_pcb` rồi `python -B 08_Source/check3d.py check.glb` với NumPy và SciPy. Tệp STEP được kiểm tra riêng về vị trí và góc xoay. Xem lại đầu cắm, chiều cao thực, vùng thao tác và vỏ khi duyệt mẫu.
4. Tạo lại trang hướng dẫn từ ảnh mặt trên bằng `python -B 08_Source/guide.py`.

## Biên dịch và mô phỏng

Chạy trong PowerShell 7 từ LV10_RevB, cần Python x64, GCC máy tính, GNU Arm Embedded, STM32CubeF4 V1.28.3 có CMSIS và KiCad 10.0 x64 có ngspice. Có thể truyền đường dẫn gói CubeF4 bằng tham số -Cube cho build.ps1. Bộ biên dịch ARM dùng thư viện cục bộ, không đóng gói lại CMSIS.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
./04_Firmware/build.ps1
$test = Join-Path $env:TEMP 'LV10B_test_host.exe'
gcc -std=c11 -O2 -Wall -Wextra -Werror 04_Firmware/test_host.c -lm -o $test
& $test 2> ./05_Kiem_tra/Host_test.txt | Set-Content -Encoding ascii ./05_Kiem_tra/Wave.csv
python -B 03_Mo_phong/run.py
python -B 03_Mo_phong/power_budget.py
python -B 08_Source/verify.py
```

Mô phỏng ngspice nạp mô hình từ KiCad. Có thể đặt KICAD_ROOT nếu cài ngoài vị trí mặc định. Kiểm thử trên máy tính dùng chung thuật toán tạo sóng, thao tác phím và trạng thái điều khiển với firmware. Nó không mô phỏng ngoại vi STM32, thời gian thực, giao tiếp điện, hồi tiếp vật lý hay độ chính xác của thiết bị.

## Mã tạo thiết kế ban đầu

parts.py kế thừa khối tạo tín hiệu Rev A rồi thay giắc, bộ nguồn và phần điều khiển cho Rev B. project.py và sch.py tạo dự án và sơ đồ. board.py sử dụng Python đi kèm KiCad 10 và thư viện pcbnew trên Windows. Tham số `route` nạp đường đồng đã lưu trong routes.txt. Nếu bỏ tham số này, chỉ tạo vị trí linh kiện và dữ liệu pad. Không chạy trên bản chính.

route.cpp là mã đi dây theo lưới cho bố cục này, dùng thư mục làm việc là thư mục cha của LV10_RevB, đọc work/B/pads.txt và ghi work/B/routes.txt. Chỉ dùng `board.py route new-routes` trên bản sao nếu muốn thử bảng đường mới. Khi thay đổi hình học, cần cập nhật cả bảng tọa độ tham chiếu, so sánh hai bản và chạy lại tất cả kiểm tra. Không dùng lại Gerber cũ cho PCB mới.

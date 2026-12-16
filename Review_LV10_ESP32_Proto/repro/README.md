# Kiểm tra lại LV10 ESP32 Proto

Mở PowerShell ở thư mục chứa cả `LV10_ESP32_Proto` và `Review_LV10_ESP32_Proto`. Các phép thử chạy trên máy tính, không điều khiển bo. Dùng thư mục tạm mới để tránh đè kết quả đã có.

```powershell
$src = 'LV10_ESP32_Proto'
$r = 'Review_LV10_ESP32_Proto\repro'
$work = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
$kc = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
$kp = 'C:\Program Files\KiCad\10.0\bin\python.exe'
```

## Hai lỗi điều khiển

`check_main.cpp` nạp trực tiếp `main.cpp` của dự án. Header trong `stubs` thay phần cứng Arduino. `tm` chỉ tăng ở `delay(ms)`. Test ghi lại lệnh SPI, GPIO và điện áp suy từ thang hiện tại, bỏ qua thời gian cơ học, lọc analog và ISR. Chỉ dùng lời gọi này trên máy tính.

```powershell
g++ -std=c++17 -O2 -Wall -Wextra -DARDUINO=10800 "-I$r\stubs" "-I$src\04_Firmware\include" "$r\check_main.cpp" -o "$work\check_main.exe"
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
& "$work\check_main.exe"
& "$work\check_main.exe" stuck
```

Sau khi sửa, kịch bản đầu phải không có lệnh bật K3 khi mức cũ còn ở 5 V. Kịch bản sau phải giữ DAC ở mức zero, khóa K3, báo lỗi thật khi không xác nhận mở. Đầu vào mô phỏng có thể cần cập nhật nếu giao diện firmware thay đổi.

## Kiểm tra vùng đồng trên bản sao

```powershell
Copy-Item -Path "$src\01_KiCad\*" -Destination $work
$board = "$work\LV10_ESP32_Proto.kicad_pcb"
& $kc pcb drc $board --schematic-parity --severity-all --all-track-errors -o "$work\as_saved.rpt"
& $kc pcb drc $board --schematic-parity --refill-zones --save-board -o "$work\filled.rpt"
& $kc pcb drc $board --schematic-parity -o "$work\reopen.rpt"
& $kp "$r\geometry.py" $board $work.FullName
```

`geometry.py` dùng pcbnew của KiCad 10 để lấy hình học đồng thực trên mặt trên, so với bán kính lỗ via. Không đếm cả vành đồng của via là lỗ. Khoảng cách trong `distances.csv` đo giữa tâm hai pad. `nets_pcb.csv` cộng từng segment của net, kể cả nhánh và các đoạn trùng. Mã dùng các ký hiệu linh kiện v1.0.

## Thử độ nhạy ngspice

```powershell
Copy-Item -LiteralPath "$src\03_Mo_phong\run_sim.py","$r\bias_check.py" -Destination $work
python "$work\bias_check.py"
```

Dùng Python 64 bit có thể nạp ngspice của KiCad 10 theo cấu hình dự án. Mỗi dòng thử độc lập. `I_in_each_nA` dương mô phỏng dòng hút từ từng đầu vào về mass. `U3A_Vos_uV` dùng dấu của nguồn Vos trong mô hình của dự án. Cột delta lấy mốc ở chính mã DAC đó với bias và Vos bằng 0. Kết quả nằm trong thư mục tạm vừa tạo.

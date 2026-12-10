# Gói Windows x64 sau cập nhật Job và hồ sơ số đo

[Container-Lab-MVP-Windows-x64.zip](../../../release/Container-Lab-MVP-Windows-x64.zip) có SHA-256 `9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85`, 14.711.652 byte và 660 mục. Gói gồm ứng dụng, trình chọn hồ sơ số đo và runtime đã kiểm ở lần trước. Bản giải nén sạch chưa có snapshot người dùng. Cách mở, dừng, lưu Job và sao lưu dữ liệu nằm trong [hướng dẫn đi kèm](../../../release/DOC-TRUOC-KHI-MO.md).

```powershell
$packingPython = 'C:/Users/DELL/AppData/Roaming/uv/python/cpython-3.13.12-windows-x86_64-none/python.exe'
& $packingPython -I -B scripts/package_windows.py
& $packingPython -I -B scripts/package_windows.py --output .cvf/runtime/windows-packaging/successor-rebuild.zip
Get-FileHash -Algorithm SHA256 release/Container-Lab-MVP-Windows-x64.zip,.cvf/runtime/windows-packaging/successor-rebuild.zip
& $packingPython -I -B docs/reviews/measurement-atomic-cargo/check_portable.py
```

- Khởi động từ đường dẫn Unicode với `PATH=C:\WINDOWS\System32`. Luồng thử giới hạn socket Python vào loopback, chặn canary trước khi kết nối, và dùng native solver để xác thực Job mẫu lẫn Job có hồ sơ số đo. Trình chọn dùng ba quan sát của cùng một carton synthetic để tạo BODY `[472,310,262]` mm và ghi đúng một mẫu vật lý.
- Hai server Windows trong cùng bản giải nén cùng commit từ một bộ ID, revision và mã băm. Một yêu cầu trả `200`, yêu cầu kia trả `409`. Snapshot có cùng ID và revision nhưng nội dung khác trả `IMPORT_REVISION_CONFLICT` và giữ nguyên Job hiện hành. Bản Job trước đó và Plan cũ giữ nguyên bytes. Sau `Ctrl+C` và khởi động lại, Job hiện hành vẫn mở được với cùng nội dung.
- Wheel bị sửa trả mã thoát `1` và không mở server. Smoke chạy trên cùng Windows 11 AMD64 build 26300. Hook thử nghiệm chỉ giới hạn socket ở lớp Python. Chưa thử ngắt mạng toàn hệ điều hành, Windows Sandbox hay Windows thứ hai. [Bằng chứng chi tiết](portable-results.json)

Mỗi thư mục cài đặt có một Job hiện hành. Khoá file cho phép các tiến trình của cùng bản cài đặt dùng chung `app/local-runs/inputs/active.json`. Phiên bản Job đóng băng có tên theo mã băm nội dung và không bị ghi đè khi lưu revision mới. Dữ liệu từ file tải lên hoặc form mới được chuẩn bị trước khi ghi. Phiên sửa cũ phải mở bản đang dùng để xem lại trước khi lưu tiếp.

Bản ZIP của đợt trước có mã `80861800b7f354a7a70528a46c672ef77edad55470a63a860e8709236a41eb3b` được giữ tại `.cvf/runtime/windows-packaging/xlsx-offline-80861800.zip` cùng [bằng chứng đợt trước](../windows-offline/packaging.md).

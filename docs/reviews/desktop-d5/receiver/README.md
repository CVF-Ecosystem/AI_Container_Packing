# Kiểm hồ sơ trên máy nhận

Dành cho nhóm phát triển. Mẫu chứa một lô hàng giả lập và ba kết quả tính sẵn. So sánh với số liệu đã ghi trên máy gửi trước khi chuyển. Bài kiểm chỉ đọc hồ sơ và xuất Excel, không chạy bộ giải.

1. Chép bộ cài D5 và toàn bộ thư mục này đến một máy Windows x64 sạch đã ngắt mạng. Lưu bằng chứng nhận diện máy thử, trạng thái ngắt mạng và mã SHA-256 của bộ cài. Cài dưới tài khoản thử rồi mở **Container Lab Desktop** từ Start.
2. Nhập tệp `example.cllot` qua chức năng nhận lô. Mở lô vừa nhận, xem lịch sử, chọn một lần tính và xuất Excel. Ghi lại ảnh màn hình cùng tệp Excel thu được.
3. Để đối chiếu cả ba phiên bản tự động, mở Windows PowerShell trong bản sao thư mục này. Chạy các dòng dưới đây. Công cụ dùng Python đi cùng bản cài và tự tạo một thư viện kiểm thử riêng trong thư mục hiện tại.

```powershell
$link = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
$app = Split-Path ((New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath)
& (Join-Path $app 'runtime/python/python.exe') -E -s -B .\verify_received.py $app
```

4. Lưu kết quả đối chiếu, bản Excel, ảnh màn hình và thông tin môi trường cùng nhau. Người kiểm độc lập đối chiếu hồ sơ này trước khi xác nhận chuyển máy thành công.

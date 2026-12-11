# Kiểm bản 1.0.0-rc.1 trên máy Windows thứ hai

Dành cho nhóm phát triển. Gói dùng dữ liệu mẫu và PowerShell có sẵn trong Windows. Phần đối chiếu chạy bằng Python đi kèm ứng dụng. Cần lưu bằng chứng từ hai bản cài Windows x64 riêng biệt. Chọn một máy hoặc máy ảo sạch, tài khoản thường, chưa có công cụ phát triển và đã ngắt mạng. Giữ lại một ảnh chụp trạng thái máy ảo sạch hoặc chuẩn bị một tài khoản thử sạch thứ hai để có thể chạy cả cài mới và nâng cấp.

1. Giải nén toàn bộ gói vào một thư mục có quyền ghi. Mở Windows PowerShell tại đó. Kiểm tra `identity.json` và SHA-256 của hai bộ cài bằng `Get-FileHash *.exe -Algorithm SHA256`. Đối chiếu thông tin Windows và xác nhận đã tháo cáp mạng hoặc ngắt kết nối mạng của máy ảo. Giữ máy ngắt mạng suốt bài kiểm.
2. Trên tài khoản sạch, chạy `powershell -ExecutionPolicy Bypass -File .\replay.ps1 -Mode Fresh`. Kết quả nằm trong thư mục `results-*` được in trên màn hình. `host-before.json` và `host-after.json` ghi lại tình trạng máy trước và sau. Nếu bài kiểm dừng từ đầu, lưu hồ sơ và sửa điều kiện môi trường trước khi chạy tiếp.
3. Lặp lại trên trạng thái sạch đã chuẩn bị với `powershell -ExecutionPolicy Bypass -File .\replay.ps1 -Mode Upgrade`. Chương trình cài đúng D5, nhập mẫu rồi nâng cấp lên D6. Đối chiếu `d5-seed.json` với `d6-upgrade.json`. Bản chụp các bảng lô, phiên bản và lần chạy phải trùng khớp. Các tệp `before-historical-*` và `after-historical-*` phải giữ đúng ba lần tính, phiên bản, UID, tọa độ và tải theo `expected.json`.
4. Trong mỗi cách cài, lấy `synthetic_library_id` từ `replay.json` và đặt `$env:CONTAINER_LAB_TEST_LIBRARY_ID = '<synthetic_library_id>'` trong PowerShell đang dùng. Mở bản cài từ lối tắt Start bằng lệnh dưới đây. Đây là thư viện chỉ chứa dữ liệu mẫu của lần kiểm.

   ```powershell
   $start = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
   $exe = (New-Object -ComObject WScript.Shell).CreateShortcut($start).TargetPath
   Start-Process -FilePath $exe
   ```

5. Chọn lô nhận từ `example.cllot`, mở lịch sử và xuất lần tính phiên bản 3 ra Excel. So với `expected.json` và bản tự động xuất trong bước 2 hoặc 3. Ghi ảnh phiên bản ứng dụng và màn hình kết quả. Đóng ứng dụng rồi mở lại từ cùng PowerShell, chọn đúng lần tính đã xuất và kiểm lại mã lần chạy cùng UID. Mở **Trợ giúp và phiên bản**, mở hướng dẫn đi kèm rồi lưu bản chẩn đoán sau một thao tác có lỗi, ví dụ nhập `truncated.clbackup` qua **Phục hồi thư viện**. Giữ bản chẩn đoán và ảnh quan sát cùng bộ kết quả.
6. Tạo một lô mới trong cửa sổ ứng dụng. Chọn container 20DC, chế độ **Xếp một phần** và tải 20 kg. Nhập `cargo.csv`, rồi đánh dấu **Bắt buộc** ở dòng `000601` và để trống ô đó ở dòng `000602`. Lưu, tính, kiểm UID bắt buộc `CT-001-001` và một trong hai UID `CT-002-001`, `CT-002-002` nằm trong phương án. Tổng tải đã xếp phải là 20 kg. Xuất Excel, mở lại lần tính đã lưu và đối chiếu UID cùng tọa độ ở từng dòng với kết quả trên màn hình. Giảm tải còn 5 kg và tính lần mới. Lần mới phải cho biết chưa có phương án được kiểm tra, UID bắt buộc không hiện là đã xếp, và ứng dụng từ chối xuất Excel cho lần đó. Lần trước vẫn phải mở và xuất được.
7. Trong ứng dụng, sao lưu toàn bộ thư viện mẫu. Đóng ứng dụng, đặt `$env:CONTAINER_LAB_TEST_LIBRARY_ID = [Guid]::NewGuid().ToString('N')`, mở lại theo bước 4 và khôi phục vào thư viện trống. Mở lại kết quả mẫu và xuất Excel để so UID, phiên bản và tọa độ. Thử khôi phục tệp cắt ngắn trong thư mục kết quả, rồi xác nhận lô và lần tính còn nguyên. Ghi rõ sai lệch, lỗi hoặc bước chưa chạy. Sau khi gom hồ sơ, đóng ứng dụng và bỏ biến phiên thử khỏi PowerShell bằng `Remove-Item Env:CONTAINER_LAB_TEST_LIBRARY_ID`.

Người kiểm độc lập lưu môi trường, mã băm, kết quả tự động, ảnh thao tác, Excel và các lỗi còn mở. Dừng xác nhận nếu mất dữ liệu, mở sai phiên bản hoặc hiển thị sai kiện bắt buộc. Người phụ trách dự án cùng người kiểm độc lập quyết định dựa trên kết quả đã quan sát.

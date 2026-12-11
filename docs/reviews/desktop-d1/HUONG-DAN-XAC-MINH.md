# Kiểm bản cài Container Lab Desktop D1 trên Windows tách mạng

**Dành cho nhóm phát triển và người kiểm độc lập.** Bài kiểm dùng lô mẫu năm kiện, tổng 54 kg, rồi đóng và mở lại đúng lô đó. Bản cài được kiểm có SHA-256 `90a53846ab27f6dcc4cfb7ed175ce283b5c5325f747d3b5ae63aaaf6c4b9a5e7`.

1. Chuẩn bị máy Windows x64 thử nghiệm hoặc máy ảo Windows x64 đã tách khỏi mạng. Với máy ảo, lưu ảnh phần cấu hình cho thấy máy ảo không được cấp kết nối mạng. Với máy riêng, ghi cách máy đã được tách mạng và bằng chứng tại chỗ. Giữ máy thử tách mạng suốt lượt kiểm. Giữ kết nối của máy chủ máy ảo như hiện tại.
2. Giải nén gói vào thư mục cục bộ có quyền ghi của tài khoản thử. Đăng nhập trực tiếp bằng tài khoản Windows tiêu chuẩn chưa từng cài D1, để màn hình mở và thanh tác vụ hiện. Đóng các ứng dụng khác. Dùng Windows PowerShell 5.1 x64 với quyền thông thường và chuyển đến thư mục đã giải nén.
3. Chạy lệnh sau. Thay phần trong dấu nháy bằng mô tả ngắn về cách máy thử đã được tách mạng.

   ```powershell
   powershell.exe -NoProfile -File .\verify-isolated-windows.ps1 -IsolationDescription 'Máy ảo thử nghiệm không có card mạng, đã lưu ảnh cấu hình'
   ```

4. Ghi lại dòng cuối và giữ thư mục `evidence-*` sinh ra cạnh bộ cài. `BLOCKED_PREFLIGHT` cho biết chưa chạy bộ cài. `FAILED_OR_INCONCLUSIVE` cần nhóm phát triển xem nội dung `result.json` và tệp lỗi trong thư mục bằng chứng. `EVIDENCE_READY_FOR_REVIEW` cho biết đã thu được hồ sơ để người kiểm độc lập đối chiếu cấu hình tách mạng, quyền tài khoản, ảnh nút ở thanh tác vụ, ảnh mở lại lô, kết quả 5/5 và 54 kg và tình trạng tiến trình sau khi thoát.
5. Giữ thư mục bằng chứng và ảnh cấu hình tách mạng cho người kiểm độc lập. Sau lượt chạy thành công, ứng dụng và lô mẫu còn trong `%LOCALAPPDATA%\ContainerLabDesktop-D1`, lối mở còn trong thư mục Start của tài khoản, và thư mục `evidence-*` còn trong thư mục đã giải nén. Hồ sơ có tên tài khoản thử, mã nhận dạng Windows và đường dẫn bên trong máy thử.

# Kiểm tra độc lập bản Desktop D1

Bản cài Windows x64 được kiểm có SHA-256 `90a53846ab27f6dcc4cfb7ed175ce283b5c5325f747d3b5ae63aaaf6c4b9a5e7`. Chấp nhận các kết quả hữu hạn D01–D03 và hồ sơ D06. D04 và D05 còn mở, vì vậy D1 chưa hoàn tất. Báo cáo này chỉ áp dụng cho bản cài và dữ liệu mẫu nêu dưới đây. [Tiêu chí](../../specs/desktop-d1-criteria.md) · [Bản cài](../../../release/desktop/Container-Lab-Windows-x64-Setup.exe)

| Tiêu chí | Bằng chứng và kết luận |
| --- | --- |
| D01 | Bản cài mở cửa sổ WPF từ đúng lối mở trong thư mục Start. Bài kiểm giao diện tạo và chọn lô tiếng Việt. Ảnh cho thấy cửa sổ và kết quả đã mở lại. Người kiểm riêng cũng mở đúng tệp `.lnk` và xác nhận tiến trình có cửa sổ mang tiêu đề Container Lab. Điểm chạy chính dùng `winexe`; chuỗi gọi bộ giải dùng luồng chuẩn được chuyển hướng và cờ ẩn cửa sổ. |
| D02 | Lô mẫu cho đúng năm mã kiện, tổng 54 kg theo trọng lượng `3 × 10 + 2 × 12`, khớp kết quả hiển thị. Nhật ký native có thời gian dương và chứng thư chứa đúng năm kiện. Người kiểm tính lại cả 11 phép kiểm bắt buộc từ Job và Plan lưu, tất cả đạt. Gửi một yêu cầu không hợp lệ trực tiếp đến bộ chuyển tiếp đi kèm nhận `ERROR` và không có phương án. Mã hiển thị của lần tính mới ẩn kết quả cũ trước khi gọi bộ giải và giữ dữ liệu cũ khi lỗi. |
| D03 | Bài kiểm giao diện đóng ứng dụng, mở lại cùng lô và thấy đúng 5/5, 54 kg. Khi đóng ứng dụng giữa lượt tính lại, tệp lô giữ nguyên SHA-256 `a4f25a6a76aa2b223482a78b52a8507e6087305dd3046bf0bba52ac3b6907d2d`. Người kiểm tính lại mã băm từng byte, đối chiếu tên lô, Run và Plan, và xác nhận tiến trình con đã quan sát không còn. |
| D04 | Cài và chạy trên Windows x64 build 26300, mức quyền Medium, không nâng quyền, bằng tài khoản thuộc nhóm quản trị nhưng nhóm đó bị lọc trong phiên này. Bản cài khai báo `asInvoker`; lối mở trỏ đúng tệp trong vùng riêng của tài khoản. Chưa kiểm bằng một tài khoản tiêu chuẩn độc lập và ảnh người kiểm xem chưa ghi thanh tác vụ. Tiêu chí vẫn mở. |
| D05 | Bản cài dùng dữ liệu và bộ giải đi kèm máy, không cần tải phụ thuộc. Máy kiểm vẫn có kết nối và chưa quan sát một lượt hoàn chỉnh trong Windows ngắt mạng. Tiêu chí vẫn mở. |
| D06 | Người kiểm mở phần ZIP nhúng trong chính tệp cài, đối chiếu 658 tệp với bản cài trên đĩa, đối chiếu từng thành phần kế thừa với ZIP gốc và cả sáu mã băm nguồn của bản dựng. Người kiểm xem ảnh cuối và giữ bằng chứng của lượt kiểm bộ giải và lô. Hai phần còn mở cần môi trường Windows phù hợp do nhóm phát triển phụ trách. |

[Kết quả kiểm độc lập](independent-results.json) · [Bài kiểm giao diện và tiến trình](desktop-flow.json) · [Ảnh mở lại lô](desktop-result.png) · [Phạm vi đã duyệt](admission/independent-review.md)

Thiết bị chụp tương tác của người kiểm không kết nối được đường dẫn Windows của công cụ sau khi thử lại. Người kiểm đối chiếu bằng chứng giao diện do nhóm chạy và tự kiểm dữ liệu, bộ cài, bộ giải, lối mở và trạng thái tiến trình. Bản cài dành cho chạy thử kỹ thuật tại chỗ. Mốc D2–D6, máy thứ hai và thử nghiệm ngoài kho vẫn mở.

Các tệp kiểm ở ngoài thư mục dự án thuộc `%LOCALAPPDATA%\ContainerLabDesktop-D1\app`, `%LOCALAPPDATA%\ContainerLabDesktop-D1\data` và lối mở `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Container Lab Desktop D1.lnk`. Tại thời điểm kiểm, bản cài, hai lô mẫu và lối mở còn trên máy, không thấy thư mục cài dở `.setup-*` hay tiến trình D1 chạy. Người kiểm không tạo tệp tạm riêng ngoài thư mục dự án.

Ký xác nhận /s/ người kiểm độc lập Desktop D1, ngày 11/12/2026.

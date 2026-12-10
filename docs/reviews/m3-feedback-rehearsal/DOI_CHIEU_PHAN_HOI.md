# Diễn tập phản hồi và tính lại phương án

Ca DataMock dùng một 20DC với tải khai báo **34 kg**. Danh sách gồm một kiện bắt buộc 14 kg và ba kiện tùy chọn 10 kg mỗi kiện. Phương án xếp một phần phải giữ kiện bắt buộc `CT-001-001`. [Job đầu vào](evidence/job-input.json)

| Điểm đối chiếu | Lần đầu | Sau khi áp dụng nhận xét |
|---|---|---|
| Chiều rộng kiện bắt buộc | 300 mm | 310 mm |
| Phiên bản Job | 2 | 3 |
| Đã xếp và còn ngoài | 3/4, còn `CT-002-003` | 3/4, còn `CT-002-003` |
| Tải đã xếp | 34 kg | 34 kg |
| Phép kiểm bắt buộc | 11/11 | 11/11 |
| Lượt tìm được chọn | Lượt gốc | Lượt bổ sung vì lượt gốc trả rỗng |

Tệp phản hồi được ghi và mở lại trong Excel, gắn đúng mã kiện và mã lần chạy của lượt đầu. Kích thước mới được nhập vào biểu mẫu để tạo phiên bản Job tiếp theo. Hai bản JSON mở lại trùng từng byte sau khi khởi động lại. Tọa độ và toàn bộ mã kiện khớp giữa JSON, CSV và Excel trong mỗi lần. [Excel phản hồi](evidence/feedback.xlsx) · [Excel trước](evidence/before.xlsx) · [Excel sau](evidence/after.xlsx)

Bộ giải thử thêm tối đa một lượt với ưu tiên kiện bắt buộc khi lượt gốc chưa tìm được phương án hợp lệ, còn thời gian và chưa dùng lượt tìm bổ sung hiện có. Cả hai lượt dùng chung ngân sách tìm kiếm. Ở ca đối chứng 3 kg, gói này giữ nguyên phương án 3/4 kiện của lượt gốc. [Kết quả đóng gói và các phép đối chiếu](../required-candidate-repair/convergence-direct-results.json)

Phạm vi thử là bản Windows có SHA-256 `98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf`. Các phép đo và nhận xét trong ca này là DataMock. [Bằng chứng chạy Edge và Excel](evidence/results.json)

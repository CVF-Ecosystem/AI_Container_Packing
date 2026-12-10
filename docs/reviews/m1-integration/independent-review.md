# Review độc lập luồng đóng một container

**Chấp nhận I01–I06 cho phạm vi tích hợp cục bộ đã duyệt.** Review dựa trên [gói triển khai](../../work_orders/m1-local-integration.md), [tiêu chí nghiệm thu](../../specs/m1-integration-criteria.md) và [kết quả giao diện Edge](results.json). Hai kích thước màn hình chạy hai lần giải mới trên Windows, với Run ID khác nhau và khác lần thử solver trước đó.

| Tiêu chí | Kết quả độc lập |
| --- | --- |
| I01 | Đạt. Xác minh hai Run mới dùng artifact PackingSolver 0.1.1373 đã duyệt. Job đổi kích thước, kiểu số không canonical hoặc khóa JSON trùng bị chặn. Chạy worker bằng Python sai môi trường trả lỗi rõ. |
| I02 | Đạt. Đọc certificate xác nhận một bin và năm vị trí. Tính lại tư thế `XYZ`, biên và khe hở, khối lượng và phần đỡ từ Job và Plan. Hai kiện phía trên A-002 và B-001 lần lượt nằm trên A-001 và A-003. Tải đè tương ứng là 10 kg và 12 kg, dưới giới hạn 40 kg của từng kiện đỡ. Bản xuất giữ certificate, tùy chọn và dữ liệu S02 theo UID. |
| I03 | Đạt. Mỗi Run đóng 5/5 kiện, đúng 54 kg, hai kiện xếp trên kiện khác, đủ 11 kiểm tra bắt buộc. Job, Run và Plan đạt schema tham chiếu, và hash Plan tính lại khớp. Ảnh desktop và viewport điện thoại hiển thị cùng cấu trúc kết quả, danh sách kiện, nút phát lại và cảnh báo đường đưa hàng chưa kiểm. |
| I04 | Đạt. Job revision 2 có hash riêng và tải cho phép 50 kg. Phép đối chiếu tổng khối lượng 54 kg chặn trước khi gọi solver. Hệ thống báo cả năm kiện chưa được xếp và ẩn phương án cũ. Bản ghi thất bại chứa Job, lý do và danh sách UID. |
| I05 | Đạt. CSV khớp đủ UID, lô, số kg, kích thước, vị trí, hướng, Run ID và Plan hash với JSON. Phép kiểm giao diện khởi động tiến trình ứng dụng mới để mở lại. Tôi kiểm lại qua hai phiên máy chủ cục bộ có cổng riêng. Dữ liệu kết xuất vào màn hình trùng byte với tệp xuất và snapshot. Tệp có tọa độ thay đổi bị từ chối với HTTP 400. Mô phỏng phép đọc snapshot bị sai hash trả HTTP 409, không sửa tệp thật. |
| I06 | Đạt. Đối chiếu lần chạy giao diện có chọn Job, tính, kiểm kiện, phát lại, xuất, đổi tải và mở lại sau khi khởi động mới. Kiểm ảnh sau sửa bố cục, gồm đầy đủ khu vực chi tiết và cảnh báo ở cả desktop và viewport điện thoại. README ghi đường mở, cách dừng và điều kiện mở lại trên máy hiện tại. |

| Bằng chứng | Nhận dạng |
| --- | --- |
| [Kết quả chạy giao diện](results.json) | SHA-256 `30dd767a0b3e1016111f1ebbfd3ce225835b0eda7cee65c149bb9cbc108e283f` |
| [JSON desktop](export.json) | 8.889 byte, SHA-256 `f5cf62f72a764b02bf3bc1562c2997136aee4a7f43b21eec6c93eaf6d162fb52` |
| [CSV desktop](export.csv) | SHA-256 `a915f1b027835ba17210df7e6ed7d669335060b91ddceeca120384da30bb54a4` |
| [Desktop trước khi tính](desktop-open.png) · [Desktop có phương án](desktop-loaded.png) | Edge, viewport 1.440 × 960 |
| [Điện thoại trước khi tính](phone-open.png) · [Điện thoại có phương án](phone-loaded.png) | Edge, viewport mô phỏng 390 × 844 |

Nguồn ứng dụng tại thời điểm review gồm `container_app.py` SHA-256 `a9fcb3a752436be0aa2be79e5b6656c36c2d90d43e9ccb0adef3ab202579ccc3`, `index.html` SHA-256 `fdad677a60fc8ce5af7013c8d418fc283ec47bdada69297ab896af5c4d5d6127`, và `viewer.html` SHA-256 `a5569206e8d3864fdf1718c7450ab32a68da216a010976220e0394f8481cb67a`. [Mã máy chủ cục bộ](../../../app/container_app.py) · [Màn hình chính](../../../app/index.html) · [Viewer](../../../preview/viewer.html)

Phạm vi đã đạt gồm Job tổng hợp năm kiện và ca thử tải thấp. Việc mở lại dùng snapshot đã giữ tại cùng cài đặt. Xếp một phần tối ưu, dữ liệu đơn hàng khác, đường đưa hàng, xử lý timeout có kết quả giữ lại, đóng gói máy khác và pilot hiện trường cần bằng chứng riêng.

Ký xác nhận bằng văn bản, /s/ Sol, reviewer độc lập, 10/12/2026.

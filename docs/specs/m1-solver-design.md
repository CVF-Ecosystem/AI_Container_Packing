# M1 — Phép thử xếp 5 carton trên Windows

Người lập phương án cần biết bộ giải có tự xếp đủ ba kiện lô A và hai kiện lô B vào container mẫu hay không. Đầu vào duy nhất cho tìm kiếm là [Job DataMock](../../reference/handoff-v4.3.1/examples/job_stacked_positive.json). Plan viết tay chỉ dùng để đối chứng khi kiểm kết quả.

| Đại lượng | Giá trị đưa vào phép thử |
| --- | --- |
| Thân mỗi kiện theo hướng XYZ | 580 × 430 × 300 mm |
| Hình bao có dự phòng | 590 × 440 × 300 mm |
| Hộp đưa vào tìm kiếm khi mã hóa khe hở 2 mm theo X và Y | 592 × 442 × 300 mm |
| Container thật trong mô hình / không gian tìm kiếm sau bù khe mép | 1.200 × 900 × 1.000 mm / 1.202 × 902 × 1.000 mm |
| Hai loại hàng trong solver | 3 × 10 kg và 2 × 12 kg, cùng SKU, cố định XYZ; tải cho phép của container 150 kg |

**Đường xử lý.** Ghi phiên bản và hash artifact Windows thực dùng. Chuyển từng lô thành loại hàng riêng. Đưa số lượng và hướng vào API theo khả năng đã kiểm của phiên bản cài đặt. Sau mọi bước xử lý cuối của solver, ánh xạ mỗi bản sao về một UID duy nhất của đúng lô. Với ca này, gốc thân bằng gốc hình bao cộng (5, 5, 0) mm. Bộ kiểm độc lập đọc các vị trí thân, dựng lại hình bao và khe hở để kiểm theo chính sách Job. S01 dùng mặt tiếp xúc của thân; S02 tính tải phía trên từng UID.

**Bằng chứng đạt.** Lưu cấu hình, thời gian, trạng thái Run và Plan cuối. Đủ 5 UID, đúng 54 kg, có kiện được đỡ trên kiện khác, toàn bộ 11 kiểm tra bắt buộc đạt. Khi hết thời gian, giữ trạng thái timeout và ghi riêng kết quả kiểm của phương án tìm được trong lần chạy đó. Nếu thiếu dependency, ghi tên môi trường, nguồn đã kiểm và trạng thái chưa chạy.

**Mốc đối chứng đã chạy.** Trên Python hiện có, bộ thử tham chiếu đạt 9 nhóm. Nâng kiện trên thêm 1 mm làm S01 thất bại; hạ giới hạn đỡ xuống 11,999 kg với tải 12 kg làm S02 thất bại; bỏ một UID bắt buộc làm GOAL01 thất bại. [Kết quả máy](../reviews/m1-reference-stack.json)

**Môi trường Windows đã kiểm.** Python 3.13.12 AMD64 chấp nhận tag cp312-abi3-win_amd64 của wheel ứng viên packingsolver 0.1.1373 được nêu trong gói bàn giao. Python 3.11.9 mặc định không chấp nhận tag này. Hai môi trường đều chưa có module. Reviewer đã kiểm PATH, cache pip/uv, Downloads và repo mà chưa tìm thấy artifact phù hợp. Chưa kiểm nguồn trực tuyến hoặc chạy mã native. Đường chạy dự kiến dùng môi trường riêng trong dự án, tải đúng wheel đã xác minh và giữ Input/Run/Plan tại máy.

# Bản xem cục bộ đầu tiên cho ca 5 kiện

Yêu cầu “tiếp” kế thừa bước phát lại, xuất và mở lại phương án M1 đã kiểm. Phạm vi lần này là một trang HTML offline đọc kết quả solver đã lưu. Giai đoạn tiếp nhận xác định ca DataMock, thiết kế dùng hình chiếu 3D và danh sách UID, đặc tả yêu cầu giữ nguyên tọa độ, hướng và nguồn Run/Plan. Việc thực hiện giới hạn trong repo theo quy định first preview của AGENTS.md.

Giả định cho bản đầu là mở trực tiếp bằng trình duyệt Windows, dùng thứ tự trình diễn có kiện đỡ xuất hiện trước và giữ nhãn đường đưa hàng chưa kiểm chứng. Không cần dữ liệu hiện trường. Mức phóng, góc nhìn và tốc độ phát ban đầu là lựa chọn giao diện có thể điều chỉnh sau khi dùng thử.

Kiểm tra từ màn hình người dùng gồm đi từng bước, phát/dừng, chọn UID, xuất JSON/CSV và mở lại JSON của đúng phương án. Bản sao chỉnh tọa độ phải bị từ chối. Chụp cùng trạng thái trên desktop và điện thoại. Trước lượt này repo chỉ có JSON và script solver, chưa có màn hình cũ để chụp đối chứng.

Nguồn dữ liệu là [kết quả solver](../../evidence/m1-native-probe/normalized-candidate.json). Trang mở tại [viewer.html](../../preview/viewer.html). Gói hướng dẫn frontend trong Core ghim là cvf-engineering-frontend-ui. [Receipt đọc hướng dẫn](../reviews/m1-preview-skill.json).

**Kết quả đã chạy.** Mở viewer.html bằng Edge tại file:// trên desktop 1440 × 960 và viewport điện thoại 390 × 844. Cả hai kích thước qua thao tác phát/tạm dừng, tốc độ, bước tới/lùi, về đầu và chọn B-001 để xem A-003 đỡ nó. JSON xuất có toàn bộ Run và Plan bằng dữ liệu native, mở lại thành công; sửa X của một kiện thêm 1 mm bị từ chối. CSV có đủ năm UID và khớp từng tọa độ, hướng, Run ID, Plan hash. Không có lỗi JavaScript được báo hoặc tràn ngang. Ảnh lúc bắt đầu và cuối chuỗi thuộc cùng phiên bản trong docs/reviews/m1-viewer/. Đây là trang xem một lần chạy đã xác định; tích hợp nút tính Job mới còn mở.

# Lựa chọn profile đo — mẫu trống

**Trạng thái:** EMPTY_TEMPLATE. Chưa có số đo được chọn. Quy trình: [06 §3–4](../06_MEASUREMENT_AND_FIELD_REVIEW.md). JSON tùy chọn: [measurement_profile_selection.json](measurement_profile_selection.json).

## 1. Nguồn và tập mẫu

| Trường | Giá trị cần điền |
|---|---|
| Selection record ID / revision | |
| SKU / lô / profile revision | |
| Raw record ID / revision / ref bất biến | |
| Checksum nguồn nếu local dùng | |
| Trạng thái đo và hệ trục chung | |
| Các observation IDs được chọn | |
| Các sample IDs vật lý tương ứng, không lặp | |
| Các vấn đề dữ liệu còn mở | |

| Observation ID không được chọn | Lý do có bằng chứng | Có cần đo lại/tách nhóm? |
|---|---|---|
| | | |

Không loại observation chỉ để tăng fill hoặc làm solver trả đủ hàng. Tập chưa hợp lệ/rỗng chưa tạo profile Measured dùng được.

## 2. Quy tắc và kết quả chọn

Quy tắc pilot đề xuất là `PER_AXIS_OBSERVED_MAX`, lấy max từng trục trên tập hợp lệ đã chọn. Điền quy tắc thực dùng; nếu khác, ghi lý do. Không có cam kết thống kê về các kiện chưa đo.

| Trường | Giá trị cần điền |
|---|---|
| Quy tắc được dùng / phiên bản | |
| Lý do chọn quy tắc | |
| `selected_outer_mm` — L/W/H | |
| `sample_count` — số carton vật lý khác nhau trong tập observation được chọn | |
| `selected_observation_count` — số observation được chọn, kể cả đo lặp | |
| Thời điểm observation cuối trong tập, ISO UTC | |
| Người lập và thời điểm lập record | |
| Giới hạn/giả định | |

Max của ba trục có thể đến từ các kiện khác nhau. Đây là hộp tổng hợp theo mẫu đã quan sát, không phải số đo của một kiện cụ thể và không bảo đảm mọi kiện trong lô đều nhỏ hơn.

Cùng carton đo ba lần: giữ ba observation, cùng một sample ID; sample_count là 1, selected_observation_count là 3. Có thể dùng cả ba số đo tương thích khi tính max. Số observation chỉ nằm trong hồ sơ hỗ trợ; không thêm field vào Job.

## 3. Mapping vào Job hiện có

| Trường canonical | Giá trị/ref cần điền khi tạo Job |
|---|---|
| `dimension_mode` khi dùng số đo | MEASURED |
| `measured_outer_mm` | |
| `profile_revision` | |
| `measurement_source.kind` | |
| `measurement_source.reference` | |
| `measurement_source.sample_count` | |
| `measurement_source.measured_at` | |

`measurement_source.reference` trỏ selection record bất biến và qua đó tới raw evidence. Kind chọn đúng MEASURED/SYNTHETIC/DECLARED/DOCUMENTED. Không cộng physical bulge lần hai vào measured outer. Reserve/gap/clearance là tham số riêng; hồ sơ này không tự tạo mức reserve hoặc thay policy support.

Khi nguồn/profile được Job tham chiếu đổi, tạo revision mới; giữ snapshot/result cũ. Template này không phải payload Job, không phải approval hay chứng nhận dữ liệu.

# Mẫu hỗ trợ trống — v4.3

Các mẫu ở đây giúp ghi số đo, chọn profile và tổ chức evidence bằng Markdown/JSON. **Chưa có dữ liệu đo, kết quả solver, target pilot hoặc kết quả hiện trường được điền sẵn.** `null`, mảng rỗng và ô trống đều nghĩa là chưa có thông tin; không chuyển thành 0 hoặc PASS.

## Chọn mẫu theo công việc

| Công việc | Mẫu dễ đọc/điền | Mẫu JSON tùy chọn |
|---|---|---|
| Ghi quan sát đo carton | [RAW_MEASUREMENT_OBSERVATIONS.md](RAW_MEASUREMENT_OBSERVATIONS.md) | [raw_measurement_observations.json](raw_measurement_observations.json) |
| Chọn kích thước/profile | [MEASUREMENT_PROFILE_SELECTION.md](MEASUREMENT_PROFILE_SELECTION.md) | [measurement_profile_selection.json](measurement_profile_selection.json) |
| Ca hiệu chỉnh/kiểm chứng | [PILOT_CASE_RECORD.md](PILOT_CASE_RECORD.md) | [pilot_case_record.json](pilot_case_record.json) |
| Báo cáo probe/pilot cho local | [LOCAL_VERIFICATION_REPORT.md](LOCAL_VERIFICATION_REPORT.md) | Không cần định dạng máy riêng |

Chọn một định dạng chính cho mỗi hồ sơ; không phải duy trì hai bản nhập tay giống nhau. Chỉ tạo bản sao khi tới giai đoạn cần dùng. Có thể dùng thư mục evidence hiện có, không cần database hoặc công cụ quản trị riêng.

## Phân biệt với canonical Job

- JSON hỗ trợ có `support_record_version='1.0.0'`, `artifact_kind` và `record_status='EMPTY_TEMPLATE'`. Chúng **không phải** Job/Run/Plan/Replay schema `0.2.0`; không gửi thẳng cho solver hoặc cố chạy core validator trên chúng.
- Khi dùng, local/app tạo record ID và revision, điền dữ liệu thật, đổi `record_status` sang `DRAFT` hoặc `RECORDED` đúng trạng thái. Chữ RECORDED chỉ nói đã ghi, không thay kiểm tra nguồn hay xác nhận kết quả.
- Giữ bản đã dùng theo revision. Measurement selection ánh xạ vào các trường có sẵn `measured_outer_mm`, `profile_revision`, `measurement_source`; không thêm một nhóm field bắt buộc mới vào Job. Chi tiết tại [06 §4](../06_MEASUREMENT_AND_FIELD_REVIEW.md).
- Trường số, người đo, thời gian, sample count và metrics chỉ điền khi có dữ liệu. Có thể chạy phép thử synthetic riêng với nhãn SYNTHETIC; không ghi nó thành observation vật lý.
- `sample_count` đếm carton vật lý khác nhau qua `sample_id`; đo lại cùng carton không tăng số mẫu. `selected_observation_count` đếm các lần đo đã chọn, chỉ lưu ở companion selection. `measured_at` lấy lần đo cuối của chính tập observation đã chọn.
- Thời gian máy đọc dùng ISO-8601 có múi giờ/UTC theo hợp đồng. Người dùng đọc ngày theo dd-mm-yyyy; ID/hash do local/app sinh, không yêu cầu người đo tự nhập.

## Workbook review

Không có CSV/XLSX tạo sẵn trong thư mục mẫu này. Ứng dụng tạo `Review_hien_truong` trong lần export XLSX hiện có từ cùng frozen Job/Plan/UID. Hợp đồng cột, metadata, phản hồi và khoảng dư ở [06 §6](../06_MEASUREMENT_AND_FIELD_REVIEW.md) và [07](../07_RESULT_PRESENTATION_AND_MARGIN.md).

Mẫu báo cáo chỉ cần liên kết tới workbook/ảnh/log thực khi chúng tồn tại; không giả lập một workbook hiện trường để lấp chỗ trống.

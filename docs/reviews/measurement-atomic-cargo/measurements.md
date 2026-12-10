# Chuẩn bị kích thước phủ bì từ hồ sơ số đo

Lưu Job ISO có danh sách carton bằng **Lưu Job**. Công cụ chọn kích thước dùng cho dòng đang ở chế độ phủ bì. Mỗi hồ sơ gốc chứa các quan sát của một SKU và lô, cùng hệ trục và trạng thái đo. Ghi kích thước theo mm nguyên chính xác, đặt `normalization_rule` thành `EXACT_INTEGER_MM` và đặt `record_status` thành `COMPLETE` khi đã xử lý hết vấn đề trong hồ sơ. [Mẫu hồ sơ gốc](../../../reference/handoff-v4.3.1/templates/RAW_MEASUREMENT_OBSERVATIONS.md)

Tạo tệp JSON yêu cầu gồm `selected_observation_ids`, `excluded_observations_with_reasons` (mỗi mục có `observation_id` và `reason`), `selection_reason`, `prepared_by` và `prepared_at` (ISO 8601 có múi giờ). Chọn hoặc ghi lý do loại cho từng quan sát. Lưu tệp này cùng hồ sơ gốc.

Chạy lệnh dưới đây từ thư mục đã giải nén của gói Windows. Thay tên tệp, mã loại carton `CT-001` và thư mục đầu ra bằng các giá trị của bạn. Tạo thư mục đầu ra trước khi chạy.

```powershell
.\runtime\python\python.exe -B app\select_measurements.py so-do.json chon-quan-sat.json job.json CT-001 .
```

Công cụ lấy giá trị lớn nhất đã chọn theo từng trục và đếm mỗi carton mẫu theo mã vật lý. Mở tệp `Job-….json` mới bằng **Chọn tệp Job** để tính lại phương án. Giữ tệp `OBSERVED-MAX-….json` cùng dữ liệu gốc. Chạy lại cùng hồ sơ và yêu cầu để đối chiếu mã nguồn, giá trị và mã hồ sơ. Việc sửa kích thước, mode, SKU hoặc lô trong biểu mẫu chuyển nguồn kích thước về khai báo của người nhập. [Quy tắc chọn số đo](../../../reference/handoff-v4.3.1/06_MEASUREMENT_AND_FIELD_REVIEW.md)

Bộ DataMock có ba quan sát hợp lệ trên cùng một carton. Kích thước phủ bì dùng để tính là **472 × 310 × 262 mm**. [Số đo gốc](datamock-observations.json) · [Yêu cầu chọn](datamock-selection-request.json) · [Job trước](datamock-base-job.json) · [Hồ sơ đã chọn](datamock-selection.json) · [Job đã áp dụng](datamock-profile-job.json)

# Pilot case — mẫu trống

**Trạng thái:** EMPTY_TEMPLATE. Chưa có vai trò, target hoặc kết quả được chốt. Quy trình: [06 §5](../06_MEASUREMENT_AND_FIELD_REVIEW.md); phép đối chiếu V01/V02 tại [02 §5](../02_ACCEPTANCE_AND_PILOT.md). JSON tùy chọn: [pilot_case_record.json](pilot_case_record.json).

## 1. Nhận diện và vai trò — ghi trước khi chạy

| Trường | Giá trị cần điền |
|---|---|
| Case ID / record revision | |
| Evidence: thực đo/thực đóng hay synthetic | |
| Vai trò: CALIBRATION / HELD_OUT_VERIFICATION / EXPLORATORY | |
| Thời điểm chọn vai trò, ISO | |
| Case/source/điều kiện đã từng dùng để chỉnh profile chưa | |
| Container/source/revision | |
| SKU/lô, raw source và profile selection revision | |
| Job/policy revision dùng chạy, do local/app ghi | |
| Phạm vi quan sát: một hàng/cụm chồng/cả cont/tác vụ UI | |
| Người thực hiện/review và cách làm hiện tại | |
| Hạn chế/khác biệt giữa manual với tool | |

Nếu xem kết quả ca giữ riêng rồi thay profile/policy, ghi thay đổi ở mục 5; ca đó đã tham gia hiệu chỉnh. Không đổi nhãn lại để tính là một lần kiểm chứng độc lập.

## 2. Tiêu chí đánh giá — chốt sau baseline, trước kết quả tool của ca giữ riêng

| Chỉ tiêu | Cách đo / đơn vị | Baseline ref | Target hoặc quy tắc thực dụng | Thời điểm chốt ISO | Thiếu dữ liệu xử lý thế nào? |
|---|---|---|---|---|---|
| | | | | | |

Chọn chỉ tiêu có ích từ thời gian chuẩn bị/đo, nhập đến review, export, lần phải sửa, required/optional, dự báo–quan sát và người dùng hiểu đúng kết quả. Không có số mẫu mặc định 90%/2 giây hay phần trăm cải thiện. Core invariants vẫn áp dụng dù target hiệu năng chưa điền.

## 3. Kết quả tác vụ — chỉ ghi sau khi quan sát

| Cách làm | Chuẩn bị/đo | Đến bản review được | Đến export cuối | Lần sửa/trợ giúp | Required đặt/tổng | Optional đặt/tổng | Evidence |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## 4. Đối chiếu hiện trường — chỉ ghi nếu có

| Dự báo theo run/plan | Quan sát thực | Margin sau reserve/gap/clearance và phạm vi nếu xác định được | Kiện phải đổi/bỏ lại | Nguyên nhân có bằng chứng hoặc unknown | Ảnh/file/ghi chép |
|---|---|---|---|---|---|
| | | | | | |

Không lấy khoảng trống vật lý làm margin dự phòng; không dùng số của một hàng cho toàn container. Không có observation thực thì giữ mục này chưa chạy, không điền kết quả synthetic vào thay.

## 5. Kết luận và thay đổi sau quan sát

| Nội dung | Ghi nhận |
|---|---|
| PASS/FAIL/NOT_RUN/N/A theo từng tiêu chí | |
| Điều quan sát được, phạm vi kết luận | |
| Profile/policy có bị sửa sau khi xem kết quả không | |
| Revision mới nếu có; giữ ref bản cũ | |
| Vai trò ca sau khi tham gia hiệu chỉnh | |
| Việc cần kiểm chứng tiếp theo, không tạo gate thừa | |

Giữ run/plan hash và link workbook review thực trong evidence do app/local tạo; không bắt người review nhập hash thủ công. Ghi nhận feedback không tự làm plan thành an toàn hoặc route thành PASS.

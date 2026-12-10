# Phiếu số đo carton gốc — mẫu trống

**Trạng thái:** EMPTY_TEMPLATE. Chưa có observation. Khi dùng, tạo bản sao; ID/revision do local/app sinh. Quy trình: [06 §2](../06_MEASUREMENT_AND_FIELD_REVIEW.md). JSON tùy chọn: [raw_measurement_observations.json](raw_measurement_observations.json).

## 1. Nhận diện và trạng thái đo

| Trường | Giá trị cần điền |
|---|---|
| Record ID / revision | |
| Evidence kind: MEASURED / SYNTHETIC / DECLARED / DOCUMENTED | |
| SKU / lô | |
| Quy cách đóng/gói | |
| Carton có hàng hay rỗng | |
| Đã đóng nắp/niêm kín như lúc xuất chưa | |
| Đứng riêng hay đã chịu chồng; tải nếu biết | |
| Cách lấy/chọn các mẫu để đo | |
| Người đo và ngày/giờ/múi giờ | |
| Hệ trục L/W/H và cách nhận biết hướng | |
| Dụng cụ / độ chia ghi được | |
| Cách đo phần ngoài/phần phồng; có ép/giữ thùng không | |
| Quy tắc chuyển đơn vị/làm tròn công khai | |
| Ảnh/file/source revision nếu có | |

## 2. Quan sát riêng từng mẫu

Không điền một dòng null thành một observation. Mỗi dòng thật có mẫu vật lý, kích thước và nguồn; nếu chưa đo thì chưa có dòng. Đo lại cùng carton giữ cùng `sample_id`, tạo `observation_id` mới; `sample_label` là nhãn người đo nhìn thấy. Các ID nội bộ do local/app điền.

| Observation ID | Sample ID nội bộ | Nhãn kiện/mẫu | Trạng thái khác mô tả chung nếu có | L gốc | W gốc | H gốc | Đơn vị gốc | L/W/H chuẩn mm | Thời điểm đo ISO | Ghi chú/ảnh |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

Không tự điền nominal vào ô thiếu, không âm thầm cắt phần lẻ mm. Observation bất thường vẫn được giữ; việc chọn/loại cho profile ghi ở hồ sơ lựa chọn, kèm lý do.

## 3. Lỗi dữ liệu hoặc việc chưa đo được

| Observation/mẫu liên quan | Vấn đề | Xử lý/bổ sung dự kiến | Evidence khi đã xử lý |
|---|---|---|---|
| | | | |

## 4. Field của một observation khi dùng JSON

Trong mảng `observations`, mỗi observation thật có các trường dưới đây; danh sách này là hướng dẫn điền, không phải core JSON Schema:

| Field | Ý nghĩa |
|---|---|
| `observation_id` | ID do local/app sinh |
| `sample_id` | ID ổn định của carton vật lý, giữ nguyên qua những lần đo lại; local/app quản lý |
| `sample_label` | Nhãn dễ đọc giúp người đo tìm lại mẫu |
| `observed_at` | ISO-8601 có múi giờ; không phải giờ import |
| `observed_size` | Ba số L/W/H như đã ghi |
| `observed_unit` | Đơn vị của số gốc |
| `normalized_mm` | Ba integer mm sau chuyển đổi công khai; chưa xong thì để null |
| `normalization_note` | Công thức/quy tắc chuyển đổi/làm tròn đã dùng |
| `state_exception` | Khác biệt với trạng thái đo chung hoặc null |
| `source_reference` | Ảnh/file/ghi chép gốc nếu có |
| `notes` | Ghi chú quan sát, không phải lệnh thực thi |

Giữ record đã tham chiếu trong một profile theo revision; không ghi đè bản cũ.

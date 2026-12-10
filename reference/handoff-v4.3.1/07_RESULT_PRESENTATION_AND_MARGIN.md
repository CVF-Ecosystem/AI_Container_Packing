# 07 — Kết quả vận hành, lý do có bằng chứng và khoảng dư

**Phiên bản:** v4.3.1 — 19-11-2026. Áp dụng cùng [01 — hợp đồng kỹ thuật](01_TECHNICAL_CONTRACT.md) và [04 — giao diện/3D](04_AI_AND_3D_CONTRACT.md). Ba mode `NOMINAL`, `MEASURED`, `CONSERVATIVE` và hai mục tiêu giữ nguyên. Đây là hợp đồng trình bày kết quả; không thêm solver, mode thứ tư, confidence score hay dashboard so sánh bắt buộc.

## 1. Màn hình kết quả trả lời việc người dùng cần biết

Phần trên cùng gọn, gồm bốn thông tin song song:

| Nội dung | Cách trình bày |
|---|---|
| Mục tiêu | “Đã xếp đủ nhóm mục tiêu”, “Đã xếp đủ hàng bắt buộc, còn hàng tùy chọn”, hoặc “Chưa đạt mục tiêu”. Không lấy run COMPLETED làm thành công. |
| Số lượng | Placed/target; required placed/required; unplaced required/optional. Những kiện ngoài target vẫn hiện riêng, không biến mất. |
| Cần xử lý | Một vài vấn đề có ảnh hưởng thực: thiếu dữ liệu, required check chưa đạt/chưa chạy, hàng còn thiếu, run lỗi/hết budget. Bấm mở UID/lô/giá trị/evidence. |
| Dữ liệu và phạm vi | Mode đang chọn, lô/profile, container nguồn, run hiện hành hay archived; các kiểm tra đã/chưa làm. ID/hash kỹ thuật ở phần nguồn chi tiết. |

Người dùng chọn một kiện hoặc một nhóm vấn đề thì 3D/bảng dữ liệu cùng highlight đúng UID. Summary, bảng, ảnh 3D và export lấy từ cùng frozen Job/Plan. Không tạo một kết luận mới từ màu hình, fill rate hoặc lời giải thích AI. Phương án chẩn đoán có thể xem được, nhưng không mang nhãn hoàn thành nếu GOAL01/required checks chưa đạt.

Nhóm vấn đề chung theo cargo type/lô/check và kèm số kiện bị ảnh hưởng; không tạo hàng trăm cảnh báo lặp. Chi tiết kỹ thuật cần có sẵn khi mở, không bắt người dùng đọc hết trước khi biết việc tiếp theo. Lý do và bước tiếp theo tuân §2, khoảng dư tuân §3–5. Không bắt buộc có nhiều run mới hiện kết quả của một run.

## 2. Lý do phải có đúng mức bằng chứng

### 2.1 Sáu nhóm chẩn đoán

| Nhóm | Evidence cần có | Được kết luận | Không được suy diễn |
|---|---|---|---|
| `INPUT_DATA` | Field thiếu/sai, dòng nhập hoặc cargo type/lô liên quan | Dữ liệu chưa hợp lệ/đủ cho phép kiểm đã chọn | “Không thể xếp” khi chưa có dữ liệu để tính |
| `JOB_PRECHECK_PROOF` | Phép kiểm cần thiết tính từ Job, giá trị và scope rõ | Mục tiêu hiện tại không thể đạt **do điều kiện cần cụ thể** | Quy nguyên nhân cho một UID tùy ý; mở rộng proof của một hàng sang cả Job |
| `CANDIDATE_CHECK_FAILURE` | Check FAIL của một candidate, UID/geometry/giá trị liên quan | Candidate này overlap, ngoài biên, thiếu support hoặc vi phạm policy cụ thể | Không tồn tại candidate khác hợp lệ |
| `SEARCH_BUDGET` | Run thực đã tìm kiếm, budget/điểm dừng và tình trạng chưa đạt | Chưa tìm được phương án đạt trong lần tìm kiếm/ngân sách đó | Hàng không xếp vừa; UID còn thiếu chắc chắn quá lớn |
| `UNSUPPORTED_CAPABILITY` | Profile/ràng buộc được yêu cầu và capability chưa có | Phiên bản/mode hỗ trợ hiện tại chưa xử lý yêu cầu đó | Dữ liệu vật lý sai hoặc hàng không thể đóng |
| `UNKNOWN` | Có UID chưa xếp hoặc kết quả thiếu, nhưng không có causal evidence đủ | Chưa xác định nguyên nhân riêng | Đoán “thiếu thể tích”, “quá tải”, “kẹt cửa” từ việc nằm trong unplaced |

Một Job có thể có nhiều chẩn đoán với scope khác nhau. Giữ từng evidence; không dùng một thông báo chung để xóa check FAIL hay gọi mọi vấn đề là “thiếu chỗ”. Run ERROR/crash phải giữ lỗi chạy; không chuyển lỗi kỹ thuật thành bằng chứng packing vô nghiệm.

**Ví dụ precheck hợp lệ:** tất cả hàng phải xếp theo mục tiêu hiện tại có tổng gross mass 160.000 kg, payload là 150.000 kg. Bất kỳ bố trí nào cũng vượt payload ít nhất 10.000 kg. Với `CAN_ALL_FIT`, tập phải xếp là target; với `BEST_FEASIBLE_PARTIAL`, đó là required. Phép tính này không chứng minh riêng kiện nào nên bỏ; thay required/target vẫn phải theo quyền và revision của người dùng.

**Ví dụ cần giữ scope:** G03 cho thấy A-001 chồng lấn B-001 trong candidate C. C bị loại. Chưa có bằng chứng rằng Job không có phương án khác, cũng chưa đủ để nói một kiện unplaced khác C-003 bị bỏ vì overlap này.

### 2.2 Dữ liệu của một dòng chẩn đoán

View chẩn đoán tối thiểu lưu/resolve được: nhóm, `reason_code`, scope (`INPUT`, `JOB_TARGET`, `CANDIDATE`, `RUN`, `CAPABILITY` hoặc `UID`), field/check liên quan, UID/lô bị ảnh hưởng, giá trị/đơn vị, evidence reference và hành động gợi ý. Bản chạy thật phải resolve về đúng Job revision/hash, run và candidate/Plan nếu có. Không yêu cầu người dùng gõ những reference này.

Tách **nguồn kết luận** khỏi **nguyên nhân unplaced của từng UID**. Một run hết 10 giây là sự kiện biết được; nguyên nhân một UID chưa có vị trí vẫn có thể là UNKNOWN. `unplaced.reason_code` từ solver chỉ trở thành lý do vật lý chắc chắn khi có evidence kiểm được và adapter đã xác định semantics của mã đó. Không nâng suy đoán từ model thành evidence.

Hành động gợi ý chỉ đi từ vấn đề đã biết: sửa đúng ô thiếu, kiểm tra nguồn tải trọng, xem cặp overlap, thử lại trong ngân sách khác hoặc chọn capability được hỗ trợ. Không tự giảm kích thước, xóa reserve, hạ required checks hay bỏ hàng bắt buộc để làm kết quả đạt.

## 3. Khoảng dư là phần còn lại SAU những khoảng đã khai báo

### 3.1 Công thức của một hàng một chiều

Xét **một hàng giả định hoặc hàng đã nhận diện**, trên một trục world cố định, orientation các kiện đã cố định. Gọi:

- `D`: chiều dài khoảng liên tục đang xét, mm; không nhất thiết toàn bộ container.
- `w−`, `w+`: clearance hai đầu khoảng; `V=D−w−−w+` là khoảng usable.
- `B_i`: chiều body của kiện i trên trục đó, suy đúng mode/rotation từ file 01.
- `u_i−`, `u_i+`: uncertainty reserves của kiện i sau đổi trục; `E_i=B_i+u_i−+u_i+`.
- `g`: gap tối thiểu giữa **hai envelope kế tiếp**; n kiện có `n−1` gap, không phải n gap.

```text
body_total       = sum(B_i)
reserve_total    = sum(u_i_minus + u_i_plus)
minimum_gap_total = (n - 1) * g
required_span    = body_total + reserve_total + minimum_gap_total
residual_margin  = V - required_span
```

`residual_margin` đã trừ wall clearance, body, reserve và gap đúng một lần. **Không cộng/trừ allowance lại vì kết quả được gọi là khoảng dư.** Physical bulge đã nằm trong B khi dùng CONSERVATIVE; MEASURED dùng outer size đo được, không cộng physical bulge lần nữa.

Phần chiều dài không do body chiếm trong mô hình hàng là `V−body_total = reserve_total + minimum_gap_total + residual_margin`. Phần đó bao gồm không gian đã dành cho reserve/gap, nên không phải toàn bộ khoảng còn tự do sử dụng. Nếu tính trên D thì cộng thêm hai wall clearances. Khi biểu thức body balance âm, gọi đó là thiếu chiều dài cho body, không gọi là “khe trống âm”.

### 3.2 Ví dụ chuẩn đã chốt

Khoảng xét rộng **2400 mm**; chừa tường **10 mm mỗi phía**, nên usable là **2380 mm**. Bốn body rộng **580 mm/kiện**; reserve **5 mm mỗi phía/kiện**; gap giữa envelope **0 mm**.

| Thành phần | Giá trị |
|---|---:|
| Body: 4 × 580 | 2320 mm |
| Reserve: 4 × (5 + 5) | 40 mm |
| Gap tối thiểu: 3 × 0 | 0 mm |
| Tổng chiều rộng cần | 2360 mm |
| **Khoảng dư sau mọi khoản đã khai báo: 2380 − 2360** | **20 mm** |
| Chiều dài không do body chiếm trong usable: 2380 − 2320 | 60 mm |
| Không do body chiếm trên toàn khoảng 2400, gồm cả hai wall clearances | 80 mm |

60 mm gồm 40 mm reserve và 20 mm residual. **20 mm là dư sau reserve**, không phải 60 mm chưa xử lý dung sai. Chưa có tọa độ các kiện thì chưa biết 20 mm nằm ở đầu, cuối hay chia ra nhiều khe; không được chỉ một mũi tên 20 mm ở cuối hàng như thể đã đo vị trí đó.

Giữ nguyên body/reserve, chỉ đổi gap giữa envelope:

| Gap mỗi khoảng | Tổng 3 gap | Required span | Residual |
|---:|---:|---:|---:|
| 0 mm | 0 mm | 2360 mm | 20 mm |
| 2 mm | 6 mm | 2366 mm | 14 mm |
| 10 mm | 30 mm | 2390 mm | −10 mm |

Dòng cuối chứng minh **hàng một chiều này** thiếu 10 mm theo giả định đang xét. Nó không chứng minh cả Job không thể xếp bằng orientation/bố trí/hàng khác. Những số trên là ví dụ số học synthetic, không phải kết quả solver hoặc đo hiện trường.

### 3.3 Dùng đúng ba mode hiện hữu

Ví dụ một profile có nominal 570 mm, measured outer 580 mm, physical bulge 5+5 mm và reserve 5+5 mm; bốn kiện, gap 0, usable 2380 mm:

| Mode hiện hữu | Body mỗi kiện | Tổng body + reserve | Residual |
|---|---:|---:|---:|
| NOMINAL | 570 mm | 2320 mm | 60 mm |
| MEASURED | 580 mm | 2360 mm | 20 mm |
| CONSERVATIVE | 570 + 5 + 5 = 580 mm | 2360 mm | 20 mm |

Đây là minh họa cùng bộ giả định 1D, không phải yêu cầu chạy ba solver hoặc bổ sung một chế độ mới. Với dữ liệu thực, phải dùng số đo/ước lượng và provenance thực của từng lô. Reserve bổ sung vào MEASURED phải đại diện phần bất định **chưa có** trong quy tắc chọn số đo, không chỉ đổi tên rồi tính lại cùng một allowance. Cách ghi mẫu đo, chọn giá trị và tránh đếm trùng theo [06](06_MEASUREMENT_AND_FIELD_REVIEW.md).

## 4. Phạm vi của khoảng dư trong một Plan

### 4.1 Hai cách sử dụng hợp lệ

**Hàng giả định:** nhập một nhóm kiện cố định, trục/orientation và khoảng usable. Có thể tính phần dư theo cấu hình ở §3 để trả lời điều kiện cần của hàng đó. Nhãn phải là “Khoảng dư của hàng giả định (đã tính dự phòng)”; `actual_plan_residual_mm` không có giá trị. Không đặt số này lên một Plan bất kỳ chỉ vì cùng số kiện.

**Hàng nhận diện từ Plan:** chỉ đưa vào màn hình khoảng dư Plan khi có cùng snapshot và đã kiểm các điều kiện tối thiểu:

1. Có danh sách UID cụ thể, orientation và body/envelope thực của Plan; cùng một trục world và cùng khoảng usable liên tục có nguồn.
2. Các kiện thuộc cùng hàng/vùng đang được đo, với tiết diện chung được xác định; không gom các kiện ở những tầng/độ sâu rời nhau rồi cộng chiều rộng như một hàng.
3. Kiểm toàn bộ UID/body/envelope và vật cản/vùng cấm được khai báo có thể đi vào hành lang đang xét, kể cả UID ngoài nhóm đã chọn. Nếu có đối tượng chiếm hành lang, phải đưa nó vào phạm vi tính phù hợp hoặc thu hẹp về một khoảng liên tục thật sự trống với biên/nguồn rõ. Không giải quyết được thì N/A; không coi phần đã bị đối tượng khác chiếm là khoảng dư. Phép kiểm này chỉ áp dụng với dữ liệu đã khai báo, không xác nhận hiện trường không có vật cản chưa ghi nhận.
4. Envelopes được sắp theo trục, không overlap, đúng bounds; tất cả gap tối thiểu trong công thức ứng với cặp kế tiếp thực của hàng.
5. Có tọa độ và quy tắc nhận diện được ghi, đủ để tính cả slack ở hai đầu và phần vượt gap tối thiểu giữa các envelope.

Với hàng hợp lệ, gọi `a`/`b` là biên usable, `start_i/end_i` là biên envelope đã sắp thứ tự:

```text
start_slack = start_1 - a
end_slack   = b - end_n
internal_extra_i = start_(i+1) - end_i - g
residual_margin = start_slack + sum(internal_extra_i) + end_slack
```

Những số slack phải không âm theo model đã kiểm. Khi đó phép cộng các thành phần khớp các khoảng trống đã xác định; vẫn không có nghĩa toàn bộ residual tập trung ở một nơi, là khe nhỏ nhất, hoặc đủ để nhét thêm một kiện. Không cộng khoảng dư nhiều hàng thành “dư của container”; đơn vị mm cũng không thay CBM.

### 4.2 Khi nào hiển thị N/A

Nếu chưa nhận diện được hàng/vùng, thiếu nguồn span/clearance/profile, snapshot không khớp hoặc bố trí không thỏa giả định, hiện **“Khoảng dư hàng: N/A — chưa xác định được phạm vi phù hợp”**, kèm lý do khi mở chi tiết. Không dùng 0 mm thay dữ liệu chưa biết, không lấy chiều container trừ tổng bề rộng tất cả kiện của một Plan 3D.

Implementation có thể hỗ trợ một kiểu hàng đơn giản trước. Chưa hỗ trợ nhận diện một bố trí phức tạp không chặn solver/3D/export hợp lệ; chỉ phần khoảng dư tương ứng là N/A. Không cần sensitivity sweep hay dashboard so sánh để đáp ứng mục này.

## 5. Mẫu hiển thị và nguồn

Mẫu cho ví dụ §3.2:

> **Khoảng dư của hàng giả định (đã tính dự phòng): 20 mm.** Đã trừ reserve 40 mm, gap 0 mm và clearance tường 20 mm. Body chiếm 2320 mm trong usable 2380 mm. Chưa có tọa độ để xác định phần dư nằm ở đâu.

Trong dữ liệu thật, phần chi tiết giữ: nguồn Job/run/Plan; active hay archived; mode; SKU/lô/profile revision; UID của hàng; axis/span/clearance/reserve/gap; quy tắc nhận diện; các số thành phần; đơn vị; trạng thái đo thực hay giả định. Backend tính view từ snapshot, frontend hiển thị; không yêu cầu frontend tự hash hoặc người dùng tự nhập hash.

Không gán tự động “an toàn”, “xếp chắc chắn được” hoặc một xác suất thành công cho residual dương. Mức dư có ích phụ thuộc nguồn đo, kiểu hàng và thao tác; nếu pilot đặt ngưỡng vận hành thì ghi ngưỡng và nguồn trong policy, kiểm theo [02](02_ACCEPTANCE_AND_PILOT.md) và [06](06_MEASUREMENT_AND_FIELD_REVIEW.md). Không thêm ngưỡng tùy ý vào core Job mà không tạo revision.

File Excel/PDF nếu có phải giữ cùng source và scope như UI. Cột margin chỉ điền cho hàng/vùng đã xác định, còn N/A phải giữ N/A. Hợp đồng phiếu đối chiếu hiện trường/Excel trong [06](06_MEASUREMENT_AND_FIELD_REVIEW.md); mẫu chọn profile ở [MEASUREMENT_PROFILE_SELECTION.md](templates/MEASUREMENT_PROFILE_SELECTION.md) và ghi nhận pilot ở [PILOT_CASE_RECORD.md](templates/PILOT_CASE_RECORD.md).

## 6. Artifacts và kiểm tra trong gói

- [margin_scenarios.json](examples/margin_scenarios.json): vectors số học hàng synthetic, ba mode, gap variants, và N/A khi không có hàng. Không phải core Job/Plan, không mang runtime provenance giả.
- [diagnostic_examples.json](examples/diagnostic_examples.json): sáu nhóm evidence và câu kết luận tương ứng; gồm tình huống UNKNOWN dù có UID unplaced.
- [check_result_examples.py](qa/check_result_examples.py): Python standard library, offline; tính lại số học/derived diagnostics và kiểm các ca âm. Không chạy solver, dựng UI, đo hàng hoặc kiểm đường.

Chạy `python qa/check_result_examples.py` tại thư mục gốc gói. PASS chỉ nói về các vectors/contract assertions được liệt kê, không chứng minh app đã có UI/solver/field validation. Những support artifacts này không thay core schema `0.2.0` hoặc hash contract; thay đổi profile/nguồn có ảnh hưởng Job thật vẫn phải tạo revision theo file 01.

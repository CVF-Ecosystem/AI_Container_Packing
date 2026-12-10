# Local verification report — mẫu trống v4.3.1

**Trạng thái:** EMPTY_TEMPLATE. Chỉ điền việc đã thực hiện. Một báo cáo này có thể gộp đầu ra của [03 — Local handoff](../03_LOCAL_AGENT_HANDOFF.md); không bắt tạo thêm báo cáo cho từng câu hỏi.

Các ô `NOT_RUN` dưới đây là mặc định chưa thực thi, không phải kết quả thử. Khi chạy thật, cập nhật trạng thái cùng evidence; package QA đã PASS không làm những ô runtime này tự thành PASS.

## 1. Phạm vi và môi trường thực sự sử dụng

| Trường | Ghi nhận |
|---|---|
| Ngày báo cáo / người hoặc agent thực hiện | |
| Revision source/package đang thử | |
| Quyền/phạm vi local đã có | |
| OS, kiến trúc, Python/runtime, hardware liên quan | |
| Artifact solver/version/hash thực cài | |
| Docs/source revision tham khảo khác artifact nếu có | |
| Profile thử: synthetic hay thực; mục tiêu/constraint | |

### Workload đại diện trước nghiệm thu MVP

| Trường | Ghi nhận thực khi có |
|---|---|
| Dataset/ref và lý do đại diện; synthetic hay hàng thật | |
| Số SKU/lô; tổng kiện; required/optional | |
| Mode/kích thước/rotations/kiểu chồng/reserve/gap | |
| Máy đích, artifact/options/budget | |
| Đến bản review được; solve/render; Play/Step/cancel; memory quan sát được | |
| Target theo baseline và cách đo; giới hạn chưa quan sát được | |
| Kết quả workload trên máy đích | NOT_RUN |

5–20 kiện của spike không thay workload đại diện. Stress case chỉ thêm khi còn rủi ro cụ thể; không tự đặt gate chung 500/1000 kiện hoặc FPS.

## 2. Tập probe nhỏ

| Probe | PASS/FAIL/NOT_RUN/N/A | Lệnh/input/output/log | Điều kết luận được | Giới hạn còn lại |
|---|---|---|---|---|
| P01 — Artifact/API | NOT_RUN | | | |
| P02 — Khối lượng và mục tiêu | NOT_RUN | | | |
| P03 — Kích thước, mặt đỡ và positive stacked native | NOT_RUN | | | |
| P04 — Lot/rotation | NOT_RUN | | | |
| P05 — Mất required sau xử lý | NOT_RUN | | | |
| P06 — Scene từ output thật và export | NOT_RUN | | | |

Fixture thủ công có nhãn synthetic chỉ chứng minh binding/geometry/controls phù hợp phép thử; luồng solver → viewer cần output thật từ solver. Inject output mất required không đồng nghĩa đã quan sát native repair bỏ kiện.

### M1 — Positive stacked runtime

| Trường | Ghi nhận sau khi chạy |
|---|---|
| Input/ref: `examples/job_stacked_positive.json` hoặc revision tương ứng | |
| Artifact/options; command/log; thời điểm và môi trường | |
| Run/Plan cuối do solver thật tạo, sau repair/postprocess | |
| GOAL01 / S01 / S02 và các required checks | |
| Budget / thời gian quan sát / số lần ứng dụng gọi hoặc retry | |
| Candidate count/reject reasons/trước–sau repair nếu API/log expose | |
| Điều API không cho quan sát; không suy số 0 từ một output | |
| Kết quả native positive stacked | NOT_RUN |
| Scene của output thật; JSON + CSV hoặc XLSX cùng nguồn | NOT_RUN |

Plan tham chiếu viết tay chỉ cho biết một layout hợp lệ theo mô hình tồn tại. Runtime không cần khớp tọa độ đó; không chép plan mẫu vào cột output solver. Đây là thí nghiệm trong M1, không phải gate để xin phép bắt đầu.

### Các ca bằng chứng/trạng thái runtime cần ghi rõ

| Ca | Kết quả runtime | Evidence / giới hạn |
|---|---|---|
| A05 — S02 unknown kể cả floor-only; required unknown INCOMPLETE trừ required FAIL | NOT_RUN | |
| A10 — Plan viết tay không bị trình bày là nghiệm solver | NOT_RUN | |
| A10 — Solver thật trên input synthetic, vẫn giữ nguồn input synthetic | NOT_RUN | |
| A10 — TIMEOUT giữ incumbent đã validate của chính run | NOT_RUN | |
| A10 — Thiếu required không có goal-success badge | NOT_RUN | |
| A10 — Run mới không nhận plan cũ thành output của mình | NOT_RUN | |
| A20 — XLSX text / CSV theo consumer, profile, round-trip được hỗ trợ | NOT_RUN | |
| A20 — Corrupt/oversize/limits và literal input; Job active nguyên vẹn | NOT_RUN | |
| A21 — Expected id/revision/hash; same id/revision different hash conflict | NOT_RUN | |
| A21 — Hai writers/validate–commit race; không partial commit khi lỗi | NOT_RUN | |

Test mock hoặc fixture chỉ ghi là test mô phỏng của UI/service; không nâng thành bằng chứng native TIMEOUT/incumbent hoặc đường ghi thực. N/A chỉ dùng với nhánh thực sự ngoài phạm vi, có lý do.

**A20 cần ghi thêm khi chạy:** library/app/version/cách mở XLSX/CSV, export encoding/profile, canonical raw/JSON đối chiếu, các giới hạn bytes/rows/columns/cells/decompression/parse đã chọn và trường hợp bị từ chối. Không hứa một CSV sanitizer cho mọi consumer. Chi tiết [08](../08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md).

## 3. Nghiệm thu/pilot khi đã tới giai đoạn tương ứng

| Test/case | Revision/hash/ref do hệ thống ghi | Kết quả | Evidence | Việc chưa chạy hoặc ngoài scope |
|---|---|---|---|---|
| | | | | |

Không cần điền mọi A/F/U/R/SIM/AI trước SPEC. A17–A19 theo giai đoạn đo/pilot/review; A20/A21 kiểm các đường nhập/xuất/ghi tương ứng khi chúng được xây. Core schema PASS không thay semantic/geometry tests. AI không triển khai thì nhánh adapter không áp dụng; shared InputService/import và luồng offline vẫn phải thử.

## 4. Dữ liệu thực và profile nếu đã có

| Raw record / revision | Selection / profile revision | Quy tắc chọn và số mẫu thật | CALIBRATION / HELD_OUT_VERIFICATION / EXPLORATORY | Evidence giới hạn |
|---|---|---|---|---|
| | | | | |

Nếu chưa có dữ liệu hiện trường, ghi chưa có; tiếp tục công việc kỹ thuật phù hợp. Không dùng số demo để lấp mục này.

## 5. Kết quả và feedback có thể xem lại

| Run/Plan ref | Nguồn output solver | Viewer/image/video thực | JSON/XLSX export | Review/feedback và UID/group | Claim còn giới hạn |
|---|---|---|---|---|---|
| | | | | | |

Khoảng dư nếu báo phải đúng mode/phạm vi và đã trừ reserve/gap/clearance một lần. Không suy nguyên nhân unplaced khi chỉ có bằng chứng hết budget/chưa tìm thấy.

## 6. Delta cần thiết và quyết định bước tiếp

| Finding cụ thể | Bằng chứng | Sửa/thu hẹp tối thiểu | Test bị ảnh hưởng | Trạng thái |
|---|---|---|---|---|
| | | | | |

**Quyết định sau khi có evidence:** để trống đến khi kết luận; lựa chọn theo `03` là PROCEED_WITH_MVP, REVISE_LIMITED_SCOPE, TRY_ONE_FALLBACK hoặc USE_EXISTING_TOOL_OR_DEFER. Ghi lý do, phạm vi tiếp theo và quyền còn thiếu thực sự nếu có. Không thêm framework, nhiều engine hoặc gate tùy tiện để thay cho giải quyết blocker đã quan sát.

**Giới hạn chưa xác minh:** Windows mục tiêu, offline package, kết quả solver, profile đo, thao tác/đóng thật, AI adapter hoặc nội dung khác — chỉ ghi đúng tình trạng thực.

# Schema tham chiếu thực thi được — v4.3.1

**Cập nhật:** 19-11-2026. Patch này làm rõ semantic checks S02/trạng thái; bốn tệp schema được giữ nguyên.

Bốn schema dưới đây chính thức hóa **cấu trúc core `0.2.0` đã dùng trong v4.2**. Chúng là hợp đồng của ứng dụng, không phải format JSON mà upstream PackingSolver bảo đảm trả về. Core fixtures cũ được giữ nguyên; `hash_contract_version` vẫn là `v42-canonical-json-1`.

| Schema độc lập | Dữ liệu được kiểm |
|---|---|
| [job.schema.json](job.schema.json) | Job snapshot: container, cargo type/lô, UID, mode, goal và policy |
| [run.schema.json](run.schema.json) | RunRecord: nguồn Job, vòng đời, solver metadata và budget/seed |
| [plan.schema.json](plan.schema.json) | Plan: source, placements, unplaced, check rows, goal, trạng thái và hash |
| [replay.schema.json](replay.schema.json) | ReplayManifest: source, scene transform, steps/segments và path evidence |

Mỗi tệp dùng **JSON Schema Draft 2020-12**, chứa `$defs` riêng và chỉ dùng `$ref` bên trong chính tệp. Không cần tải schema từ Internet. `$id` có hậu tố `reference-v4.3-1` để nhận diện bộ tham chiếu; không phải thay đổi core `schema_version`.

## 1. Cách chạy và phạm vi kết quả

Từ thư mục gốc gói:

```bash
python qa/check_contracts.py
python qa/check_contracts.py --verbose
```

Script cần Python 3.10+ và thư viện `jsonschema` có Draft 2020-12; bản đã dùng để kiểm gói được ghi trong [qa/requirements.txt](../qa/requirements.txt). Thư viện phải có sẵn từ môi trường hoặc bộ dependency local đã chuẩn bị. Script **không tự cài**, không gọi mạng và không chạy solver. Nếu thiếu dependency, trả JSON `DEPENDENCY_MISSING`, exit code 2; không báo PASS hoặc giả vờ đã kiểm.

- Exit 0: các ca kiểm schema/vector tham chiếu đã chạy đạt.
- Exit 1: có ca kiểm không đạt; JSON chỉ rõ test và lỗi.
- Exit 2: lỗi thiết lập/đọc dữ liệu/dependency, chưa hoàn tất phép kiểm.

Script dùng phép kiểm tường minh, không phụ thuộc `assert`; chạy Python với `-O` không làm biến mất các ca âm. Cần phân biệt kết quả này với [QA fixtures ban đầu](../qa/README.md) và với nghiệm thu runtime/Windows ở [02](../02_ACCEPTANCE_AND_PILOT.md).

## 2. Schema kiểm cấu trúc, validator kiểm ý nghĩa

Schema từ chối version chưa hỗ trợ, trường critical bị thiếu, field ngoài hợp đồng, tên constraint sai, enum sai, vector sai độ dài, mm có phần lẻ, kg quá độ chính xác và MEASURED thiếu số đo. Các object được đóng bằng `additionalProperties:false`, kể cả object lồng nhau: không âm thầm bỏ qua một constraint viết sai tên.

Những phép kiểm sau **vẫn thuộc logic nghiệp vụ/hình học**:

- UID/cargo type duy nhất; tham chiếu tồn tại; required thuộc target; không xếp UID ngoài target.
- `GOAL01` tính lại từ Job + placements; trạng thái thành công không lấy từ cờ của solver.
- Required checks lấy từ core invariants + policy, không tin `required:false` trong candidate. Với `BOX_MODEL_FULL_BASE`, S01 là required kể cả input cố bỏ S01 khỏi danh sách. S02 required khi Job policy yêu cầu, kể cả còn thiếu giới hạn; optional không làm biến mất trạng thái/evidence. Không biến unknown strength thành PASS hoặc FAIL.
- Hash thực khớp nội dung; active ID/revision/hash khớp snapshot; nguồn, phiên bản và bằng chứng thực sự tồn tại.
- Bounds, overlap, gap, rotation/body/envelope, support, tải chồng, payload và khả năng solver tìm candidate.
- Door aperture có min < max và nằm trong container; path có dữ liệu/capability phù hợp nếu được yêu cầu.
- Replay UID/endpoints/segment liên tục/axis movement/aggregate status khớp Plan; không suy collision-free từ schema.

Ví dụ `plan_required_missing.json` **đạt schema nhưng GOAL01 thất bại** là hành vi đúng: schema phải biểu diễn được một kết quả không đạt. Tương tự, chuỗi 64 ký tự hex chưa chứng minh hash chính xác. `check_contracts.py` có một số predicate hữu hạn để minh họa các ranh giới này; chúng không phải validator sản phẩm đầy đủ.

Với S02, giới hạn chưa biết là NOT_CHECKED kể cả tải phía trên bằng 0; giới hạn đã biết bị vượt mới là FAIL. Tổng hợp S02 giữ evidence theo UID và ưu tiên FAIL, rồi ERROR, rồi NOT_CHECKED, rồi PASS. Ở cấp Plan, required FAIL ưu tiên FAILED; nếu chưa có FAIL nhưng thiếu required coverage hoặc required NOT_CHECKED/ERROR thì INCOMPLETE. Optional unknown vẫn hiện rõ dù các required checks đã đạt. Chi tiết và bảng quyết định ở [01 §8–9](../01_TECHNICAL_CONTRACT.md). Bộ tham chiếu không có ngoại lệ true N/A cho zero-load unknown và không giả PASS khi gặp required check ngoài phạm vi.

## 3. Các giới hạn của profile tham chiếu hiện hành

### Dữ liệu chuẩn hóa trước khi tạo snapshot

UI/import có thể nhận cách nhập thuận tiện, sau đó tạo dữ liệu canonical. Không bắt người dùng gõ UID/hash hoặc chuỗi kg ba chữ số. `gross_mass_kg` và payload canonical là decimal string như `"10.000"`; số hơn ba chữ số thập phân phải được xử lý rõ trước revision, không âm thầm làm tròn. Gross mass/payload phải dương. Với `max_weight_above_kg`, `"0.000"` là giới hạn đã khai báo bằng 0; `null` mới là chưa biết. Không dùng giá trị này thay cho giá trị kia.

JSON Schema coi `450.0` là một số nguyên theo giá trị. Tuy nhiên serializer của hợp đồng yêu cầu integer representation trước hash; script có ca riêng chứng minh cần chuẩn hóa/từ chối representation float ở lớp canonical. Không tuyên bố keyword `integer` tự giải quyết mọi khác biệt serialization giữa Python và JavaScript.

Timestamp dùng ISO-8601 có múi giờ. Schema kiểm hình dạng và `format:date-time`; runtime phải bật kiểm format/ngày lịch. Script bổ sung kiểm bằng thư viện chuẩn để không phụ thuộc optional date parser, và có ca ngày không tồn tại. Hiển thị ngày thân thiện với người dùng tách khỏi giá trị timestamp lưu trong snapshot.

### Nguồn dữ liệu thật và giả lập

| `source.kind` / `measurement_source.kind` | Ý nghĩa |
|---|---|
| `SYNTHETIC` | Dữ liệu tạo để thử hợp đồng; không phải số đo hoặc thiết bị thực |
| `MEASURED` | Số đo thực có bản ghi tham chiếu |
| `DECLARED` | Người dùng/đơn vị cung cấp khai báo hoặc ước lượng, chưa đổi thành số đo đã kiểm chứng |
| `DOCUMENTED` | Thông số trích tài liệu có nguồn/phiên bản, ví dụ tài liệu nhà sản xuất/carrier |

`measurement_source` giữ đúng bốn trường `kind`, `reference`, `sample_count`, `measured_at`; `profile_revision` vẫn thuộc cargo type. Nguồn MEASURED cần số mẫu dương và thời điểm đo; SYNTHETIC có thể dùng 0/null như fixture cũ. Container SYNTHETIC không được gắn `verified_for_real_unit:true`. Những điều kiện đó chỉ ngăn mâu thuẫn metadata hiển nhiên, không chứng minh bản ghi đo là thật. Các bảng đo/raw observations của v4.3 là support artifacts riêng, được tham chiếu qua các trường đang có.

### Phạm vi container, mục tiêu và policy

Profile này nhận container `kind=DRY` hoặc `DRY_TEST_FIXTURE`; tên 20DC/40HC hoặc thiết bị cụ thể thuộc ID/nguồn, không phải một capability mới. Door aperture **được phép bỏ trống hoặc null** khi chưa yêu cầu kiểm đường. Khi D01/D02 cần dùng cửa, logic capability phải yêu cầu hình học cửa thích hợp; không dùng schema để ép mọi Job khai dữ liệu đường đi ngoài MVP.

Giữ ba mode NOMINAL/MEASURED/CONSERVATIVE, hai goal CAN_ALL_FIT/BEST_FEASIBLE_PARTIAL, policy optional-count-then-nominal-volume-v1 và mô hình support/load hiện hành. MEASURED bắt buộc có `measured_outer_mm` dương. Thuộc tính reserve/physical bulge là hai mảng khác nhau. Unknown priority/support/capability bị từ chối để local xử lý bằng delta rõ ràng, không đổi âm thầm sang một phép tính khác.

Đây là **profile core được hỗ trợ có giới hạn**, không phải schema cho mọi ý tưởng tương lai. Khi probe chứng minh cần thêm field/policy, local cập nhật hợp đồng, schema và ca âm liên quan cùng nhau. Không mở `additionalProperties:true` toàn cục để né lỗi hoặc đưa field mới vào snapshot nhưng quên phạm vi hash. Không phát sinh vòng hỏi lại quyền cho mỗi field đã nằm trong phạm vi triển khai.

## 4. Metadata bằng chứng thuộc ứng dụng

| Đối tượng | `evidence_kind` được nhận | Ý nghĩa |
|---|---|---|
| RunRecord | `SYNTHETIC_HAND_AUTHORED` | Fixture viết tay: `run_state=DRAFT`, `solver=null` |
| RunRecord | `RUNTIME_EXECUTION` | Record của luồng runtime có solver name/version; DRAFT/RUNNING/ERROR không tự chứng minh đã có output |
| Plan | `SYNTHETIC_HAND_AUTHORED` | Layout fixture viết tay, có disclosure synthetic |
| Plan | `SOLVER_OUTPUT` | Candidate thực được adapter nhận và chuẩn hóa; không tự chứng minh valid/đủ required |
| ReplayManifest | `SYNTHETIC_HAND_AUTHORED` | Replay data từ fixture viết tay |
| ReplayManifest | `DERIVED_FROM_SOLVER_PLAN` | Replay do ứng dụng dựng từ Plan nguồn; không nói solver đã tìm đường bốc xếp |

Đây là enum metadata ứng dụng đề xuất cho v4.3; không gán là field hoặc kết luận upstream. Schema không thể chứng minh việc thực thi đã xảy ra chỉ từ một enum.

Run metadata runtime hỗ trợ solver `name`, `version`, và tùy chọn artifact SHA-256/source commit/API profile; options core là time budget và seed. Flags làm thay đổi khả thi vẫn phải suy từ Job policy theo file 01, không giấu trong một object options tự do để tránh revision/hash.

Path `PASS` hoặc `FAILED` cần method/model ID/geometry basis/checker version; `FAILED` cần danh sách UID/segment/reason bị lỗi; `ERROR` cần error code. Đây là yêu cầu ghi bằng chứng tối thiểu nếu module tùy chọn được xây. Chưa có checker thì `NOT_CHECKED`, method `none`, không buộc triển khai route chỉ để qua schema. Có đủ metadata vẫn chưa chứng minh đường đúng: việc kiểm thực, sequence attribution và giữ failure thuộc runtime.

## 5. Giá trị chuẩn để đối chiếu triển khai

[examples/contract_vectors.json](../examples/contract_vectors.json) chứa:

- Sáu signed rotations với reserve bất đối xứng, BODY origin, một local point, center và scene extents/center mong đợi.
- Bảy hash hiện có của Job/Plan fixtures; đảo thứ tự các array mang nghĩa tập không đổi hash.
- Revision đổi nhưng feasibility hash có thể giữ nguyên; kết quả cũ vẫn không tự trở thành current.
- UTF-8 tiếng Việt và hai chuỗi composed/decomposed; không âm thầm chuẩn hóa Unicode sau khi tạo snapshot.
- Phép cộng kg chính xác và ba công thức mode, đặc biệt không cộng phồng lần hai vào Measured.

Các rotation vectors dùng virtual Z khác 0 để kiểm phép đổi mặt, **không phải** ví dụ xếp chồng được hỗ trợ. Không lấy PASS phép biến đổi làm PASS `BOX_MODEL_FULL_BASE`.

Backend là nơi tạo hash chính. Frontend có thể nhận hash như định danh opaque; không cần xây thêm bộ hash JavaScript. Nếu thực sự có hai implementation, dùng cùng vectors để đối chiếu. Lần QA của gói chỉ chạy implementation Python và kiểm các giá trị mong đợi; **chưa chạy implementation JavaScript, renderer hay giao diện**. Tolerance scene ở vector chỉ dùng cho so số hiển thị, không nới bounds/gap của hình học mm.

[examples/strength_vectors_v431.json](../examples/strength_vectors_v431.json) bổ sung các ca semantic hữu hạn cho S02 và Plan reduction; đây là support artifact synthetic, không đổi core fixtures. Chạy `python -B qa/check_v431_strength.py` từ thư mục gốc: chỉ cần thư viện chuẩn, không chạy solver. Script này import evaluator trong `check_handoff.py`, vốn dùng assert cho một số phép kiểm; chạy với `-O` bị chặn bằng JSON INCOMPLETE, exit 2. Giới hạn đó khác với `check_contracts.py` ở §1. API evaluator hiện trả status string đồng nhất, có report evidence theo UID; caller phải so sánh `== "PASS"`/trạng thái cụ thể.

## 6. Cách local dùng ngay

Nạp schema tương ứng tại biên InputService/import/adapter, sau đó thực hiện semantic checks ở file 01; chỉ tạo snapshot/hash sau khi chuẩn hóa xong. Dùng fixtures để làm vertical slice, rồi thay bằng output solver thực và bằng chứng riêng. Không sao chép `qa/check_contracts.py` rồi coi đó là validator sản phẩm đã đủ: phạm vi của nó được liệt kê tường minh và kết quả PASS không thay các probe runtime ở file 02/03.

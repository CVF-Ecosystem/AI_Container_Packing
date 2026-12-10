# INDEPENDENT AUDIT — AI Container Packing Local Handoff v4.3

**Ngày đánh giá:** 2026-11-19  
**Input duy nhất được audit:** `AI_Container_Packing_Local_Handoff_v4_3_2026-11-18.zip` (người dùng cung cấp)  
**SHA-256 source ZIP:** `e7a5f6ac7fed43d2cdf119425e7e909cd17e182b071b88de4c247dade48c5b5a`  
**Trạng thái:** INDEPENDENT REVIEW / RECOMMENDATIONS — không sửa input, không phê duyệt BUILD, không xác nhận runtime đã hoạt động.  
**Kết luận:** **ACCEPT AS TECHNICAL REFERENCE WITH TARGETED FIXES**, chưa coi là `SPEC_LOCKED` hoặc `BUILD_AUTHORIZED`.

## I. Kết luận điều hành

V4.3 là cải thiện thực chất so với v4.1: không chỉ viết memo, mà đã đưa ra tám tài liệu hiện hành (`00`–`07`), bốn reference JSON Schema, dữ liệu/vectors kiểm chứng, QA runner, templates đo/pilot/field review và source archives. Kiến trúc nhỏ: 1 Dry, Python/official solver candidate, normalized immutable Job/Run/Plan/Replay, independent validator, UI 3D chuyển động theo output, AI tùy chọn. Những ranh giới kết quả digital/physical được mô tả khá tốt. **Nên tiếp nhận phần lớn nội dung, không nên viết lại hoặc thêm hệ thống mới.**

Các điểm có ý nghĩa nhất cần sửa/đóng trước khi triển khai product: **(1) xác nhận ranh giới thẩm quyền handoff; (2) chứng minh native solver thật sự tìm được plan thỏa body-support/goal sau repair; (3) chốt semantics tri-state strength check; (4) bổ sung security import/export cơ bản; (5) đo performance/UX trên workload đại diện; (6) chống lost update trên AI/agent proposal**.

## II. Phạm vi và bằng chứng đã thực hiện

**FACT đã tự kiểm:**
- ZIP chứa **70 file/entries**, gồm 69 file được liệt kê trong `PACKAGE_MANIFEST.json` cộng chính manifest. Manifest/QA đã được kiểm trực tiếp trong bản unpack riêng; không chạy hoặc sửa mã người dùng.
- Đã chạy `python -B qa/run_all.py` dưới Linux (log tái chạy: `/mnt/data/v43_qa_recheck.json`), Python hiện có và `jsonschema 4.26.0`: **EXIT 0 / PASS**; bốn bộ `check_handoff`, `check_contracts`, `check_result_examples`, `check_v43_package` đều PASS.
- Đã so sánh mọi tệp `archive/v4_1/` với `AI_Container_Packing_Complete_v4_1` đang có: **18/18 trùng byte** (17 tài liệu đánh số + README). ZIP lịch sử v4.2 có trong archive và bộ QA đã kiểm tính toàn vẹn.
- Đã đọc source `qa/check_handoff.py`, `qa/run_all.py`, `schemas/*.json`, các example jobs/plans/replay và tài liệu `00`–`07`.
- Kiểm chứng ngoài gói: PyPI có bản `packingsolver 0.1.1373` với `cp312-abi3-win_amd64` đăng **15/11/2026**: https://pypi.org/project/packingsolver/0.1.1373/ . Đây là sự tồn tại artifact, **không** phải nghiệm thu trên Windows.

**UNKNOWN chưa được chứng minh:** native solver thực sự solve fixture v4.3; mapping `copies_min`/rotation với artifact cài; khả năng tạo nghiệm thỏa `BOX_MODEL_FULL_BASE` mà không hậu kiểm loại sạch; UI/Three.js performance; offline Windows installer; ngữ nghĩa nhập/xuất qua runtime thật; QA security; dữ liệu/quan sát hiện trường; lợi ích thời gian đối chiếu quy trình cũ.

**Giới hạn phương pháp:** Đây là *document/source review*, không phải security pentest, benchmark solver, UI review hay pilot. QA có chủ đích là kiểm reference fixtures, không phải validator sản phẩm.

## III. Những phần nên GIỮ (chấp nhận định hướng)

| ID | Finding | Bằng chứng | Quyết định |
|---|---|---|---|
| K01 | Bắt đầu từ tác vụ thực tế và không đánh đồng fill rate với loadability | `00` §1–2, `02` §1, `07` §1 | **KEEP** |
| K02 | Một vertical slice từ solver đến viewer/export trước khi mở rộng | `00` §7, `03` bước A–E | **KEEP — M1 trước** |
| K03 | Phân biệt physical BODY, virtual reserve, wall clearance và gap | `01` §3–5, `07` §3 | **KEEP** |
| K04 | Measured không cộng physical bulge hai lần; max-sample không là bảo đảm toàn lô | `06` §2–4 | **KEEP** |
| K05 | UID/lot, required/target và GOAL01 tách khỏi trạng thái solver | `01` §2,6,8–9 | **KEEP** |
| K06 | Native SEARCH khác CHECK/REPAIR; post-validation không bảo đảm solver tìm được candidate | `01` §7 | **KEEP — gate thực nghiệm** |
| K07 | Replay là chuyển động cargo từ staging tới placement; route unverified phải nói unverified | `04` §5–9, `02` A12–A13 | **KEEP** |
| K08 | AI optional; GUI và agent cùng InputService, versioned patch, fallback offline | `04` §2–3 | **KEEP** |
| K09 | Calibration/held-out pilot và sheet review cho người đóng hàng | `06` §5–6, `02` A18–A19 | **KEEP** |
| K10 | Evidence có giới hạn, không biến PASS hồ sơ thành PASS sản phẩm | `qa/QA_REPORT.md`, `README.md` | **KEEP** |

## IV. Findings cần xử lý độc lập

### F01 — P0 / Permission provenance: Handoff không được tự biến thành Work Order

**FACT:** `LOCAL_AGENT_START_HERE.txt` được viết ở ngôi người dùng: “Tôi giao gói ... để bạn tiếp tục ở môi trường local”, rồi chỉ thị M1 → M2 → M3. `00` §6 và `03` §2 lại yêu cầu local kiểm CVF thật và quyền của phiên thực tế. Hai đoạn giảm rủi ro nhưng không thay thế bằng chứng user đã trực tiếp ban quyền BUILD. Đây là nội dung do agent khác soạn trong ZIP, không phải bản thân hành động user phê duyệt.

**Rủi ro:** local agent có thể hiểu template này là instruction từ người dùng và bắt đầu product BUILD chỉ vì đọc ZIP. CVF phân biệt DESIGN, SPEC, WORK ORDER, BUILD; hành động được phép phải được xác minh ở môi trường local.

**PROPOSAL:** đổi nhãn `LOCAL_AGENT_START_HERE.txt` thành **DRAFT HANDOFF MESSAGE — FOR USER REVIEW**, thêm một dòng: “This document does not grant new permissions; verify actual active Work Order/approval before product edits.” Cho phép read-only review và bounded probe theo quyền thực; không đòi thêm các gate vi mô nếu quyền đã có. **Không cần dựng orchestrator/gate tool mới.**

### F02 — P0 / Native solver feasibility vẫn là điểm quyết định sản phẩm

**FACT:** `01` §7 thừa nhận `BOX_MODEL_FULL_BASE` trên physical BODY chưa được chứng minh có trong native SEARCH; equilibrium upstream có thể chạy trên `solver envelope`, repair có thể bỏ required carton. `02` P01–P05 có probe phù hợp.

**Rủi ro:** adapter tích hợp thành công nhưng đa số candidate bị validator loại do hỗ trợ body hoặc thiếu required, khiến sản phẩm không hữu ích dù code/test schema PASS.

**PROPOSAL:** áp GO/NO-GO M1 dựa trên *fixture biết có layout hợp lệ* có stacked body, gap, bulge, same-SKU/different-lot, required + optional. Đo candidate được solver trả, tỉ lệ/điểm loại bởi validator, thời gian và số lần retry. Nếu chỉ hậu kiểm từ chối, thu hẹp profile rõ hoặc thử đúng một fallback; **không** tự hạ S01/S02 để nâng fill.

### F03 — P1 / `S02` tri-state có độ lệch giữa hợp đồng và QA tham chiếu

**FACT + REPRODUCED:** `02` A05 và `01` §8 quy định thiếu sức chịu tải thì `NOT_CHECKED` hoặc `NOT_APPLICABLE` có lý do; required thiếu evidence làm Plan `INCOMPLETE` (trừ khi check khác FAIL). Nhưng `qa/check_handoff.py::computed_checks()` tính `S02` bằng boolean `max_weight_above_kg is not None and ...`, trong khi fixture harness bắt mỗi required row thành `PASS` hoặc `FAIL`.

**Ca thử độc lập:** lấy `job_measured.json` + `plan_measured.json` mà **mọi placed UID có z=0**, thay `max_weight_above_kg` của TYPE-A thành `null` và cập nhật job hash; `S01=True`, `S02=False`. Reference QA không có trạng thái `NOT_CHECKED` dù không có kiện nào đặt trên TYPE-A.

**Đánh giá chính xác:** đây là **giới hạn/độ lệch của test harness**, chưa chứng minh lỗi runtime (runtime chưa tồn tại). `qa/README.md` đã nói harness không là production validator. Vẫn nên sửa trước khi dùng QA như reference.

**PROPOSAL:** thêm ma trận S02: (a) không có load above, unknown strength: `NOT_APPLICABLE` nếu policy định nghĩa rõ; (b) có load above và không biết strength: `NOT_CHECKED`; (c) biết strength, below limit PASS; (d) biết strength, above limit FAIL; (e) S02 required và NOT_CHECKED → Plan INCOMPLETE. Tách check trạng thái khỏi boolean fixture, giữ `S01` độc lập.

### F04 — P1 / Optimistic concurrency cho AI proposal thiếu expected hash

**FACT:** `04` §2.2 định nghĩa `UpdateProposal` gồm `expected_job_id`, `expected_job_revision`, patch, actor, reason. Đồng thời `01` §9 yêu cầu active currentness khớp ba yếu tố id+revision+hash. Proposal chưa có `expected_job_hash`.

**INFERENCE:** nếu có hai snapshot/nhánh từ nguồn khác cùng `job_id`+`revision`, patch có nguy cơ dựa trên nội dung cũ. Trường hợp local single-writer và revision đơn điệu được bảo đảm thì có thể không xảy ra; invariant chưa được chứng minh.

**PROPOSAL:** thêm `expected_job_hash` **hoặc** formalize single-writer monotonic revision/CAS transaction, và kiểm lỗi `STALE_PROPOSAL` bằng ca âm. Đây là interface enhancement, **không bắt xây MCP/LLM provider ngay**.

### F05 — P1 / Security import/export thiếu acceptance riêng

**FACT:** hợp đồng đã coi CSV/SKU/agent output là dữ liệu không tin cậy (`04` §3). `02` A14 kiểm parity JSON/CSV/XLSX, nhưng không thấy test chống **CSV/Excel formula injection**, import file độc hại/quá lớn, path traversal nếu sau này dùng CLI/loopback. Không tìm thấy chính sách escape Excel formula trong tài liệu hiện hành.

**PROPOSAL:** A20 ngắn: tên SKU/lot bắt đầu `=`, `+`, `-`, `@` phải được xuất thành text không thực thi formula trong CSV/XLSX; thử round-trip vẫn bảo toàn giá trị hiển thị. Hạn chế dung lượng/hàng/cột import; xử lý lỗi XLSX/CSV hỏng không làm hỏng Job hiện tại; không mở URL hoặc path do tên hàng nhập vào. Khi thêm external adapter, kiểm quyền mutate và bounded payload.

**Lưu ý:** chưa phát hiện một lỗ hổng đang khai thác, vì chưa có implementation. Đây là *thiếu acceptance security*, không phải CVE đã xác nhận.

### F06 — P1 / M1 chỉ có 5–20 kiện; chưa có workload đại diện để chọn UX/solver

**FACT:** `03` bước A chọn 5–20 kiện cho slice; `02` A16 chỉ yêu cầu 500–1000 nếu có ý nghĩa và không áp ngưỡng mặc định. Hợp lý cho probe nhưng chưa đủ khẳng định giúp lập kế hoạch lô carton thật.

**PROPOSAL:** giữ M1 5–20; trước MVP acceptance xác định tối thiểu **1 bộ dữ liệu đại diện** (SKU, lượng kiện, kích thước/phồng) và 1 stress case phù hợp người dùng. Đo time-to-review, solve timeout, UI FPS/chậm khi Play/Step, memory, cancel và độ hữu ích. Không buộc mọi case dưới 2 giây hoặc fill ≥90%; chốt target bằng quan sát thực tế.

### F07 — P1 / UI evidence presentation vẫn cần thực thi và kiểm trên người thật

**FACT:** `04`/`07` định nghĩa “đã đủ hàng chưa”, reasons với scope/evidence, per-UID 3D, margin cho hàng xác định/N/A; A12/A16 là acceptance tốt. `qa/QA_REPORT.md` đánh dấu UI/Windows/sheet thực là NOT_RUN.

**PROPOSAL:** ở M1 dùng một scene từ **actual solver output** (không chỉ hand-authored fixture), ghi clip Play/Next/Previous/Reset và đối chiếu UID/xyz/orientation với JSON/CSV. UI phải nói rõ `PRESENTATION_ORDER` khác `VERIFIED_LOADING_PATH`. Ở M2 thử người dùng nhập 5 SKU và đọc lý do loại; cải tiến copy/UX từ evidence. Không thiết kế simulation vật lý/Blender trong MVP.

### F08 — P1 / Core schema 0.2.0 có thể bị hiểu là frozen implementation

**FACT:** schemas và hash version đã nhất quán trong gói, nhưng runtime parser/adapters mới là một việc phải xây. `00` gọi là phạm vi hiện hành, các file khác gọi technical contract. `01` §12 cho phép probe/limited delta.

**PROPOSAL:** coi `0.2.0` là **reference contract để thử M1**, không tự tuyên bố API/serialization đã production-stable. Nếu probe phát hiện mismatch, lập SPEC delta nêu case regression và migration, sửa có kiểm soát; tránh nhân đôi canonicalization ở frontend hoặc xây framework versioning mới.

### F09 — P2 / Package nặng do lưu lịch sử lồng nhau

**FACT:** 70 entries gồm cả `archive/v4_2/*.zip` và toàn bộ `archive/v4_1/`; `README` và `LOCAL_AGENT_START_HERE` đã chỉ đọc file hiện hành, giảm rủi ro. Tuy nhiên nếu agent tự đọc recursive có thể dùng nhiều context cho nội dung hết hiệu lực.

**PROPOSAL:** giữ bản đầy đủ làm kho bằng chứng, nhưng delivery cho local có `START_HERE`/`current/` ngắn và `archive/` là on-demand; ghi rõ không quét toàn bộ archives mặc định. Không cần xóa lịch sử hoặc làm tài liệu mới đồ sộ.

### F10 — P2 / Evidence metadata cần tách nhãn solver-run với synthetic

**FACT:** `examples/plan_measured.json` có `plan_validation=VALIDATED_DECLARED_CHECKS` nhưng `evidence_kind=SYNTHETIC_HAND_AUTHORED`, `run_state=DRAFT`, `solver=null`; schema hợp lệ trong ngữ cảnh fixture. `01`/`04` đã giải thích metadata rõ.

**PROPOSAL:** Khi xây UI, *success summary* phải cân nhắc đồng thời `evidence_kind` và `run_state`/candidate provenance. Không trình bày plan hand-authored đã PASS checks như “solver đã tìm được”; timeout có incumbent thực đã validate cần nhãn riêng. Đây là test UI/adapter, không yêu cầu đổi fixture.

## V. Khuyến nghị tối thiểu trước và trong handoff

### Trước khi chuyển Local Agent làm product build
1. **Cập nhật quyền:** biến `LOCAL_AGENT_START_HERE.txt` thành **draft handoff**, giữ check CVF Work Order/actual permission. Không xin lại quyền đã được cấp rõ.
2. **Cập nhật reference QA:** thêm test trạng thái `S02` missing strength/optional vs required và test không “khống” SUCCESS từ synthetic. Chấp nhận patch nhỏ nếu local giải thích được.
3. **Thêm vài negative tests bảo mật:** CSV/XLSX formula-as-text, import corrupt/oversize và stale proposal.
4. **Chốt workload pilot thực dụng:** một small fixture, một job đại diện, nguồn/thiếu số đo rõ. Không cần đợi dữ liệu thật để bắt đầu bounded probe.

### Gate thực nghiệm M1 (không phải phase mới)
- Native binary cài/solve được trên environment đã ghi; Python/wheel provenance được pin; Windows NOT_RUN nếu chưa chạy.
- Kết quả solver thật qua adapter rồi validator; chỉ `GOAL01 + required checks` đúng mới là accepted result.
- Ít nhất một stacked/support fixture khả thi thực nghiệm, một case fail có căn cứ; nếu chưa đủ, khoanh PROFILE_UNSUPPORTED hoặc fallback có điều kiện.
- Viewer Play/Step từ chính result đó; export JSON/CSV/XLSX parity; stale snapshot/timeout không báo thành công giả.
- Các kết luận `OPERATIONAL_SAFETY_NOT_CERTIFIED` và `UNVERIFIED_LOADING_PATH` còn hiển thị rõ.

### Sau M1
- M2: measurement selection, reasons UX, margin scope/N/A, XLSX review; không thêm mode.
- M3: pilot measurement và held-out verification; không lấy ca calibration làm proof độc lập.
- AI: giữ `ApplicationPort` chung; chỉ thêm transport/provider thật khi có nhu cầu, authority+data disclosure rõ. Không mở cloud route mặc định.

## VI. So sánh với v4.1

| Chủ đề | v4.1 | v4.3 | Đánh giá |
|---|---|---|---|
| Quyền theo CVF | Proposed gating | Quy tắc probe/product/release và handoff có điều kiện | Cải thiện nhưng `START_HERE` cần nhãn draft |
| Hợp đồng dữ liệu | Conceptual examples | Bốn schemas + synthetic fixtures + hash | Tiến bộ rõ, không đồng nhất với runtime validation |
| Practical Packing | Tách nominal/measured/conservative | Chi tiết BODY/reserve/gap, support, margin | Giải quyết nhiều ambiguity thực |
| Solver | Official candidate | Objective/copies_min, SEARCH/CHECK/REPAIR, pin wheel | Tốt; blocker còn native feasibility |
| 3D | Data-driven requirement | Signed rotations, transform, replay and state machine | Tốt; animation runtime chưa chạy |
| AI | Optional contract | InputService patch/version/fallback, transport on demand | Tốt; thêm expected hash hoặc CAS invariant |
| Field feedback | Pilot overview | Observations, selection record, held-out, XLSX sheet | Hữu ích, vẫn cần dữ liệu thật |

## VII. Quyết định đề nghị cho người dùng

**CHẤP NHẬN v4.3 làm nền tài liệu/technical reference, với các patch nhỏ F01–F06, F10 trước nghiệm thu sản phẩm.** Không cần một nghiên cứu toàn bộ repo khác, một QA framework thứ hai, AI router, Blender runtime, hoặc thay kiến trúc core. Người dùng/local agent quyết định cuối về scope SPEC/Work Order và implementation.

**Mức độ chắc chắn:**
- HIGH: gói/manifest/test harness đã tự kiểm, bảo tồn v4.1; source của các findings; Windows wheel trên PyPI.
- MEDIUM: các gaps về semantics/UX/authority do đọc contract và negative test S02.
- UNKNOWN: native solver integration, Windows install, UI actual playback, physical carton loading và cost/benefit.

## VIII. Các đường dẫn bằng chứng trong ZIP

- `README.md`, `00_CURRENT_MVP_BASELINE.md` — scope / priority.
- `01_TECHNICAL_CONTRACT.md` §3–10 — geometry, objectives, validator, version.
- `02_ACCEPTANCE_AND_PILOT.md` P01–P06, A01–A19 — planned tests.
- `03_LOCAL_AGENT_HANDOFF.md` §§2,4–7 — local probe scope.
- `04_AI_AND_3D_CONTRACT.md` §§2–9 — concurrency, AI, motion/path.
- `05_AUDIT_RESOLUTION_AND_SOURCES.md` — source and finding trace.
- `06_MEASUREMENT_AND_FIELD_REVIEW.md`, `07_RESULT_PRESENTATION_AND_MARGIN.md` — field data & UX.
- `qa/QA_REPORT.md`, `qa/check_handoff.py`, `qa/check_contracts.py`, `qa/run_all.py` — QA scope.
- `examples/job_measured.json`, `examples/plan_measured.json` — independently tested strength-unknown case.
- External: https://pypi.org/project/packingsolver/0.1.1373/ .

*Report prepared for independent rebuttal and local-agent handoff; **does not** modify the user's v4.3 ZIP or approve production BUILD.*

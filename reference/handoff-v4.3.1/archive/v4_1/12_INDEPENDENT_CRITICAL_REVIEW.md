# Independent Critical Review — AI Container Packing MVP v3

**Ngày review:** 2026-11-18  
**Source under review:** `AI_Container_Packing_Research_Complete_v3_2026-11-17.zip`, 12 Markdown files (01–11 + README), kiểm tra bản mounted tại `/mnt/data/AI_Container_Packing_Complete_v3/`.  
**Trạng thái:** INDEPENDENT REVIEW / DESIGN-DELTA PROPOSAL; **không sửa ZIP gốc, không phê duyệt BUILD**.

## 1. Executive verdict

**Giữ hướng đi, nhưng chưa SPEC-lock.** Package v3 thành công ở việc giữ product intent: sai số carton thực tế, 85/90/98% chỉ là kinh nghiệm vận hành, nguồn preset, independent checks và giới hạn an toàn. Source audit cũng đủ căn cứ để **ưu tiên probe official `fontanf/packingsolver`**, chứ chưa đủ để chọn mặc định cho release. 

**Điểm thiếu cốt lõi**: hiện đang mô tả một công cụ *tìm layout 3D*, trong khi người dùng cần *quyết định kế hoạch giao/đóng container* — đó là hai mục tiêu liên quan nhưng khác nhau. Fill cao không bảo đảm đủ đơn hàng; layout trong lòng container không bảo đảm đưa hàng qua cửa, không cản trở thao tác, hoặc phù hợp giới hạn từng thiết bị.

**Nhận định độc lập:** Bản v3 tương đối hoàn thiện như **Research & Concept Baseline**, nhưng chưa là **Implementation SPEC**. Không thêm AI/GA/RL, không thêm nhiều solver adapters trước khi gỡ các gap P0.

## 2. Điểm mạnh nên giữ

1. **User-origin vs Research/Proposal/Unknown:** files 05, 09, 10, 11 lưu đủ phần lớn ý nghĩa của tài liệu lịch sử, không tự biến các lựa chọn công nghệ cũ thành scope bắt buộc.
2. **Practical Envelope:** file 06 mô hình hóa đúng `nominal + per-side bulging`, phân biệt gap và wall clearance, không nhầm fill % danh nghĩa và không gian cần chiếm.
3. **Independent Validator:** files 02–03 có check identity/UID, half-open AABB, payload, stale job, `NOT_CHECKED` và khoảng 22 fixtures nền tảng.
4. **Solver research:** file 01 phân biệt official Python vs unofficial binding; upstream stability là cơ học vật rắn/LP chứ không phải crush-test hay chứng nhận vận tải.
5. **CVF separation:** files 04/08 không biến CVF thành solver orchestrator; quyền BUILD phải qua gate.
6. **Playback có trách nhiệm:** files 07/10 phân biệt demonstration vs actual loading sequence; không nên xóa tính năng Play/Step, nhưng cần đúng tên.

## 3. Findings / corrections theo độ ưu tiên

### P0-01 — Chưa chốt mục tiêu nghiệp vụ trước objective solver

- **Evidence package:** `02_TECHNICAL_BLUEPRINT.md` §Solver adapter chọn `knapsack` cho một container và nói ưu tiên volume; `03_DECISION_AND_ACCEPTANCE.md` so quality bằng nominal fill.
- **Risk:** Solver có thể bỏ hàng bắt buộc hoặc hàng theo order/priority để giữ fill cao, tạo phương án không dùng được. `N_unpacked=0 if possible` từ brief cũ không chỉ là optimization metric; nó biểu đạt ưu tiên đủ lô hàng khi khả thi.
- **PROPOSAL:** Định nghĩa 2 bài toán người dùng hiểu được:
  - `CAN_ALL_FIT?`: ưu tiên xếp **toàn bộ required units**. Nếu không tìm được trong time budget, báo `NOT_FOUND_IN_BUDGET`, không kết luận vô nghiệm.
  - `BEST_FEASIBLE_PARTIAL`: khi tất cả không vào, tối ưu trên tập được phép bỏ theo chính sách SKU/order/priority, rồi mới cân nhắc fill hoặc weight balance.
  - Không gán `profit = volume` như chiến lược mặc định cho mọi lô; đánh giá lexicographic objective hoặc nhiều pass phù hợp API thực nghiệm.
- **Acceptance:** cùng input có một kiện required rất nhỏ: hệ thống không tự bỏ kiện required để đổi lấy fill cao hơn; báo lý do và phương án khả thi nếu solver tìm thấy.

### P0-02 — Solver-native constraint coverage chưa đủ cho Reefer/zones/đường vào

- **Evidence source:** official `include/packingsolver/box/instance_builder.hpp` có static stability, resource/weight API, **không thấy phương thức `add_defect`**; repo có `add_defect` cho `rectangle`/`boxstacks` nhưng chưa chứng minh arbitrary 3D obstacles trong `box`. File 02 dựa vào independent post-validator để kiểm forbidden zones; file 01 lại đưa Reefer vào phạm vi presets.
- **Risk:** Solver chỉ sinh ứng viên đè lên vùng cấm. Validator phát hiện và loại nhưng **không tự tạo phương án thay thế**; có thể gây repeated solve failures hoặc kết luận thiếu hàng sai.
- **PROPOSAL:** lập `Constraint Enforcement Matrix` cho từng constraint với: `enforced_in_solver | conservatively_encoded | post_checked_only | unsupported`, nguồn và fixture. Nếu required constraint là post-checked-only mà thường xuyên bị vi phạm: **đừng tuyên bố chế độ đó supported**. Chọn Dry rectangular pilot trước; Reefer optimize phải đạt gate riêng (native geometry, conservative usable-space model có thể chứng minh, hoặc engine khác đã benchmark). **Chỉ postvalidate không đủ làm giải pháp tổng quát.**
- **Acceptance:** một no-load-zone ở giữa container được kiểm bằng fixture: nếu trả kế hoạch valid thì phải không overlap zone; nếu engine không có khả năng tìm layout hợp lệ, UI phải nêu giới hạn rõ, không nói đã tối ưu Reefer.

### P0-03 — Thiếu cơ chế quản trị chất lượng kích thước carton thực tế

- **Evidence:** file 06 có 3 mode Nominal/Measured/Conservative nhưng chưa định nghĩa dữ liệu mẫu, measurement uncertainty và cách chọn thông số khi carton không đều.
- **Risk:** dùng `+10 mm each side` làm default cho mọi SKU có thể vừa bảo thủ quá mức vừa thiếu an toàn; hàng phồng theo chiều cao, theo lô và hướng chịu lực khác nhau.
- **PROPOSAL:** `CargoMeasurementProfile`: SKU/batch, declared dims, measured max hoặc phân vị chọn theo chính sách, số mẫu, ngày đo, điều kiện đóng gói, mode, allowance từng mặt, nguồn, confidence. **Không đặt confidence % giả nếu không có dữ liệu.** Chính sách `unknown measurement = WARN/BLOCK` tùy pilot, không âm thầm mặc định `0`.
- **Acceptance:** hai lô cùng SKU nhưng có profile đo khác cho ra job_hash/eff dims khác; orientation quay cả allowance theo local axes; không double-count gap.

### P0-04 — Giới hạn an toàn chưa chuyển thành scope release rõ ràng

- **Evidence:** files 01/02/06 phân biệt geometry vs actual loadability; nhưng v3 đồng thời đề xuất `PackingResult`, bảng triển khai và playback cho đội hiện trường.
- **Risk:** người dùng hiểu kết quả như chỉ dẫn đóng hàng đã kiểm tra vật lý; sai lệch door, path, floor strength, CoG, carton crushing, lashing, reefer airflow.
- **PROPOSAL:** Định nghĩa **Release Claim Contract**: “layout proposal / geometric validation only”, check coverage bắt buộc, báo cáo field-use có watermark `UNVERIFIED_LOADING_PATH`, không có cụm `SAFE_TO_LOAD`, `CERTIFIED` hoặc `LOADING_SEQUENCE_VALID` trừ khi đã chứng minh. Đặt cụm từ này ở viewer, PDF, Excel metadata và JSON.
- **Acceptance:** export không thể thiếu policy/status/source và limitation label; riêng Reel/Step là demonstration replay.

### P1-05 — Data/API spec có tên class nhưng thiếu ví dụ JSON + error contracts

- **Evidence:** file 02 mới là bullets về `ContainerSpec`, `CargoUnit`, `Placement`; chưa có JSON Schema/fixtures cho 1 input/1 output; các phiên bản orientation/units còn mô tả bằng lời.
- **Risk:** Local Agent tự diễn giải UID expansion, đổi mm↔m, kg↔unit solver, rotate allowance, transform trục cửa; gây lỗi viewer/report khó phát hiện.
- **PROPOSAL:** **1 schema** cho `Job`, `NormalizedJob`, `SolverCandidate`, `ValidatedPlan`, `RunRecord`, mỗi cái chỉ gồm field thực sự cần, có 2 bản JSON example và test roundtrip; canonical coordinate door-left-floor; declare `front/back`/door plane, item local axes and per-side allowance transform, weight units; hash xác định dữ liệu ảnh hưởng feasibility. Đừng tự thiết kế API quá sớm ngoài pilot.
- **New high-impact source finding:** official `python/tests/test_box.py::test_add_item_type_defaults` kiểm tra **weight mặc định bằng item volume**; domain adapter phải truyền **explicit real cargo kg**, không để native default giả làm weight vật lý.

### P1-06 — Lẫn trạng thái *engine* và trạng thái *validation*

- **Evidence:** file 07 dùng `RUNNING`, `FAILED`, `GEOMETRY_VALID`, `POLICY_VALID` trong cùng nhóm; file 01 có constraint `ERROR`, file 06 liệt kê thiếu `ERROR`.
- **Risk:** crash hay timeout lẫn với plan invalid; stale plan cũ vẫn hiển thị như kết quả mới; `POLICY_VALID` dễ thành green badge được hiểu là safe.
- **PROPOSAL:** Tách `run_state = DRAFT|RUNNING|COMPLETED|TIMEOUT|CANCELED|ERROR`; `plan_validation = VALIDATED_DECLARED_CHECKS|FAILED|INCOMPLETE|STALE`; mỗi constraint `PASS|FAIL|NOT_CHECKED|NOT_APPLICABLE|ERROR`. `OPERATIONAL_SAFETY_NOT_CERTIFIED` là disclosure thường trực, không phải boolean tổng hợp.

### P1-07 — Test v3 nặng technical correctness, nhẹ business value

- **Evidence:** file 03 có 22 geometry/integrity fixtures; định lượng cuối hồ sơ không có baseline thời gian planning thực tế hoặc outcome sau actual loading.
- **PROPOSAL:** thực hiện **paired pilot** trên 3–5 lô historical/synthetic đã scrubbed, cùng constraints và cùng nhân sự; đo:
  - `time_to_first_reviewable_plan` và `time_to_final_export` (so baseline thủ công), số lần sửa plan;
  - required-units placed, nominal fill, effective clearance, unplaced reason fidelity;
  - tỷ lệ check `PASS/NOT_CHECKED`, số reject do validator, số điều chỉnh thủ công;
  - đối chiếu theo kế hoạch thực tế/measurement nếu có, nhưng không nhận công của phần mềm cho một load thực nếu dữ liệu khác.
- **Bổ sung:** run times p50/p95; UX first-user scenario; confidence/vùng cấm/CoG; ít nhất một case packing bị post-validator loại và tìm fallback.

### P1-08 — Nhiều mức ưu tiên nhưng chưa có release slices cụ thể

- **Evidence:** file 05 đưa Dry/Reefer/20/40/45 và 3D/Export trong scope; file 10 vẫn giữ PDF/Play-Step là desired; file 08 M2/M3 chưa giới hạn tính năng.
- **PROPOSAL:** chốt ba mức rõ:
  1. **MVP Pilot (must):** 1 loại Dry cont có thông số nguồn/override; rectangular cartons; nominal/measured/conservative; all-fit/best-partial intent; native solver+validator; basic 3D; JSON/CSV/XLSX; comparison 2 runs; offline Windows pilot.
  2. **MVP+ (conditional):** PDF, step-playback/demo, thêm Dry presets, better explanation, editable presets; nếu UI evidence chứng minh có ích, có thể kéo tính năng cụ thể lên MVP.
  3. **Post-MVP:** Reefer with real restricted geometry, verified loading path, manual 3D edit, pallets, multi-container, WMS/TOS, AI learning, GPU.
- **Trade-off:** nếu Reefer là tình huống số 1 của user, phải đổi pilot/swap solver gate chứ không âm thầm defer. Hiện chưa có xác nhận pilot, nên đây chỉ là recommendation.

### P1-09 — Quá phụ thuộc vào một solver trong quyết định kiến trúc

- **Evidence:** file 01 gọi official solver `PREFERRED` và “decision-ready source level”, trong khi benchmark, wheel install, stability path reliability, quality on measured cartons chưa chạy.
- **PROPOSAL:** giữ **one thin solver port** + một implementation trước; ưu tiên official chỉ như **conditional candidate**. Không tạo orchestration multi-solver. Test objective mismatch, optional weights, build/install, zone coverage, stability repair. Có fallback native library/commercial no-build khi chi phí không xứng lợi ích; xác định stop criteria.

### P2-10 — Một số phạm vi mở rộng gây nhiễu

- Không làm default GA/SA/OR-Tools/AI Auto Mode/LLM/GPU, database history, GLTF, provider routing, camera/TOS/WMS, generic container family engine; đã defer hợp lý trong file 11.
- PDF và Play/Step có giá trị đào tạo, nhưng chưa bắt buộc cho pilot nếu chưa có thử nghiệm người dùng. Một mô phỏng đẹp nhưng phát lại *solver output order* không phản ánh đường đi từ cửa thì phải được đánh dấu demonstrative.
- Một số câu “source-level decision-ready” nên đổi thành `READY FOR TARGETED PROBES`, không gọi là ready-for-build.

## 4. Target operating model đề xuất (không overengineering)

```text
User cargo + measurements + container instance
  → Validate input & provenance
  → Canonical Job + explicit intent (all-fit / best-partial)
  → Practical envelope normalization
  → Solver capability gate (can it enforce required constraints?)
  → Candidate engine in isolated process (bounded time)
  → Independent validator (geometry, UID, payload, policy)
  → Result with coverage & limitations
  → Compare / Inspect 3D / Export (same normalized placements)
  → Optional field feedback (after pilot; not assumed accurate)
```

**Không xây:** job scheduler, AI manager, multi-solver orchestration, generic physics engine, policy runtime ở trong app. CVF lo governance của quá trình phát triển; policy packing thuộc application domain.

## 5. Decision gates (ưu tiên evidence)

| Gate | Điều kiện GO | Nếu không đạt |
|---|---|---|
| G0 Product scope | Pilot, cargo patterns, required-vs-optional, end-user jobs rõ | SPEC hold |
| G1 Engine contract | Official Python trên Windows, explicit mass, native stability; required constraints không bị bỏ qua | Compare alternative/fallback; limit scope |
| G2 Practical | Dung sai theo SKU/batch, rotation/clearance tested, source container xác định | Planning-only/draft, không operational claim |
| G3 Integrity | Không accepted invalid UID/geometry/weight; `NOT_CHECKED` rõ; crash/stale đúng | No-go |
| G4 Usefulness | Operator hoàn thành task; giảm thời gian hoặc tăng chất lượng so baseline ở lô pilot | Revise UX/approach; consider no-build |
| G5 Packaging | Windows offline, pin/dependency review, clean install, reliable cancellation | Re-scope installer or defer |

## 6. Additional regression fixtures (candidates, NOT new approved DoD)

| ID | Test | Expected outcome |
|---|---|---|
| R34 | Required tiny carton vs larger optional cartons | No silent drop of required cargo for fill |
| R35 | Solver cannot find all cargo within budget | `NOT_FOUND_IN_BUDGET`, not `PROVEN_INFEASIBLE` |
| R36 | Unequal per-side bulging + rotation | All six faces mapped correctly; not double-added |
| R37 | Interior forbidden cuboid zone unsupported natively | No false claim of native enforcement; reject or limit mode |
| R38 | Playback sequence differs from feasible door entry | `UNVERIFIED_LOADING_PATH` and no field instruction claim |
| R39 | Missing mass in upstream builder | No native volume-as-weight fallback accepted as real kg |
| R40 | Invalid carton dimension / unit mix | Input rejected with correct row and field |
| R41 | Change container source / measurement profile after solve | Old result stale; new job hash |
| R42 | Export source coverage / constraints / run failure | Cannot emit false `SAFE_TO_LOAD`; provenance preserved |
| R43 | Re-run same job with different objective | Distinct run metadata, comparator retains previous solution |
| R44 | Required constraint absent from selected solver | Fail gate / NOT_CHECKED; cannot reach declared-validated status |
| R45 | Off-center heavy cargo, high floor load | Metric warning; not independently certified without equipment limits |
| R46 | UI render 500–1000 cartons on target PC | Measured interaction/memory, no arbitrary guessed threshold |

`R34–R46` do not pretend to be gaps in the original numbered sequence (original F01–F22 + U23–U33 are separate numbering sets).

## 7. SPEC delta shortlist for Local Agent (review only)

Proposed files/sections **to draft after user agreement**, not an authorization to modify the repo:

1. `PRODUCT_DECISION_RULES.md`: all-fit/partial intent, required/optional, priority, tie-breaking, explanation of unplaced.
2. `CONSTRAINT_ENFORCEMENT_MATRIX.md`: native/encoded/post-only/unsupported + gate; explicit Dry vs Reefer.
3. `MEASUREMENT_PROFILE_SPEC.md`: lot measurements, allowance-by-face, uncertainty and orientation mapping.
4. `CANONICAL_SCHEMA_V1.json` + fixture JSONs: exact inputs/outputs, units, UID, coordinate, constraints, statuses.
5. `UX_ACCEPTANCE_SCENARIOS.md`: simple workflow, examples, comparison, disclosure/playback, no false safety claims.
6. `PILOT_EVALUATION_PROTOCOL.md`: paired baseline, time-to-plan, actual physical feedback when available.

**No need** for 6 new runtime modules just because there are 6 spec files; consolidate if local agent finds this simpler.

## 8. Evidence and limits

**Primary user/project documents reviewed:** 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, README in v3 ZIP (not isolated summaries). Original descriptions are historical reference, not binding implementation commands.

**Public evidence inspected:**
- `fontanf/packingsolver` [`box/InstanceBuilder` header](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/include/packingsolver/box/instance_builder.hpp): static stability, bin weight, item APIs; absence of `add_defect` in examined header is a **negative source observation**, not a universal proof that no extension/feasibility callback can enforce constraints.
- [`python/tests/test_box.py`](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/python/tests/test_box.py): verifies default item weight = volume if weight omitted.
- [`doc/internals/box/static_stability.rst`](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/doc/internals/box/static_stability.rst): LP equilibrium assumes rigid bodies, possible load distribution; not crush test or securing guarantee.
- [Official repo README](https://github.com/fontanf/packingsolver): feature separation of `box`, `boxstacks`, and `rectangle`.
- [IMO/ILO/UNECE CTU Code at UNECE](https://unece.org/transport/intermodal-transport/imoilounece-code-practice-packing-cargo-transport-units-ctu-code): non-mandatory cargo packing/transport guidance; not replaceable by geometry validation.
- [Practical constraints in container loading, 2020/21](https://doi.org/10.1016/j.cor.2020.105186): literature covers complete shipment, priorities, stability, load balance, grouping, handling; helpful contrast to pure fill optimization.

**UNKNOWN / not tested:** actual Windows wheel install & ABI, run performance, solver's feasibility callback behavior for 3D zones, statutory status for a given shipment, carton stiffness/BCT limits, real fleet specs, actual operator trial. Research findings must not be represented as production certification.

## 9. Recommendation / disposition

**Primary: Document Pattern + Use Native candidate, defer BUILD.**

- Keep existing architecture **thin**; official `packingsolver` remains the **first candidate to probe**, not a final signed-off choice.
- **Build Supporting Tool** only for the minimum application-specific tasks that native solver will not do: normalized input, measurement envelope, independent checks, coverage report, export/renderer consistency.
- **Defer** advanced Reefer optimization, verified loading path, multi-solver selection, AI learning and TOS/WMS connectors unless the pilot explicitly requires them and evidence supports feasibility.
- **Use Native/no-build alternative** remains valid if a tested planner meets actual planning needs more cheaply/reliably.

**Next decision:** agree on actual pilot jobs and the `all-fit vs best-partial` business rule, then request narrow Windows/solver capability probes under CVF REVIEW/VERIFY. User/local agent must approve SPEC and work order separately.

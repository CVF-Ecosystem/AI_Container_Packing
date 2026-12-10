# AI Container Packing — Consolidated Research Audit & Recommendation

**Ngày:** 2026-11-17  
**Vai trò:** Web Researcher, nghiên cứu và đề xuất; không phê duyệt BUILD.  
**Trạng thái:** **Research decision-ready (source/documentation level)**; **không phải runtime-certified**.  
**Phương pháp:** đọc source qua GitHub connector, đối chiếu tài liệu upstream, docs thương mại và CTU Code. Không clone/chạy toàn bộ repo, không chạy benchmark solver, không quét CVE/SBOM. Các kết luận về tính năng *trong code* khác với tuyên bố tính năng đã hoạt động ổn định trong môi trường đích.

## 0. Executive decision

**Khuyến nghị: BUILD một ứng dụng local-first mỏng trên nền solver Python CHÍNH THỨC `fontanf/packingsolver` (`box`), có independent validator, effective-dimension policy, traceable container presets và viewer 3D.** Không mặc định dùng Stowly làm base code; không dùng `boxstacks` làm solver chính; không tự viết optimizer trước. Nếu official package gặp blocker về build/hiệu năng, đánh giá `HansBug/packingsolver3d` làm fallback có điều kiện. `LoadZa` là comparator và nguồn thiết kế validator, không phải mặc định thay engine. `skjolber` là nguồn ý tưởng constraints/validation, không thêm Java runtime cho MVP.

**Lý do thay đổi so với v2/v3:** đã xác minh repo upstream `fontanf/packingsolver` có **official Python package** trong `pyproject.toml` (`requires-python >=3.12`) và API trực tiếp `packingsolver.box.InstanceBuilder.set_static_stability(True)`, `add_item_type(... maximum_weight_above=...)`. Trong khi binding **không chính thức** `HansBug/packingsolver3d` v0.0.5 ghi `maximum_weight_above` là *boxstacks only*, và `box.solve` không có tham số static stability. Do đó không cần mặc định yêu cầu sửa unofficial binding: **thử official binding trước**. Đây là finding quyết định.

**Định nghĩa thành công:** người dùng nhập danh sách SKU, chọn container thực tế, tạo phương án có placements + unplaced, xem 3D, đọc cảnh báo constraints đã/chưa kiểm, xuất JSON/CSV/XLSX; không tuyên bố chứng nhận an toàn vận tải.

## 1. Phạm vi và câu hỏi nghiên cứu

- Hàng: carton hình hộp chữ nhật, mm/kg, nhiều SKU/quantity, giới hạn xoay, dung sai/bulging, stacking/load-above; một container mỗi solve.
- Thiết bị: 20DC, 40DC, 40HC, 45HC, reefer presets có nguồn, khả năng override theo container thực đo; cửa và vùng cấm xếp.
- Đầu ra: hình học không overlap, danh sách hàng chưa xếp, KPIs đúng định nghĩa, report constraints, 3D inspection và export.
- Không hứa giải quyết trong MVP: vật lý biến dạng carton, lashing, chuyển động tàu/xe, điều kiện kiểm định, door insertion/path cho mọi kiện, reefer airflow CFD, tự động tối ưu đa container.
- Tiêu chí đánh giá: coverage thực tế, khả năng kiểm chứng, maintenance, local-first Windows, UX cho người không chuyên kỹ thuật, latency, tổng công sửa lỗi.

## 2. Evidence index: source pin và mức kiểm chứng

**Các SHA dưới đây lấy từ kết quả GitHub code search; file contents được đọc qua connector ở default branch trong phiên nghiên cứu. Không khẳng định đó là HEAD mới nhất tại thời điểm đọc; local pin phải kiểm tra lại trước khi tái sử dụng.**

| Repo | SHA source search | Files đã đọc trực tiếp / nguồn | Mức bằng chứng |
|---|---|---|---|
| `fontanf/packingsolver` | `7a60840e62847a76ddb0e25ff6a3ddc7928c342b` | `pyproject.toml`, `python/packingsolver/box.py`, `python/tests/test_box.py`, `doc/box.rst`, `doc/boxstacks.rst`, `doc/internals/box/static_stability.rst`, `src/box/static_stability.cpp`, examples | Source + upstream technical docs |
| `HansBug/packingsolver3d` | default branch file reads, SHA repo commit **UNVERIFIED** | `packingsolver3d/box.py`, `model.py`, `config/meta.py`, `NOTICE.md`; upstream pinned `9ae71316e8856c0a312f06b61b536e44f37d0d5d` | Source, package v0.0.5 |
| `HansBug/stowly` | `88b98957738257fdc50c536eecc01db41ed4e77a` | `CLAUDE.md`, `backend/stowly_backend/solver.py`, `backend/pyproject.toml`, `backend/.../presets/SOURCES.md` | Source + design notes |
| `HamzaMrA/LoadZa` | `2b9f0c34570d5fdd67172e4147bdf4658a86d5d4` | `core/validator.py`, `core/solver_ep.py`, `core/io.py`, `pyproject.toml` | Source |
| `skjolber/3d-bin-container-packing` | `822ebe10963900207cc75920d4c90ae8186deb44` | `validators/.../StackValidator.java`, code search `Placement.java`, `SupportGraph.java`, validator modules | Partial source |
| EasyCargo | N/A | official help: manual adjustment, priority groups, cargo entry | Product docs; no source |
| UNECE CTU Code | N/A | UNECE overview, cargo securing wiki | Operational guidance |

### Direct links for reproducibility

- [Official PackingSolver Python build](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/pyproject.toml)
- [Official Python `box` example: static stability](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/doc/examples/box/static_stability_yes/instance.py)
- [Official Python `box` example: weight above](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/doc/examples/box/maximum_weight_above_yes/instance.py)
- [Official mechanical equilibrium details](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/doc/internals/box/static_stability.rst)
- [Stowly solver adapter](https://github.com/HansBug/stowly/blob/88b98957738257fdc50c536eecc01db41ed4e77a/backend/stowly_backend/solver.py)
- [LoadZa independent validator](https://github.com/HamzaMrA/LoadZa/blob/2b9f0c34570d5fdd67172e4147bdf4658a86d5d4/core/validator.py)
- [skjolber stack validator](https://github.com/skjolber/3d-bin-container-packing/blob/822ebe10963900207cc75920d4c90ae8186deb44/validators/src/main/java/com/github/skjolber/packing/validator/StackValidator.java)
- [EasyCargo manual adjustments](https://help.easycargo3d.com/article/93/manual-load-plan-adjustments-)
- [UNECE CTU Code](https://unece.org/transport/intermodal-transport/imoilounece-code-practice-packing-cargo-transport-units-ctu-code)

## 3. Source-level audit từng lựa chọn

### 3.1 Official PackingSolver `box` — **PREFERRED ENGINE CANDIDATE**

**FACT**: `pyproject.toml` định nghĩa official Python package `packingsolver`, CPython >=3.12, scikit-build-core, C++ extension, wheel stable ABI cp312. `python/packingsolver/box.py` export binding native `_packingsolver.box`. `python/tests/test_box.py` kiểm tra builder, rotations, copies, bin weight, defaults. Tài liệu và examples Python sử dụng `set_static_stability(True)` và `maximum_weight_above` cho `box`.

**FACT**: upstream `box` dùng mô hình equilibrium LP: contact rectangles, nonnegative vertical contact forces, moment balance; static stability mặc định **false**. Với weight-above, tìm force distribution thỏa giới hạn. Nếu search tạo kết quả không ổn định, repair có thể drop kiện xuống và loại bỏ những kiện mất cân bằng cùng kiện phía trên; với bài toán yêu cầu xếp đủ, repair có thể làm phương án không còn feasible. Tài liệu upstream tự thừa nhận lực thực tế phụ thuộc độ cứng carton, mô hình này optimistic.

**INFERENCE**: official package là đường ngắn nhất để sử dụng tính năng upstream không được exposed trong unofficial binding. Không đồng nghĩa wheel chắc chắn cài được trên Windows mục tiêu, hay performance tốt hơn LoadZa.

**Risks**: native extension, CMake/HiGHS supply chain, process crash, wheel availability, thời gian solve không được bảo đảm, LP không mô phỏng deformation, bound có thể khác repaired plan. Solver phải chạy trong worker process với timeout/kill, không nằm cùng process UI.

**Disposition**: **Use Native Library** (official binding) sau install/feature smoke; không fork solver.

### 3.2 PackingSolver `boxstacks` — **SECONDARY**

**FACT**: các kiện trong một stack phải cùng footprint (X/Y) và stackability identifier; giới hạn max weight above, max number in stack, density, unloading constraints. Chính tài liệu có ví dụ `box` 90.7% vs `boxstacks` 88.3% cho một instance cụ thể do không thể lấp khoảng trống phía trên bằng kiện khác footprint.

**INFERENCE**: phù hợp hơn với các lô carton đồng nhất, palletized stacks, hoặc khi thứ tự lấy hàng/stack constraints quan trọng hơn mật độ. Không mặc định là packing thực tế tốt hơn.

**Disposition**: giữ như future optional mode, không cần cho MVP nếu official `box` + validator đủ.

### 3.3 `HansBug/packingsolver3d` — **FALLBACK BINDING**

**FACT**: `model.py` ghi `maximum_weight_above` thuộc `STACKING_FIELDS`, chỉ dành `boxstacks`; `box.validate` từ chối stacking fields; `box.solve` không có `static_stability` argument; package metadata v0.0.5, upstream pin `9ae713...`; NOTICE mô tả build HiGHS và các thư viện link tĩnh. `box` có time limit, callback và stop_when_unimproved.

**INFERENCE**: không phù hợp làm engine chính nếu MVP yêu cầu solver trực tiếp kiểm tra stability/weight-above theo upstream `box`. Vẫn có giá trị nếu official wheel/build gặp blocker và ta chấp nhận constraints qua validator riêng; phải ghi rõ coverage giảm.

**Disposition**: fallback có điều kiện, không mặc định sửa/fork binding.

### 3.4 Stowly — **BEST LOCAL-FIRST PRODUCT REFERENCE**

**FACT**: Electron/React/Three.js + local Python FastAPI + `packingsolver3d`; `build_instance` của Stowly chuyển rotations, weights, stack fields, nhưng không truyền `static_stability` và chỉ truyền `maximum_weight_above` cho `boxstacks`. `CLAUDE.md` minh bạch `box` có thể float và output order không phải loading order; app có startup handshake, token loopback, bundled Python, smoke test, presets có nguồn. `backend/pyproject.toml` phụ thuộc `packingsolver3d>=0.0.5`, FastAPI, uvicorn, pydantic, openpyxl; `>=` không phải lock chặt.

**Strengths to learn**: source-attributed presets; packaged smoke; distinction loading vs solver order; local API isolation; i18n; visual warnings; stable JSON model; cross-platform packaging discipline.

**Risks**: Electron+Python packaging phức tạp; loopback token/CORS và IPC phải được threat-model; việc copy UI/adapter có thể mang theo giới hạn của binding.

**Disposition**: **Document Pattern**, tham khảo từng thành phần, không nhập repo nguyên khối.

### 3.5 LoadZa — **BEST VALIDATOR REFERENCE / COMPARATOR**

**FACT**: Python core không bắt buộc third-party dependencies; extreme-point heuristic, sorted item order, first/best fit, support/stacking/LIFO filters, CoG post-translation; K1–K8 validator tính lại geometry độc lập, O(n²). `core/io.py` kiểm tra duplicate UID trong job. `validate(job,plan)` kiểm tra job id và unknown UID, nhưng trong entrypoint đã đọc **không thấy** kiểm tra duplicate placement UID, exact inventory reconciliation, SKU/stop identity consistency; cần test để xác nhận failure cụ thể. K5 phân bổ lực theo diện tích contact — approximation.

**INFERENCE**: có thể học độc lập hóa validator và explainability, nhưng không nên copy toàn bộ `core/validator.py` mà không sửa integrity gaps. Bench 82.1%/700 tự công bố không phải benchmark ngang hàng khi constraint modes khác nhau.

**Disposition**: **Document Pattern + comparator**; không mặc định production engine.

### 3.6 skjolber — **CONSTRAINT & TEST DESIGN REFERENCE**

**FACT**: Java; `StackValidator` kiểm tra bounds, overlap, max volume, max weight và có first-failure behavior. `Placement.getAbsoluteEndX()` là `x + dx - 1`, inclusive, nên điều kiện `endX >= loadDx` **không** phải off-by-one. Code search xác nhận các validator chuyên biệt như support, max pressure, load weight; chưa audit toàn bộ call graph nên không khẳng định chúng được bật trong mọi packager.

**Disposition**: tham khảo semantics/test, tránh Java dependency trừ khi benchmark chứng minh ưu thế rõ.

### 3.7 EasyCargo / packVol / các sản phẩm khác

**EasyCargo FACT**: official help mô tả cargo input, no-tilt/no-stack/no-rotate, priority groups, manual adjustment, 3D; manual adjustment **không áp dụng constraints**, dù có một số visual invalid-position cues. Điều này là anti-pattern cho validator của MVP. Nguồn: https://help.easycargo3d.com/article/93/manual-load-plan-adjustments- và https://help.easycargo3d.com/article/61/how-to-change-the-order-of-loading-using-priority-groups

**packVol / các ứng dụng thương mại khác:** đã được nhận diện ở vòng trước, nhưng vòng này chưa có source-level access và chưa thực hiện trial account. Chỉ dùng làm UX comparison background, **không** gán capability cụ thể chưa xác minh.

**davidmchapman/3DContainerPacking, wxul/binpack3d:** là alternatives về C#/TypeScript đã được liệt kê trước đó, **chưa audit source chi tiết trong vòng này**. Không đưa vào shortlist triển khai khi chưa có evidence tương đương; không được ghi “đã audit toàn diện mọi repo”.

## 4. Capability / constraint matrix

Ký hiệu: **S**=source-supported; **C**=conditional/configuration; **V**=validator/policy bổ sung; **N**=không thấy exposed; **?**=chưa xác minh. Đây là matrix của API/architecture đã đọc, không phải test runtime.

| Constraint | Official `box` | Unofficial `box` | `boxstacks` | LoadZa EP | MVP action |
|---|---|---|---|---|---|
| Rectangular bounds/overlap | S | S | S | S | Independent recheck |
| Six 90° rotations | S | S | upright-focused | S | Canonical orientation map |
| Bin payload | S | S | S | S | Recheck actual kg |
| Static equilibrium | S, opt-in | N in inspected API | ? different model | N, support-ratio instead | Enable official + report assumptions |
| Maximum weight above | S | N in `box` API | S | S approximation | Verify via independent conservative rule |
| Minimum support ratio | ? | ? | ? | S | App validator if policy requires |
| Multi-stop unloading | N for `box` | N | S | S simplified | Out of MVP or NOT_CHECKED |
| Floor density/pressure | ? | N in `box` | S | ? | NOT_CHECKED until designed |
| Obstacles / no-load zones | ? | N in `box` | floor defects | ? | Model separately; do not claim enforced by solver |
| Door aperture/path | ? | ? | ? | simplified LIFO | NOT_CHECKED |
| Reefer airflow | N | N | N | N | Equipment-specific no-load zones; no CFD |
| Carton bulging/tolerance | N native | N native | N native | N native | Preprocess effective envelopes |
| Transit securing/dynamics | N | N | N | N | Outside scope; CTU guidance |
| UID/cardinality integrity | ? | ? | ? | partial | Independent mandatory |

**Important:** `static_stability` của official `box` là rigid-body equilibrium, không phải crush strength/ASTM D642 hay securing certificate. Không cộng một check `PASS` thành tổng thể `SAFE`.

## 5. Practical Packing: canonical geometry & safety contract

### 5.1 Canonical model

- Units: integer **mm** for geometry; cargo mass in **kg** (finite positive) with explicit conversion for solver; preserve exact input decimal as needed.
- Coordinate contract: origin **door-left-floor**, `x` increases toward rear, `y` left-to-right facing inside, `z` upward. Container-specific door face = `x=0`; all solver results transformed into this contract. Source libraries may put door at `x-max`; adapters MUST transform both placement and loading direction, never only labels.
- Geometry: half-open AABB `[x,x+dx) × [y,y+dy) × [z,z+dz)`; touching faces allowed. Convert inclusive endpoints from Java as needed.
- UID: stable unique item ID; `CargoType` stores SKU + nominal dims + mass + orientation + max load above; `CargoUnit` expands quantity; `Placement` references UID; `PackingResult` records both placed and unplaced.
- Immutable job/preset hash: stale plans invalidated after cargo, constraint or container edit.

### 5.2 Tolerance and bulging

Define separately `nominal_dims_mm`, `effective_dims_mm`, `per_side_allowance_mm`, `inter_carton_clearance_mm`, `wall_clearance_mm`. Do not add the same allowance twice. For 450 mm cartons, five across 2350 mm nominal width = 2250 mm. With 10 mm **each side**, effective width = 470 mm; 5×470 = 2350 mm leaves no wall clearance; with 15 mm each side, 5×480=2400 mm, infeasible. If clearance per gap is additional, calculate explicitly `n * effective + (n-1)*gap + 2*wall_clearance`.

`fill_nominal = sum(nominal volumes placed) / nominal interior volume`; `effective_occupancy = sum(effective envelopes) / effective usable bounding volume` (approximation if obstacles). Report denominator and never confuse packing quality with safety.

### 5.3 Equipment and reefer

Presets must store `equipment_type`, `dimension_source`, `source_date`, `interior_dimensions`, `door_opening`, `max_payload`, `floor_loading_if_known`, `no_load_zones`, `notes`, `verified_for_specific_unit` flag. `20RF`/`40RF` cannot inherit dry-box interior. Air circulation clearance depends on equipment/cargo; generic reefer “free volume” is not a certified airflow calculation. Use manufacturer/carrier datasheet and actual CSC/equipment markings where available. Avoid treating `45G1` (ISO code for 40' HC family) as equivalent to a 45-foot box code without verification.

### 5.4 Validation states

For every check: `PASS | FAIL | NOT_CHECKED | NOT_APPLICABLE | ERROR`, with `method`, `input_hash`, `evidence`, `assumptions`. Overall: `GEOMETRY_VALID` only if geometry/integrity pass; `POLICY_VALID` only for all **required** policy checks; `OPERATIONAL_SAFETY_NOT_CERTIFIED` always for MVP. If a required check is `NOT_CHECKED`, no green global “valid” badge.

## 6. Architecture alternatives and trade-offs

| Option | Benefits | Cost/risk | Research disposition |
|---|---|---|---|
| A. Official `packingsolver` Python `box` + validator + thin UI | Exposes upstream stability/weight-above; Python ecosystem | Native binary and LP dependency, Windows packaging | **Preferred** |
| B. Unofficial `packingsolver3d` + validator + UI | Prebuilt broad wheels, Stowly proven packaging patterns | `box` lacks exposed stability/weight-above | Fallback only |
| C. LoadZa EP + validator + UI | Python pure core, easy instrumentation | Simpler physical approximation, benchmark unreplicated | Comparator/fallback |
| D. skjolber Java | Rich constraint semantics | JVM distribution + interop + dual runtime | Defer |
| E. Custom solver from scratch | Full control | Rebuild optimization, slow verification | Reject for MVP |
| F. Adopt Stowly as full base | Fast visible UI | Upstream features omitted, complex maintenance, unwanted scope | Reject wholesale import |
| G. Commercial planner only | No development | No custom tolerance/validation transparency, subscription/data portability | Reference/possible non-build alternative |

**UI decision:** Python core fixed; frontend not locked. For fast internal proof, Streamlit/Plotly may suffice, but React/Three.js is preferred **if** precise selection, section cuts, step filtering and practical interaction are essential. Compare via one bounded viewer spike, not a platform rewrite. Avoid building multi-agent runtime, marketplace, database or cloud.

**Deployment:** native solver in subprocess with time budget and kill switch; local-only files; JSON schema versioning; optional Excel import/export; offline. Prefer a thin local web UI with Python backend first, and decide Electron packaging only after Windows user trial. Packaging path should be reversible.

## 7. Security / license / maintenance audit

- `fontanf/packingsolver` pyproject declares MIT; native build uses CMake, scikit-build-core, C++ and optimization dependencies. **UNKNOWN** full transitive license/CVE status without SBOM/lockfile scan.
- `HansBug/packingsolver3d` NOTICE declares MIT for wrapper/upstream, pybind11 BSD-style, third-party statically linked retain their own licenses. **Unknown** exact redistribution obligations until wheel NOTICE/SBOM inspection.
- `HansBug/stowly` declares MIT; backend has minimum dependency versions rather than exact pins in `pyproject.toml`; bundled Python, Electron and FastAPI increase patch surface. Loopback token is not a substitute for complete threat model; avoid CORS=* without considering localhost attack surface.
- `HamzaMrA/LoadZa` core dependency-free in pyproject; optional FastAPI/viz/dev dependencies. **Unknown** release cadence, actual CI quality, CVEs.
- `skjolber` Apache-2.0 per repo; check third-party dependencies and NOTICE if copied.
- For all: pin commit/tag and hash; verify CI status, latest release, issue backlog, dependency advisories, binary provenance and offline packaging before distribution. These checks are **not completed**, so no “security approved” claim.

## 8. Operational baseline: CTU Code

UNECE/IMO/ILO CTU Code is a non-mandatory code of practice for packing cargo transport units. It addresses securing, overloading, misdeclaration, static stability during loading and acceleration during transport. A geometric optimizer cannot certify transport safety. Source: https://unece.org/transport/intermodal-transport/imoilounece-code-practice-packing-cargo-transport-units-ctu-code and https://wiki.unece.org/pages/viewpage.action?navigatingVersions=true&pageId=23759896. A 2026 UNECE working document addresses a 2025 revision; verify adoption/status before treating it as current binding guidance.

## 9. Product UX proposal

Single-screen workflow: **Cargo table** (paste Excel/import CSV/XLSX, units, quantity, rotations, tolerance) → **Container picker** (presets with source and override) → **Solve** (time budget, progress/cancel) → **3D viewer** (SKU color, select, hide/show, cross-section, door/rear orientation, unplaced list) → **Validation panel** (PASS/FAIL/NOT_CHECKED with evidence) → **Export** (job, placements, validation, presets and provenance). Show **solver output order**, never label it “loading sequence” without path verification. Manual edits, if implemented later, invalidate validation and trigger full recheck; EasyCargo official docs warn their manual edits bypass constraints.

## 10. Explicit non-goals / reject decisions

- Do not build CVF governance again inside application; consume external CVF gates and produce auditable artifacts.
- Do not build AI/LLM optimizer; classical combinatorial algorithms are sufficient baseline; an LLM may explain results later, not decide geometry.
- Do not optimize only fill rate; compare feasibility, constraints, latency, repeatability, correction time.
- Do not treat static stability, CoG or support ratio as cargo securing or carton crush certification.
- Do not copy whole Stowly/LoadZa/skjolber repos.
- Do not lock React/Electron solely for a nicer screenshot.

## 11. Research conclusions vs unresolved empirical questions

**Resolved by source:** official upstream Python binding exists and exposes static stability/weight-above; unofficial binding's `box` does not; Stowly adapter omits upstream features; `boxstacks` footprint restriction; LoadZa validator independence and integrity gaps; skjolber inclusive endpoint; EasyCargo manual constraint bypass; CTU safety boundary.

**Not resolved without execution or private/paid access:** official Windows wheel install, numerical stability under 100–1000 cartons, exact performance vs LoadZa, packaging success on target Windows, actual license/CVE scan, real equipment reefer dimension source per fleet, user UX acceptance, proprietary EasyCargo solver internals, full review of alternative C#/TS repos. These are bounded verification tasks, **not a transfer of open-web research responsibility**.

**Final research recommendation:** **Use Native Library** (`fontanf/packingsolver` official Python), **Document Pattern** (Stowly, LoadZa, skjolber, EasyCargo), **Build Supporting Tool** (small independent validator + constraint coverage + practical envelope adapter), **Defer** (`boxstacks`, advanced loading path, manual 3D editing, reefer airflow simulation). The proposal is decision-ready at source level, conditional on targeted execution tests and user's CVF gate approval.

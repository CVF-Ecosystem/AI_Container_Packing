# 07 — UX Workflow & Reporting Contract
**PROPOSAL — ưu tiên người sử dụng thực tế, không phải bản vẽ UI đã duyệt**

## 1. Luồng tối thiểu
`Tạo Job → Chọn container → Nhập cargo → Chọn Practical Mode → Review Constraints → Solve → Inspect 3D/Warnings → Export`.
Không ép người dùng hiểu thuật toán. Hiển thị mặc định các trường quan trọng; advanced settings mở theo nhu cầu.

## 2. Bố cục 3 vùng (responsive)
**Trái — Cargo Input:** nhập bảng/CSV/XLSX; SKU, qty, mm, kg, allowed orientations, max-weight-above, fragile/no-stack, bulging mỗi bên; tổng hợp lỗi dòng và cảnh báo dữ liệu thiếu.
**Giữa — 3D:** orbit/zoom, highlight SKU/UID, ẩn/hiện loại hàng, mặt cắt/clipping, door orientation, overlay nominal vs effective envelope, chọn kiện để xem tọa độ, cảnh báo invalid placement.
**Phải — Result & Evidence:** container/preset/source, volume nominal, envelope occupancy, payload, placed/unplaced, validation status, required NOT_CHECKED, solver/time limit, cảnh báo door/reefer/stacking.

## 3. Tương tác và trạng thái
- **Run state (lifecycle):** `DRAFT → RUNNING → COMPLETED | TIMEOUT | CANCELED | ERROR`, gồm duration và error details, không giả có nghiệm nếu timeout.
- **Plan validation (separate):** `VALIDATED_DECLARED_CHECKS | FAILED | INCOMPLETE | STALE`; mỗi constraint có `PASS|FAIL|NOT_CHECKED|NOT_APPLICABLE|ERROR`.
- **Safety disclosure (persistent):** `OPERATIONAL_SAFETY_NOT_CERTIFIED`; Play/Step chưa chứng minh đường vào phải hiển thị `UNVERIFIED_LOADING_PATH`.
- Edit cargo, measurement profile, equipment source/preset hoặc objective phải đánh dấu kết quả hiện có `STALE` theo job revision; vẫn có thể so sánh archived runs với nhãn nguồn rõ ràng.
- **Unplaced:** UID/SKU/qty/reason; phân biệt `solver_not_found` với `proven_infeasible`.

## 4. Báo cáo
**Báo cáo tóm tắt (dành cho người lập kế hoạch):**
- Job ID, timestamp, container type + actual/preset source, practical mode, number of SKUs/units.
- Nominal fill %, envelope occupancy % (nếu có usable volume rõ), payload %, placed/unplaced.
- Danh sách constraints `PASS/FAIL/NOT_CHECKED`, assumptions, warnings.
- Danh sách kiện chưa xếp và lý do; khuyến nghị thử lại không được trình bày là chứng minh tối ưu.

**Bảng triển khai (cho đội hiện trường):**
`UID, SKU, Quantity Index, X/Y/Z mm, L/W/H mm, Orientation, Mass kg, Layer/Group, Status, Notes`.
Cảnh báo rõ: thứ tự dòng **không phải** trình tự đóng hàng đã được chứng minh, nếu `D02 NOT_CHECKED`.

**Machine-readable bundle:** `job.json`, `result.json`, `validation.json`, `container_source.json`, `manifest.json` với schema/version/hash; CSV/XLSX cùng normalized placement. Không để viewer và export tính tọa độ độc lập.

## 5. UX acceptance scenarios
- Người mới nhập 5 SKU, chọn cont, khai báo bulging và xuất được báo cáo mà không phải dùng terminal.
- Người dùng thấy được khác biệt Nominal/Conservative trên chính ví dụ 450 mm.
- Có kiện không xếp được: UI không che giấu và không khẳng định “không thể xếp”.
- Preset chưa xác minh: hiện cảnh báo rõ trước Solve/Export.
- 3D có thể chọn một kiện và đối chiếu đúng UID, orientation, tọa độ trong Excel.
- 3D chỉ là visualization; không dùng màu xanh để ngụ ý chứng nhận an toàn.

## 6. 3D cho giải thích/đào tạo (ứng viên UX từ bản brief lịch sử)
- Đề xuất tùy chọn **Demonstration / Step-through** trên cùng normalized placements: Play, Pause, Next/Previous, Reset; mỗi bước hiện UID/SKU, tọa độ, hướng quay và cảnh báo.
- Thứ tự chạy có thể chỉ là **thứ tự trình bày**, không được hiển thị như hướng dẫn đóng hàng khả thi nếu D02 chưa được kiểm định. Giữ nhãn `UNVERIFIED_LOADING_PATH` và trạng thái constraint tương ứng.
- Có thể so sánh 2 runs để giải thích trade-off fill, hàng chưa xếp, support, clearance, timeout. Không tự triển khai training account, scoring hay LMS.
- Quan tâm **thời gian thực hiện toàn tác vụ lập kế hoạch**, không chỉ runtime solve: import → edit → solve → review → export.

**Nguồn:** bản brief ban đầu §I–II, VII–VIII do người dùng cung cấp **để tham khảo**, đối chiếu chi tiết tại tài liệu 11. Tính năng này chưa phải DoD bắt buộc.

## 7. Business intent and pilot task flow (accepted direction)
- Tùy chọn thân thiện: **Xếp toàn bộ lô hàng?** (`CAN_ALL_FIT`) và **Đề xuất tốt nhất khi không thể/không tìm được phương án xếp đủ** (`BEST_FEASIBLE_PARTIAL`). Required cargo không bị âm thầm bỏ; UI giải thích priority, missing units, NOT_FOUND_IN_BUDGET.
- Pilot mode mặc định theo đề xuất: một Dry container đã khai báo nguồn; Reefer feature chỉ được mở sau capability gate; không trình bày vùng cấm chưa enforced như đã supported.
- KPI cho UX: đo thời gian import→first reviewable plan→final export, sửa lỗi dữ liệu và hiểu được warning, không chỉ solver latency.
- **Updated by user on 2026-11-18:** Play/Step is **MVP-required** as *data-driven cargo movement linked to the selected packing plan*, with UID, dimensions, orientation and final XYZ trace; see file 17. PDF remains MVP+ optional. Animated visuals must not be presented as verified loading paths without sequence/path evidence.

## 8. Agent-friendly input UX + MVP real dynamic demonstration (user-confirmed)

- Editable cargo/container/constraint table in GUI is the canonical input surface. The same validated versioned InputService may be called by an external agent through optional adapters; a human needs only to supply/adjust input, activate solve and view the output.
- Tool/agent access and model-led optimization are *optional extensions*, not requirements for model login or cloud calls. See file 16.
- The center 3D panel **plays moving cartons from staging into their exact calculated coordinates**, rather than just rotating the container camera. Each step displays UID/SKU, mass, effective envelope, orientation, status and coordinate target.
- Play/Pause, step forward/back, seek/reset, speed and camera orbit; selected plan revisions are explicit. A changed input marks the old replay stale. Path display must show `UNVERIFIED_LOADING_PATH` when actual loading route remains unchecked; no false safety claim.
- All animation draws from normalized plan/ReplayManifest. Geometry-consistent playback and export parity tests are specified in file 17.

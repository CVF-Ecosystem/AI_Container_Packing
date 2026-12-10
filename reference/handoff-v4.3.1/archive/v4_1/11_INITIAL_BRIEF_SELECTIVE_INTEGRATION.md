# 11 — Initial Project Concept: Selective Integration & Decision Record

**Source:** Bản mô tả ban đầu “AI CONTAINER PACKING MVP — CÔNG CỤ MÔ PHỎNG & TỐI ƯU HÓA XẾP HÀNG VÀO CONTAINER BẰNG THUẬT TOÁN AI”, do người dùng cung cấp lại trong cuộc trao đổi 17/11/2026 (12 mục, I–XII).  
**Source intent:** *Tài liệu tham khảo, người dùng không bắt buộc triển khai các nội dung nêu trong đó.*  
**Status:** REVIEW / PROPOSAL; không phải approved requirements, SPEC lock hoặc quyền BUILD.  
**Relationship:** `10_ORIGINAL_WORKFLOW_RECONCILIATION.md` ghi lại **các sơ đồ luồng và cấu trúc module gốc**; tài liệu này đối chiếu **bản brief 12 mục** được cung cấp sau. Hai nguồn khác nhau, có phần giao nhau nhưng không thay thế nhau.

## 1. Vì sao đáng lưu lại bản brief này?

Dù các phương án công nghệ ban đầu có thể thay đổi, bản brief giúp giữ lại một phần **product intent rộng hơn** mà các tài liệu audit solver dễ bỏ sót:

1. **Giảm thời gian lập kế hoạch (loading plan)**, không chỉ tối đa hóa CBM; cần đo *thời gian từ dữ liệu đầu vào đến phương án có thể xem xét*, bao gồm thời gian sửa dữ liệu và giải thích kết quả.
2. **Trực quan hóa 3D phục vụ trao đổi, giám sát và đào tạo**, không chỉ trưng bày kết quả. Tác vụ học viên/nhân viên có thể là xem vì sao một kiện được đặt tại vị trí đó và điều gì bị giới hạn.
3. **Mở đường trao đổi dữ liệu với các hệ thống logistics** (WMS/TOS/BI) về sau, nhưng **không xây tích hợp sống** trong MVP nếu chưa có nhu cầu, API và permission model thật.
4. **Dùng cấu trúc module phân tách** để dễ thay solver/viewer; tên file và GUI framework cụ thể là *minh họa ban đầu*, không phải ràng buộc.

Định hướng hiện hành vẫn ưu tiên **Practical Packing có kiểm chứng**, không tối đa fill rate bằng cách bỏ qua bulging, loading access, payload, reefer restrictions hay các check chưa hỗ trợ.

## 2. Crosswalk từng phần của bản mô tả ban đầu

| Mục nguồn | Nội dung cốt lõi được cung cấp | Quyết định nghiên cứu | Nơi gắn trong package |
|---|---|---|---|
| I. Mục tiêu | Tối ưu dung tích; giảm planning time; 3D cho giám sát/đào tạo; mở rộng AI/tích hợp | **KEEP** ba mục tiêu sử dụng; **DEFER** AI tự học và tích hợp | 05, 07, 11 |
| II. Phạm vi | Container/pallet/carton; tối ưu; đào tạo; TOS/WMS | **ADAPT**: MVP carton hình hộp trong một cont; pallet khi có use case; đào tạo ở mức viewer | 05, 07, 11 |
| III. Cấu trúc | UI → Engine → Data → Storage | **ADAPT**: tách canonical schema, solver, independent validator, renderer, export; mũi tên bản cũ không là dependency contract | 02 |
| IV. Data Model | Loại cont; cargo fields; priority; Dry và Reefer chung model | **KEEP** dữ liệu; **CORRECT**: chung *schema*, không giả định chung kích thước/usable zones | 02, 06 |
| V. Modules | core/visualizer/data/ui/utils | **KEEP nguyên lý separation**; không khóa tên folder hoặc Streamlit/Flask | 02, 10 |
| VI. Solver | GA/SA, OR-Tools, Greedy/Layer; tự chọn theo mục tiêu | **ADAPT/DEFER**: official solver candidate + baseline heuristic nếu có ích; GA/SA/OR-Tools chỉ benchmark khi xuất hiện constraint gap thực | 01–03 |
| VII. 3D | BoxGeometry, màu từng loại, Three.js/Babylon/PyOpenGL/Plotly | **KEEP** rendering từ canonical placements; **COMPARE** UI stacks sau khi kiểm thử | 02, 07, 10 |
| VIII. Functions | Input, chọn cont, optimize, 3D, fill/unpacked, JSON/CSV/image | **KEEP** user jobs; hỗ trợ export từ cùng nguồn data; image export có thể là follow-on | 05, 07 |
| IX. KPI | ≥90% fill, <2s tối ưu, ΔCz ≤5% H, unpacked=0 | **REJECT as hard MVP gates**; đo/report theo fixture, policy và context; các con số chưa được chứng minh | 03, 06, §3 tài liệu này |
| X. Expansion | GPU, container suggestion, ML/RL, TOS/WMS/BI | **DEFER**; chỉ giữ interface/data portability (không xây architecture giả định trước) | 02, §4 |
| XI. Timeline | Data+heuristic → GA/OR-Tools → WebApp → reports → improve | **ADAPT** thành milestone kỹ thuật *phụ thuộc CVF phases*, không ép GA/OR-Tools thành GĐ2 | 08 |
| XII. Conclusion | Chi phí thấp, thử nghiệm/đào tạo, có đường mở rộng | **KEEP as aspiration**, không hứa tốc độ/cost hay tính an toàn khi chưa benchmark | 05, 08 |

**Legend:** KEEP = giữ giá trị sử dụng; ADAPT = giữ ý, cập nhật theo nghiên cứu; DEFER = giữ backlog không vào MVP mặc định; REJECT as gate = không dùng làm tiêu chí bắt buộc nếu thiếu evidence. Đây là **đề xuất phân loại**, chưa phải quyết định của người dùng.

## 3. Ba chỉ số định lượng: đừng vô tình biến thành cam kết

| Giá trị trong brief cũ | Ý nghĩa có thể giữ | Vì sao không dùng làm DoD mặc định | Cách kiểm chứng đúng |
|---|---|---|---|
| `V_used/V_total ≥ 90%` | Tham vọng về sử dụng không gian | Mức fill phụ thuộc SKU, cargo demand, constraints và actual effective envelope; người dùng đã phản ánh 85% thực tế là tốt, 90% rất cao | Phân biệt *nominal fill* và *effective occupancy*; so cùng input/constraints; report placed vs requested |
| `T_opt < 2 giây` | Mong muốn tương tác nhanh | Chưa pin cấu hình máy, quy mô SKU/units, thời gian khởi tạo, cold/warm solve, quality-vs-time | Benchmark p50/p95 tại 2s/10s/30s, đo end-to-end planning time ngoài solve time |
| `ΔCz ≤ 5% chiều cao cont` | Quan tâm cân bằng tải trọng | CoG chỉ là 1 chỉ số; giới hạn này thiếu nguồn kỹ thuật, chưa rõ reference, phân bố theo chiều dài/chiều ngang và tải sàn | Báo CoG X/Y/Z và giả định; policy chỉ có ngưỡng khi nguồn/đơn vị vận tải và evaluator được xác minh |

`N_unpacked = 0 nếu có thể` là mong muốn, không phải bắt buộc với mọi input hay bảo đảm solver chứng minh vô nghiệm. Không được đánh đồng `NO_SOLUTION_FOUND` và `PROVEN_INFEASIBLE`.

## 4. Khuyến nghị kỹ thuật theo nguyên tắc native-first

- **Solver:** chưa có bằng chứng GA/SA/OR-Tools vượt official PackingSolver trên bộ fixture thực tế; không tạo module AI selector mặc định. Với pilot, chỉ adapter cho solver được chọn và optional comparator nếu cần benchmark.
- **Container:** ví dụ kích thước 20/40/45 và mã `L1/L2/L5` trong brief được lưu như **historical examples**, **không** nhập vào `container_presets.json` như dữ liệu ISO đã xác minh. Kích thước, door aperture, max payload, tare, usable zones phụ thuộc model và thiết bị thực tế. Reefer khác Dry không chỉ ở nhiệt độ.
- **3D / Đào tạo:** hỗ trợ *Playback/Step* để xem bố cục có thứ tự minh họa, ghi nhãn `DEMONSTRATION_SEQUENCE` / `UNVERIFIED_LOADING_PATH` trừ khi đã được kiểm định đường vào/sequence. Một buổi đào tạo có thể dùng source data rõ ràng, giải thích cảnh báo và thử lại phương án; **không xây LMS, tài khoản học viên hay training analytics**.
- **Future interoperability:** canonical job/result JSON (schema version, item UID, units, container source, orientation, coordinates, validation and run provenance) là đủ làm điểm nối ban đầu. Live TOS/WMS connector, Power BI/Grafana dashboards, webhooks, camera, checkpoints, ML training đều **defer**; khi có use case sẽ thiết kế quyền dữ liệu, auth, audit, idempotency riêng ở application layer.
- **Special containers:** tank/open-top/flat rack không thể coi là chỉ thay kích thước rectangular box; defer cho đến khi có domain model chuyên biệt.

## 5. Feature map theo nguồn gốc, tránh ép phạm vi

| ID | Phát biểu từ bản brief (nguồn) | Trạng thái đề xuất | Điều kiện chấp nhận / đánh giá |
|---|---|---|---|
| C01 | Rút ngắn planning time | **Product objective — KEEP** | Đo thời gian end-to-end trên job/nhân sự/pilot đã xác định; không gán 2s như SLA |
| C02 | 3D dùng cho giải thích/đào tạo | **Candidate UX — KEEP/ADAPT** | Play/Step, label rõ trạng thái policy, không giả làm loading path đã kiểm định |
| C03 | Có thể tích hợp WMS/TOS/BI sau này | **Future use case — DEFER** | Schema JSON ổn định/portable, không tích hợp mạng trong MVP |
| C04 | KPI 90%, 2s, ΔCz 5% | **Historical aspirational metrics** | Đo có evidence; không hard-code threshold |
| C05 | Dry/Reefer dùng chung model | **KEEP only shared schema** | Preset sourced, vùng cấm/airflow riêng; không copy kích thước Dry sang Reefer |
| C06 | GA/SA/OR-Tools/GPU/ML/RL | **Algorithm candidates — DEFER** | Chỉ đưa vào khi benchmark/case chứng minh lợi ích so native solver |
| C07 | Pallet, tank, open-top, flat rack | **Future product scope** | Thiết kế lại geometry/constraints; không khẳng định hỗ trợ trong MVP |

## 6. Proposed evaluation additions (không tự động thành acceptance gates)

- **U30 — Demo/training usability:** với 1 validated plan, người dùng có thể chạy Play/Step, chọn box UID, thấy vị trí/rotation/constraint status; cảnh báo rằng đây không chứng minh đường đi xếp hàng.
- **U31 — KPI integrity:** UI và reports không sử dụng 90%, 2s, hay ΔCz 5% làm ngưỡng PASS/FAIL mặc định. Benchmark nêu rõ fixture, time limit, constraints, hardware.
- **U32 — Portable data handoff:** bản `job.json` và `result.json`/`validation.json` có schema version, units, UID, hash; một consumer ngoài có thể đọc mà không cần biết renderer/solver cụ thể. Không yêu cầu TOS/WMS connector thật.
- **U33 — Dry/Reefer preset safety:** shared schema vẫn giữ source, geometry, door/payload/zone riêng; unverified preset bị gắn nhãn, không hợp thức hóa số đo ví dụ thành ISO authoritative.

Các test trên chỉ được nâng thành DoD khi người dùng và Local Agent xác nhận phạm vi SPEC.

## 7. Preservation and precedence

- **Original historical brief:** giữ đầy đủ cấu trúc mục I–XII và nội dung cốt lõi qua §2; **không** coi là decision đã khóa.
- **Current product intent:** xem `05_PRODUCT_INTENT_AND_REQUIREMENTS.md`, `06_PRACTICAL_PACKING_SPEC.md`.
- **Source technical research:** xem `01_RESEARCH_AUDIT_FINAL.md` và `02_TECHNICAL_BLUEPRINT.md`.
- **Original detailed flow diagrams:** xem `10_ORIGINAL_WORKFLOW_RECONCILIATION.md`.
- Nếu tài liệu ban đầu mâu thuẫn với tính khả thi/safety/benchmark, giữ nội dung như *historical proposal*, phản biện minh bạch và đưa lựa chọn cần quyết định tới user/local agent, **không âm thầm sửa nội dung người dùng đưa**.

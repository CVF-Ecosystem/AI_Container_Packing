# 01 — Hợp đồng kỹ thuật hiện hành v4.3.1

**Ngày:** 19-11-2026 · **Core schema:** `0.2.0` · **Hash contract:** `v42-canonical-json-1` · **Phạm vi:** một Dry container, carton chữ nhật, công cụ local Windows/offline.

Tài liệu này chốt cách biểu diễn dữ liệu và kiểm tra kết quả để local agent thực hiện thử nghiệm có giới hạn. Đây chưa phải bằng chứng solver đã chạy, bộ cài Windows đã đạt hay hàng đã được đóng thực tế. Đọc cùng [baseline MVP](00_CURRENT_MVP_BASELINE.md), [nghiệm thu](02_ACCEPTANCE_AND_PILOT.md), [handoff local](03_LOCAL_AGENT_HANDOFF.md) và [AI/3D](04_AI_AND_3D_CONTRACT.md). Tài liệu trong `archive/` chỉ giữ lịch sử. Phiên bản gói v4.3 bổ sung quy trình và tài liệu thực thi; v4.3.1 sửa cách bộ kiểm tham chiếu xử lý unknown strength và tổng hợp trạng thái. Core `0.2.0`, hash contract và các fixtures core đã phát hành được giữ nguyên.

## 1. Luồng xử lý tối thiểu

`InputService → Job snapshot → chuẩn hóa hình học → SolverAdapter → validator độc lập → Plan → export / ReplayBuilder / viewer`.

GUI và adapter AI tương lai gọi cùng dịch vụ nhập/chạy; không nhân đôi nghiệp vụ. Solver chạy trong tiến trình con có giới hạn thời gian, hủy và xử lý lỗi; viewer không trực tiếp chạy native solver trong tiến trình giao diện. Dữ liệu trao đổi là JSON có phiên bản; chưa cần database, broker, orchestrator hay nhiều engine.

Validator đọc **Job gốc và placements đã chuẩn hóa**, tự tính lại hình học và số lượng. Không dùng `solver.feasible=true` thay cho kiểm tra ứng dụng. Có thể dùng chung kiểu dữ liệu, parser và hằng đơn vị; không dùng chung kết quả overlap/support đã tính trong thuật toán tìm kiếm.

## 2. Dữ liệu và đơn vị

| Đối tượng | Nội dung bắt buộc / ý nghĩa |
|---|---|
| `Job` | `kind`, `schema_version`, `hash_contract_version`, `job_id`, `job_revision`, `job_hash`, `container`, `cargo_types`, `cargo_units`, `goal`, `policy` |
| Container | Kích thước lòng; tải hàng cho phép; nguồn và phiên bản; cửa khi cần kiểm tra đường đi. Nguồn synthetic phải ghi synthetic, không nhận là đo thực tế. |
| Cargo type | `cargo_type_id`, SKU/lô/profile revision; ba nhóm kích thước ở §3; khối lượng cả bì; rotations; quy tắc xếp chồng. |
| Cargo unit | `uid`, `cargo_type_id`, `required`. Một UID tương ứng một kiện; không dùng UID cho cả dòng số lượng. |
| `RunRecord` | `run_id`, `job_ref`, `run_state`, `solver`, `options`, `evidence_kind`; giữ Job snapshot bất biến hoặc tham chiếu bất biến tới snapshot. |
| `Plan` | `source`, `validation_policy_version`, `placements`, `unplaced`, `checks`, `goal_result`, `plan_validation`, `evidence_kind`, `disclosure`, `plan_hash` cùng `kind`, `schema_version`. |

Mọi kích thước và tọa độ canonical dùng **số nguyên mm**. Số lượng phải nguyên không âm; kích thước body phải dương. Không nhận NaN, Infinity, chuỗi đơn vị mơ hồ hay số âm. Kích thước nhập có phần lẻ mm cần được người dùng chuyển đổi theo quy tắc nhập liệu công khai trước khi tạo revision; không cắt phần lẻ âm thầm.

`gross_mass_kg` là **khối lượng cả bì mỗi kiện**, dạng chuỗi thập phân chuẩn hóa ba chữ số, ví dụ `"12.350"`. Tính tổng bằng Decimal hoặc số nguyên gram; không cộng bằng binary float. Dữ liệu có hơn ba chữ số thập phân phải báo lỗi hoặc được người dùng làm tròn rõ ràng trước revision. Thiếu khối lượng không được thay bằng zero, net mass hay thể tích. `maximum_weight` truyền cho solver và payload validator dùng cùng đơn vị kg. Tải hàng cho phép không đồng nghĩa tổng khối lượng container gồm tare.

### Nhóm item type của solver

`cargo_type_id` là khóa; **SKU không đủ làm khóa**. Chỉ gộp thành `copies` khi các kiện có cùng toàn bộ đặc tính ảnh hưởng khả thi: SKU/lô/profile, kích thước suy ra, reserves, kg, rotations, stackability, giới hạn tải phía trên và mọi ràng buộc đang bật. Khác lot/profile phải giữ được truy xuất ngay cả khi kích thước trùng nhau.

Adapter giữ bảng `solver_item_type_id → cargo_type_id → ordered eligible UIDs`. Khi các kiện thật sự tương đương, ưu tiên gán required UIDs vào placements trước optional UIDs. Không dùng cách gán nhãn này để che việc gộp hai kiện có đặc tính khác nhau. Mỗi UID phải xuất hiện đúng một lần trong `placements` hoặc `unplaced`.

## 3. Ba loại hình học phải phân biệt

### 3.1. Nominal, body và uncertainty reserve

`nominal_mm=[L,W,H]` là kích thước khai báo dùng cho CBM thương mại. `body_size_local_mm=B` là hộp chữ nhật đại diện kích thước ngoài của kiện theo chế độ chọn. `uncertainty_reserve_faces_mm=U` là khoảng dự phòng **ảo**, không có vật liệu và không chịu lực.

Các mảng sáu mặt luôn có thứ tự `[x_minus,x_plus,y_minus,y_plus,z_minus,z_plus]`, theo trục local của carton. Với trục `i`:

| `dimension_mode` | Công thức body `B_i` | Điều kiện |
|---|---|---|
| `NOMINAL` | `nominal_i` | Kết quả theo kích thước khai báo; không tự đổi nhãn thành measured. |
| `MEASURED` | `measured_outer_i` | Phải có số đo ngoài tương ứng và nguồn/profile. **Không cộng bulge lần nữa.** |
| `CONSERVATIVE` | `nominal_i + physical_bulge_i_minus + physical_bulge_i_plus` | Bulge là ước lượng kích thước ngoài thực; không phải khe trống tùy ý. Ghi nguồn và giả định. |

Các giá trị `physical_bulge_faces_mm` và `uncertainty_reserve_faces_mm` không âm. Profile phải phân loại rõ hai loại này; không tự chuyển reserve thành physical bulge để vượt qua validation. `body_size_local_mm` là giá trị suy ra; khi đầu vào có kèm giá trị này, phải kiểm tra khớp, không cho nó ghi đè công thức.

Ba mode trên là ba cách xây kích thước đầu vào, không phải ba thuật toán hoặc ba mục tiêu tối ưu. Cùng mode có thể dùng reserve khác nhau khi đã khai báo; không suy rằng chọn Measured/Conservative tự động cộng một mức tolerance cố định. Conservative theo một ước lượng cụ thể không bảo đảm luôn lớn hơn Measured của mọi lô.

Số đo gốc và quy tắc chọn số đo đại diện theo [06](06_MEASUREMENT_AND_FIELD_REVIEW.md). Cùng tập mẫu, quy tắc và chuyển đổi đơn vị phải tạo cùng kích thước chuẩn hóa. Thay nguồn/lô/quy tắc/kích thước liên quan phải version profile và Job; không ghi đè snapshot đã dùng để solve.

Envelope chưa cộng gap có kích thước `E_i=B_i+U_i_minus+U_i_plus`. Collision kiểm trên E; support kiểm trên B. Nếu body là kích thước ước lượng, support chỉ là kết quả của **mô hình hộp chữ nhật đã khai báo**, không chứng minh carton thực không lún hoặc chịu được tải.

Viewer vẽ body và có thể bật lớp reserve trong suốt. Nominal là thông tin so sánh; không tự đặt một hộp nominal ở chính giữa measured body nếu không có offset đo được. Với profile conservative có offsets bulge đã khai báo, có thể vẽ nominal như một lớp minh họa có nhãn ước lượng.

### 3.2. Giới hạn được chọn cho stack pilot

Khi bật policy `BOX_MODEL_FULL_BASE`:

- Reserves theo **world Z** của orientation đang xét phải bằng 0; `gap_z=0`; clearance khỏi sàn bằng 0.
- Kích thước **vật lý** theo Z vẫn có thể là số đo hoặc nominal cộng bulge. Không cấm carton có chiều cao phồng/ước lượng.
- Không có lớp đệm/kê ảo. Dunnage có chiều dày chỉ được dùng nếu được mô hình hóa thành đối tượng/đế chịu lực trong capability sau này.
- Nếu một orientation làm reserve local nằm theo world Z, profile đó chưa được stack pilot hỗ trợ. Có thể đề xuất thu hẹp allowed rotations, nhưng phải ghi thành Job revision rõ ràng trước khi chạy; nếu không thu hẹp, trả `UNSUPPORTED_PROFILE`. Không xóa reserve hoặc silently bỏ rotation để chạy tiếp.

Quy tắc này tránh dùng khoảng không đứng làm mặt đỡ. Reserves/gap X/Y vẫn có thể tạo tiếp xúc giả trên envelope; vì vậy native equilibrium trên envelope **không thay thế** kiểm tra body ở §8.

## 4. Tọa độ và sáu orientation có dấu

Canonical: gốc ở **cửa–trái–sàn**, nhìn từ cửa vào; `+X` vào cuối cont, `+Y` sang phải, `+Z` lên. Placement neo tại **góc nhỏ nhất của BODY**, không phải góc envelope. `body_origin_mm=[x,y,z]`, `body_size_mm=[dx,dy,dz]` là extents body **sau rotation trong world axes**. Miền AABB là `[x,x+dx)×[y,y+dy)×[z,z+dz)`; chạm mặt không phải overlap.

Sáu token dưới đây là sáu tư thế đại diện được chọn; không khẳng định biểu diễn đủ 24 tư thế gắn nhãn mặt của một hộp. Hàng trong bảng cho biết mỗi **world axis đọc local axis nào và dấu nào**; ma trận orientation có định thức +1.

| Token | world X | world Y | world Z | World extents |
|---|---|---|---|---|
| `XYZ` | +local X | +local Y | +local Z | `[L,W,H]` |
| `YXZ` | +local Y | −local X | +local Z | `[W,L,H]` |
| `ZYX` | +local Z | +local Y | −local X | `[H,W,L]` |
| `YZX` | +local Y | +local Z | +local X | `[W,H,L]` |
| `XZY` | +local X | +local Z | −local Y | `[L,H,W]` |
| `ZXY` | +local Z | +local X | +local Y | `[H,L,W]` |

Phép đổi chính xác: nếu world trục `j` lấy local trục `i`, với điểm body local `q_i∈[0,B_i]` và world body origin `p_j`, thì `world_j=p_j+q_i` khi dấu dương, và `world_j=p_j+B_i−q_i` khi dấu âm. World size là `B_i`. Với mọi cặp allowance/reserve ở trục i: dấu dương giữ minus/plus; dấu âm đổi chỗ minus/plus.

Solver có thể chỉ mã hóa hoán vị extents. Adapter phải thử mapping thực tế của version được pin; không suy từ số enum hoặc tên token mà bỏ dấu, origin hay chuyển hướng cửa. Ràng buộc riêng từng mặt nằm ngoài sáu tư thế này phải báo unsupported cho tới khi được mô hình hóa, không tự mở thêm end-flips.

**Renderer Three.js:** `scene_transform_id="door_front_y_up_v1"`; `T(x,y,z)=(y,z,−x)/1000`. Tâm mesh lấy `body_origin+body_size/2` rồi áp dụng T; scene extents là `(dy,dz,dx)/1000`, luôn dương. Camera ở phía scene Z dương nhìn vào cửa. Đây là đổi hệ trục, có định thức −1, không phải Euler rotation để đưa thẳng vào quaternion. Nếu thêm face labels/normals/local pose, phải đổi basis nhất quán; chi tiết chuyển động ở [04](04_AI_AND_3D_CONTRACT.md).

## 5. Encode envelope, gap và clearance vào solver

Policy dùng `container_clearance_faces_mm=C` theo sáu mặt **world** và `inter_item_gap_world_mm=g=[gx,gy,gz]`. Clearance và gap không xoay theo carton. Chúng khác bulge và reserve. Floor clearance `C_z_minus=0` và `g_z=0` trong stack pilot; clearance trần có thể khác 0.

Với container dimension `D_i`, usable dimension `V_i=D_i−C_i_minus−C_i_plus` phải dương. Sau rotation, tính body size `B^w_i` và reserves `U^w_i_minus/plus`. Cho một lần solve với **orientation cố định của từng item**, encoding nguyên mm là:

```text
E_i                 = B^w_i + U^w_i_minus + U^w_i_plus
solver_item_size_i  = E_i + g_i
solver_bin_size_i   = V_i + g_i
envelope_origin_i   = solver_origin_i + C_i_minus
body_origin_i       = envelope_origin_i + U^w_i_minus
```

Gap thêm vào mặt dương; phần thêm cuối hàng được bù bằng `+g_i` ở virtual bin. Do đó hai envelope liền nhau cách nhau ít nhất g trên trục tách; mép ngoài không bị cộng thêm một gap ngoài clearance đã khai báo. Không cần chia gap lẻ thành nửa mm. Đây là encoding hộp theo trục, không phải phép đo khoảng cách Euclid giữa các góc.

**Khi cho solver tự xoay:** body và reserve local xoay cùng nhau, còn g là world spacing. Chỉ được inflate một item local rồi cho xoay tự do nếu chứng minh phép encode đó cho cùng extents ở mọi orientation được phép. Ví dụ `gx=gy`, upright rotations và `gz=0` thường cho mapping đơn giản; tilt hoặc gap bất đẳng hướng cần mapping orientation-specific đã được thử. Không tự tạo sáu item types độc lập vì có thể nhân bản cùng một UID. Nếu adapter chưa hỗ trợ, giới hạn rotations/gap profile được phép hoặc báo `UNSUPPORTED_PROFILE`; không âm thầm đổi gap world thành gap local.

Sau khi chuẩn hóa, validator tự kiểm lại body/envelope containment và gap. Với hai envelope a,b, điều kiện separation trên ít nhất một world axis i là `a.end_i+g_i≤b.start_i` hoặc chiều ngược lại. Với support, chỉ dùng **BODY top/bottom**, không dùng `solver_item_size` có gap.

**Hiển thị phần dư sau tolerance:** đối với một hàng một chiều đã xác định và orientation cố định, tổng kích thước cần theo cấu hình là tổng body world + tổng reserve world theo trục đó + `(n−1)*gap`. Phần dư bằng usable dimension sau wall clearance trừ tổng này. Chỉ tính khi các điều kiện của mô hình hàng tại [07](07_RESULT_PRESENTATION_AND_MARGIN.md) được đáp ứng; không gán số này cho mọi layout bất kỳ. Không trừ reserve/gap/wall clearance lần nữa, không gọi phần dư là tolerance mới và không đồng nhất nó với một khe trống liên tục trong 3D. Dư âm chỉ bác bố trí hàng đang xét, không chứng minh toàn bài toán vô nghiệm.

Ví dụ cảnh báo đã được giải quyết bằng policy: hai body cao 500 mm với virtual reserve Z ±10 mm sẽ thành hai envelope cao 520 mm. Nếu coi envelope chạm nhau là body tiếp xúc sẽ sai. Stack pilot từ chối profile đó; người dùng phải khai báo chiều cao ngoài thực/ước lượng phù hợp hoặc dùng chế độ nghiên cứu không công bố support PASS.

## 6. Mục tiêu và required units

`goal.target_uids` là tập được phép xét/xếp, mặc định mọi UID cho cả hai mode. Tập này phải chứa mọi required UID; UID ngoài tập vẫn được đối soát trong unplaced với `EXCLUDED_BY_TARGET_SELECTION`. Không được giấu hàng ngoài mục tiêu.

| Mode | Điều kiện `GOAL01` | Tối ưu thứ cấp |
|---|---|---|
| `CAN_ALL_FIT` | Mọi target UID được xếp; mọi required UID được xếp. | Tìm phương án đạt ràng buộc; fill không được đổi lấy việc bỏ target. |
| `BEST_FEASIBLE_PARTIAL` | Mọi required UID được xếp; optional có thể chưa xếp. | Policy mặc định: ưu tiên số optional được xếp, rồi nominal volume của optional; ghi `priority_policy_id`. |

`GOAL01` được tính lại từ Job và tập placed UIDs, luôn required. Không lấy cờ goal của solver làm kết luận. Một candidate hợp lệ hình học nhưng thiếu required có thể lưu để chẩn đoán; nó không được mang nhãn hoàn thành mục tiêu.

**Native candidate:** official `box.add_item_type(..., copies=N, copies_min=R)` có trong source đã đọc [S1,S3]. R là số required trong item type tương đương. Với all-fit, probe `copies_min=copies` hoặc objective feasibility/all-fit được artifact thực tế hỗ trợ. Với partial, optional profit và cách so sánh candidate phải ánh xạ policy. Không mặc định profit=volume, không dùng trọng số rất lớn chưa kiểm tra tràn/độ chính xác để tuyên bố lexicographic tối ưu.

Có thể dùng một pass ưu tiên số optional và xếp hạng những candidate hợp lệ đã tìm được theo `(optional_count, optional_nominal_volume)`; phải ghi rõ khả năng tìm kiếm của adapter và chỉ gọi **phương án tốt nhất tìm thấy trong ngân sách**, không tuyên bố nghiệm tối ưu. Nếu cần tối ưu thứ tự ưu tiên nghiêm ngặt, chỉ thêm mapping/pass tiếp theo sau probe cụ thể, không dựng orchestration nhiều solver.

MVP không nhận một trường priority tùy ý rồi bỏ qua. Chỉ chọn `priority_policy_id` có mapping/version được hỗ trợ; ưu tiên riêng theo kiện/SKU/đơn hàng chỉ thêm khi semantics, schema và mapping đã chốt. Input yêu cầu policy chưa hỗ trợ phải được báo rõ, không âm thầm thay bằng volume.

Candidate thiếu target dùng `TARGET_UNITS_MISSING`; candidate partial thiếu required dùng `REQUIRED_UNITS_MISSING`. Đây là sự thật đối với candidate, không hàm ý solver đã chạy. `TARGET_UNITS_NOT_FOUND_IN_BUDGET` chỉ dùng khi đã có run thực sự tìm kiếm theo ngân sách và không tìm được nghiệm mục tiêu, không phải chứng minh vô nghiệm. `TARGET_UNITS_PROVEN_INFEASIBLE` chỉ dùng khi lưu được proof/bound hợp lệ cho đúng bài toán/ràng buộc; một candidate bị support validator từ chối không phải proof.

## 7. Ma trận solver: SEARCH / CHECK / REPAIR

Official PackingSolver là **ứng viên đầu tiên**, không phải engine đã được nghiệm thu. Source, wheel tồn tại và runtime trên máy đích là ba mức bằng chứng khác nhau.

| Ràng buộc / chức năng | SEARCH: trong tìm kiếm | CHECK: kiểm nghiệm | REPAIR: hậu xử lý | Quyết định v4.2 |
|---|---|---|---|---|
| Hộp, bounds, orientations | Có trong capability source | Validator body/envelope độc lập bắt buộc | Không dựa vào tự sửa ứng dụng | Probe mapping/âm tính. |
| `copies`, `copies_min`, kg/payload | API/source có; hành vi pinned artifact phải thử | Đối soát UID, kg, `GOAL01` độc lập | Repair không được bỏ required rồi báo thành công | Ưu tiên thử API native trước cách ghép phức tạp. |
| Static equilibrium | Tài liệu nói tree search chưa mô hình hóa trực tiếp | Upstream kiểm nghiệm theo hình học đưa vào | Drop rồi có thể remove các kiện; không chèn lại | Evidence riêng `E01`, không thay support body [S2]. |
| Maximum weight above | Tương tự: chưa là search constraint trực tiếp | Upstream phân bổ lực; có tính optimistic về độ cứng | Có thể remove và bỏ lỡ bố trí chịu tải phù hợp | `S02` ứng dụng kiểm theo policy body; đo tỷ lệ tìm được nghiệm [S2]. |
| `BOX_MODEL_FULL_BASE` trên body | Chưa chứng minh native search hỗ trợ | `S01` post-check độc lập | Chưa có recovery được chứng minh | Không gọi supported optimization chỉ vì biết reject. |
| Door / insertion route | Không được solver box chứng minh | Module đường đi riêng nếu bật | Không tự sửa đường đi bằng đổi nhãn | Theo [04](04_AI_AND_3D_CONTRACT.md). |
| Reefer zones, floor pressure, securing, deformation | Ngoài pilot | NOT_CHECKED / ngoài phạm vi | Không có | Không mở capability ngầm. |

Native static stability chỉ biết hộp đã truyền vào; nếu đó là envelope có padding X/Y, `E01` phải ghi `geometry_model=SOLVER_ENVELOPE`. Nó không phải bằng chứng body carton tiếp xúc đúng. Tìm nhiều candidate rồi kiểm lại chỉ là chiến lược phục hồi khi có probe cho thấy hữu ích; retry phải có tổng ngân sách. Không có candidate đạt thì trả kết quả không đạt/chưa tìm thấy, không lặp vô hạn hay hạ policy.

`SOURCE_ONLY` nghĩa đã thấy API/tài liệu; chỉ nâng thành `SUPPORTED_FOR_DECLARED_PROFILE` sau fixture trên artifact pin đạt. `POST_ONLY` mô tả khả năng kiểm candidate, không tự mang nghĩa tìm được candidate tốt. Unsupported required constraint phải chặn tuyên bố hỗ trợ; có thể tiếp tục probe synthetic tách biệt theo handoff.

**Windows:** PyPI đã có official wheel `0.1.1373-cp312-abi3-win_amd64.whl` ngày 15-11-2026 [S4]. Không cần mặc định tự build C++. Local phải ghi đúng version/hash artifact và Python/OS, rồi thử import, API, solve và offline package; sự tồn tại của wheel chưa chứng minh các bước đó đã đạt.

## 8. Validator độc lập

| Check | Bắt buộc và cách đánh giá |
|---|---|
| `I01` | Plan/Run trỏ đúng immutable Job: id, revision, hash; kiểm source/preset/profile revision. |
| `I02` | UID duy nhất, không lạ; placed XOR unplaced phủ đúng toàn bộ Job; không xếp UID ngoài target. |
| `I03` | Cargo type, kg, derived body/envelope, orientations khớp Job; không tin extents do solver/export tự khai. |
| `G01` | Input/placement integer mm, body extents dương; không NaN, tọa độ body âm. Negative staging X chỉ thuộc replay. |
| `G02` | Body và envelope đúng usable bounds/clearances; virtual gap cuối hàng không bị hiểu thành hàng thực vượt cont. |
| `G03` | Body/envelope không overlap; gap theo §5. Vùng cấm chỉ checked khi thuộc profile được hỗ trợ. |
| `W01` | Cộng gross kg của placed UIDs từ Job, đối chiếu payload; khối lượng unplaced báo riêng. |
| `R01` | Rotation thuộc tập được phép và được adapter hỗ trợ; extents, face sign, origin đổi đúng. |
| `GOAL01` | Required/target semantics §6. Required trong cả hai mode. |
| `S01` | Required khi dùng `BOX_MODEL_FULL_BASE`: kiểm đỡ trên **body** và không đặt hàng lên body có `stackability=false`; không phụ thuộc có dữ liệu sức chịu nén hay không. |
| `S02` | Required khi Job policy yêu cầu check này, kể cả khi còn thiếu giới hạn tải. Nếu optional thì vẫn báo trạng thái và dữ liệu thiếu; unknown strength không được biến thành PASS hoặc FAIL. |
| `E01` | Evidence upstream equilibrium riêng; ghi model/options/version; không phải independent physical proof. |
| `D01`, `D02` | Cửa/route tùy capability; chưa chạy phải NOT_CHECKED. Không suy D02 từ D01. |

### `BOX_MODEL_FULL_BASE`

Body ở `z=0` được floor đỡ theo mô hình sàn phẳng của pilot. Body có `z>0` phải có hợp các hình chữ nhật tiếp xúc với **top body** bên dưới tại đúng cao độ đáy, phủ 100% diện tích đáy. Diện tích tính theo **union**, không cộng chồng các phần giao. Không cho floating hoặc overhang theo policy này. Đây là quy tắc pilot bảo thủ, không phải khẳng định mọi carton thực đều bắt buộc 100% support.

Lập đồ thị `lower → upper` khi có tiếp xúc body dương tại đúng Z. Với mỗi box dưới, tải trên bảo thủ bằng tổng gross mass của **tập UID hậu duệ duy nhất**; không cộng chính nó và không cộng trùng một UID qua nhiều nhánh. Một kiện trên có nhiều box đỡ thì toàn bộ tải hậu duệ được tính vào mỗi box đỡ, không chia theo tỷ lệ diện tích để làm nhẹ giả định. Cách này có thể từ chối phương án thực tế chịu được; đó là giới hạn policy cần đo trong pilot, không phải lý do hạ giới hạn âm thầm.

`stackability=false` không cho kiện khác được đỡ trên box đó; S01 kiểm contact graph ngay cả khi không có strength data và S02 là optional. Khi `max_weight_above_kg` không biết, giữ `null`, không điền infinity hoặc zero như dữ liệu thật. Chuỗi `"0.000"` là **giới hạn đã khai báo bằng 0 kg**, khác với `null` là **chưa biết**. Ngưỡng S02 và khối lượng dùng Decimal/gram như §2.

### Trạng thái S02 và bằng chứng theo UID

S02 đánh giá từng UID được xếp từ contact graph body nói trên. Với mỗi UID, báo giới hạn đã khai báo, tập descendant UID duy nhất, tổng tải phía trên, trạng thái và lý do. Khi phép tính lỗi, giữ chi tiết lỗi thay vì dựng tải hoặc giới hạn giả. Đây là evidence của mô hình và dữ liệu khai báo, chưa chứng minh sức chịu nén ngoài hiện trường.

| Trường hợp của một UID được xếp | S02 của UID | Ý nghĩa |
|---|---|---|
| Giới hạn đã biết, tải trên ≤ giới hạn | `PASS` | Đạt phép so sánh trong mô hình đang khai báo. |
| Giới hạn đã biết, tải trên > giới hạn | `FAIL` | Có vi phạm giới hạn đã khai báo. |
| Giới hạn `null`, kể cả tải trên bằng `"0.000"` | `NOT_CHECKED` | Thiếu dữ liệu giới hạn; không suy vi phạm hay đạt. |
| Không tính được tải/đồ thị theo mô hình | `ERROR` | Phép kiểm gặp lỗi; không đổi lỗi thành PASS hoặc FAIL. |

Với giới hạn `"0.000"`, không có tải phía trên thì PASS, có tải dương thì FAIL. Chính sách hiện hành **không thêm ngoại lệ `NOT_APPLICABLE` cho unknown strength ở kiện chưa chịu tải**, dù tất cả kiện đang nằm trên sàn. Nếu S02 required, unknown đó làm Plan INCOMPLETE khi chưa có required FAIL; nếu optional, Plan có thể đạt các required checks nhưng vẫn phải hiển thị S02 NOT_CHECKED và các UID chưa có dữ liệu.

Tổng hợp S02 theo thứ tự: có UID FAIL → FAIL; nếu chưa có FAIL nhưng có ERROR → ERROR; nếu chưa có FAIL/ERROR nhưng có NOT_CHECKED → NOT_CHECKED; còn lại PASS. Giữ toàn bộ evidence theo UID: một giới hạn đã vượt và một giới hạn chưa biết phải báo cả hai, không xóa unknown khi tổng hợp thành FAIL. Bộ tham chiếu trả `per_uid` trong report nội bộ; khi lưu/export, dùng trường `checks[].evidence` hiện có hoặc artifact bổ trợ có tham chiếu. Không thêm field bắt buộc vào schema Plan `0.2.0`.

Không cần dựng bộ giải cân bằng vật lý độc lập thứ hai cho pilot. Mục tiêu validator là nhất quán inventory, geometry và policy đã tuyên bố; crush strength, độ ẩm, biến dạng, thao tác và securing vẫn cần dữ liệu/kiểm chứng khác.

## 9. Job, Run, Plan và trạng thái bất biến

`options.time_budget_s`, seed và cấu hình thuật toán không đổi ràng buộc thuộc RunRecord, không thuộc feasibility hash. Native flags làm đổi ràng buộc phải được suy từ Job policy và ghi lại trong provenance; không đưa một thay đổi feasibility vào Run options để tránh tạo revision. Thay container/cargo/profile/goal/required checks/clearance tạo Job revision mới. Mỗi run giữ snapshot cũ; không sửa file snapshot để làm khớp giao diện mới. Hai run so sánh có thể có **hai job_hash khác nhau**. Nếu triển khai UI so sánh, nó hiển thị input diff và nguồn từng kết quả; mức tối thiểu lưu hai snapshot/metadata để đối chiếu.

| Trục | Giá trị / quy tắc |
|---|---|
| `run_state` | `DRAFT`, `RUNNING`, `COMPLETED`, `TIMEOUT`, `CANCELED`, `ERROR`: chỉ vòng đời chạy. |
| Check status | `PASS`, `FAIL`, `NOT_CHECKED`, `NOT_APPLICABLE`, `ERROR`; có `required`, `method`, `evidence`. Không thấy row required tương đương chưa kiểm. |
| `plan_validation` | `VALIDATED_DECLARED_CHECKS`, `FAILED`, `INCOMPLETE`, `STALE`. Required FAIL ưu tiên FAILED; nếu chưa có FAIL nhưng required thiếu/NOT_CHECKED/ERROR thì INCOMPLETE. |
| `goal_result` | `ALL_TARGET_UNITS_PLACED`, `REQUIRED_PLACED_PARTIAL`, `TARGET_UNITS_MISSING`, `REQUIRED_UNITS_MISSING`, `TARGET_UNITS_NOT_FOUND_IN_BUDGET`, `TARGET_UNITS_PROVEN_INFEASIBLE`. Hai trạng thái MISSING chỉ nói về candidate; hai trạng thái sau cùng cần evidence tìm kiếm/proof. Không lấy COMPLETED của run làm goal success. |
| Disclosure | Luôn `OPERATIONAL_SAFETY_NOT_CERTIFIED`; playback chưa kiểm đường đi có `UNVERIFIED_LOADING_PATH`. |

Tập required checks lấy từ **Job policy và core invariants**, không tin cờ `required=false` do solver/candidate tự trả. `NOT_APPLICABLE` của required check chỉ hợp lệ khi validator chứng minh điều kiện không áp dụng, không do solver không hỗ trợ. Nhãn thành công cần đồng thời: active id/revision/hash khớp; required checks PASS hoặc true N/A; GOAL01 PASS. Geometry candidate thiếu required vẫn có thể được lưu chẩn đoán và xem 3D với nhãn rõ, nhưng không thành plan hoàn tất.

| Required checks và kết quả thực tính được | `plan_validation` |
|---|---|
| Có ít nhất một required FAIL | `FAILED`, ưu tiên cả khi check khác thiếu, NOT_CHECKED hoặc ERROR. |
| Chưa có required FAIL, nhưng còn required row thiếu, NOT_CHECKED hoặc ERROR | `INCOMPLETE`. |
| Mọi required check đã có bằng chứng PASS, hoặc true N/A theo quy tắc đã chứng minh | `VALIDATED_DECLARED_CHECKS`, cùng các điều kiện nguồn/currentness và GOAL01 ở trên. |

Một row bị bỏ khỏi báo cáo không được che vi phạm đã được validator độc lập tính ra: required FAIL đã biết vẫn ưu tiên FAILED. Ngược lại, không tự nâng một báo cáo thiếu required coverage thành thành công chỉ vì có thể tính lại check còn thiếu. Optional check không quyết định kết luận của tập required; trạng thái optional chưa biết/lỗi/thất bại vẫn được báo rõ. Không gỡ S01 của `BOX_MODEL_FULL_BASE` chỉ vì S02 optional.

Nếu capability/check required nằm ngoài phạm vi đã triển khai, runtime phải báo unsupported hoặc ERROR và không nhận là đã kiểm đạt. Bộ fixture tham chiếu có thể dừng với lỗi phạm vi rõ ràng `UNSUPPORTED_REQUIRED_CHECK`; điều này chưa phải bằng chứng cargo không thể xếp. Bộ kiểm hữu hạn của gói chưa chứng minh quy tắc true N/A cho required check nào: required `NOT_APPLICABLE` không được nó nâng thành thành công.

Run TIMEOUT/ERROR có thể giữ candidate đã kiểm của **chính run đó**, nếu adapter có khả năng lưu an toàn; không lấy kết quả run trước làm kết quả mới. Run không có candidate thì không dựng Plan PASS giả.

STALE là trạng thái đối với Job đang mở: active `job_id`, `job_revision` **và** `job_hash` phải cùng khớp. Hash bằng nhưng revision/id khác vẫn là archived result, không tự reuse trong MVP. Nếu sau này có adopt/revalidation thì là thao tác rõ ràng tạo attribution mới. Không sửa evidence Plan đã lưu để đánh dấu stale; UI/export trạng thái hiện hành bọc tham chiếu archived Plan và cảnh báo STALE, giữ nguyên evidence/hash gốc.

## 10. Hash và tính tái lập

`hash_contract_version="v42-canonical-json-1"`. Dùng SHA-256 trên canonical JSON UTF-8: `ensure_ascii=false`, key được sort, separators gọn `,` và `:`, không NaN. Trước hash, validator chuẩn hóa kg như §2; geometry vẫn integer. Không trim/đổi Unicode hay làm tròn sau khi snapshot đã được tạo.

- Mảng mang nghĩa tập được sort bằng khóa chuẩn: `cargo_types` theo `cargo_type_id`; `cargo_units`, placements, unplaced theo UID; target UID/check ID/allowed rotations theo chuỗi. Mảng mang nghĩa thứ tự như path segments hoặc sequence steps giữ nguyên thứ tự.
- `job_hash` loại các khóa top-level `job_hash`, `job_id`, `job_revision`, `created_at`, `updated_at`. Giữ `kind`, `schema_version`, `hash_contract_version`, feasibility inputs, goal, policy và nguồn/profile revisions. Ngày đo nằm trong nguồn không bị xóa chỉ vì cũng là timestamp. Run options không nằm trong payload Job.
- `plan_hash` lấy toàn bộ Plan chuẩn hóa **trừ chính `plan_hash`**. Bao gồm schema, `source` gồm job id/revision/hash/run id, placements, unplaced, checks/goal/validation, evidence/disclosure và policy version. Không chứa replay/camera/speed; chúng thuộc replay artifact riêng.
- Hash là dấu vết nội dung, không là chữ ký chứng nhận dữ liệu thật hay kết quả solver đúng. Cùng Job/options không bảo đảm solver luôn sinh cùng Plan; lưu version/seed/options thực tế để đối chiếu.

Các ví dụ trong gói là synthetic, được kiểm cấu trúc và hash theo phạm vi QA đã công bố. Run ví dụ có thể là `run_state=DRAFT`, `solver=null`, `evidence_kind=SYNTHETIC_HAND_AUTHORED`; run ID khi đó chỉ là attribution của fixture, không chứng minh đã solve. QA có thể kiểm placements viết tay để minh họa Plan đầy đủ hoặc Plan FAILED do thiếu required. Chúng không được ghi là output của solver chưa chạy. Local cần biến contract thành schema/tooling runtime phù hợp; không thêm digital signing hay hạ tầng chứng thực nếu chưa có nhu cầu.

## 11. Hợp đồng thực thi và dữ liệu phục vụ người dùng

### 11.1 Schema, kiểm tra nghiệp vụ và test vectors

[schemas/README.md](schemas/README.md) chỉ rõ phạm vi JSON Schema tham chiếu cho Job, RunRecord, Plan và ReplayManifest. Schema kiểm hình dạng, trường/enum/version và các điều kiện cục bộ được mã hóa. UID duy nhất theo khóa, source khớp, hash, phạm vi target, GOAL01, support, geometry, payload, trạng thái và bằng chứng vẫn phải do kiểm tra nghiệp vụ thực thi. Một Plan FAILED có cấu trúc hợp lệ phải vượt schema nhưng bị phân loại thất bại đúng ở lớp nghiệp vụ.

GUI/import/adapter dùng chung đường chuẩn hóa và validation. Unknown version hoặc trường constraint chưa hỗ trợ phải được báo rõ; không đọc rồi âm thầm bỏ trường. Local có thể dùng runtime model phù hợp thay JSON Schema nếu giữ hợp đồng và các ca âm. Không tạo mạng service hoặc framework mới chỉ để dùng schemas.

Backend là nơi tạo canonical hash. Frontend dùng hash nhận từ backend làm tham chiếu; chỉ viết thêm bộ hashing khi có nhu cầu cụ thể. [examples/contract_vectors.json](examples/contract_vectors.json) cung cấp các giá trị đối chiếu cho signed rotations, body/envelope/corner/center/scene và hashes. Các vector biến đổi có reserve Z có thể dùng thử toán học dù profile stack sẽ từ chối chính cấu hình đó; không nâng geometry vector thành Plan đạt policy.

Runtime QA cần đi qua parser/import, adapter, viewer và export thực; các script trong `qa/` chỉ kiểm tài liệu/schema/ví dụ của gói. Không dùng PASS của package QA thay cho evidence M1.

Patch v4.3.1 thêm [strength vectors](examples/strength_vectors_v431.json) và [kiểm hồi quy S02/trạng thái](qa/check_v431_strength.py): floor/stack unknown, giới hạn đã biết gồm 0, tải vượt và unknown cùng tồn tại, required/optional, support độc lập và required coverage thiếu/lỗi. API tham chiếu `computed_check_report` trả các check record kèm evidence, `computed_checks` trả **status string cho mọi check** và `reduce_plan_validation` tổng hợp required checks; caller phải so sánh trạng thái tường minh, không dùng truthiness của chuỗi. Đây là fixture viết tay và phép kiểm hữu hạn, không phải output solver hoặc validator sản phẩm hoàn chỉnh.

### 11.2 Nguồn bằng chứng và dữ liệu bổ trợ

`SYNTHETIC_HAND_AUTHORED` giữ nghĩa ví dụ viết tay; `RUNTIME_EXECUTION` của RunRecord chỉ mô tả lần chạy ứng dụng thực; `SOLVER_OUTPUT` của Plan chỉ dùng khi placements thực sự xuất phát từ solver rồi được adapter chuẩn hóa; `DERIVED_FROM_SOLVER_PLAN` của ReplayManifest chỉ nói replay do ứng dụng dựng từ Plan đó. Các nhãn này do ứng dụng tạo, không phải field được upstream bảo đảm trả về. Run đang chờ hoặc bị lỗi không tự trở thành bằng chứng đã có output. Nguồn dữ liệu synthetic trong Job vẫn phải hiển thị ngay cả khi solver đã chạy thật trên Job đó.

Bảng số đo gốc, quy tắc tổng hợp, pilot case, nhận xét hiện trường, margin explanation và diagnostic presentation là các artifact bổ trợ có nguồn/tham chiếu riêng. Không chèn các bản giải thích này vào immutable Plan để làm đổi hash đã phát hành. Nếu việc sửa chúng thay đổi kích thước/constraint/source được Job dùng, phải tạo Job revision và tính lại phương án. Nhận xét field thuần túy không được tự sửa placements hoặc làm thay đổi plan_hash.

### 11.3 Ý nghĩa hiển thị và export

Thông báo gồm điều đã biết, phạm vi kết luận và hành động phù hợp; quy tắc chi tiết ở [07](07_RESULT_PRESENTATION_AND_MARGIN.md). Candidate bị từ chối khác với input đã có proof không đáp ứng; time budget hết khác với chứng minh vô nghiệm; unsupported khác với hàng thật không thể xếp. Khi chỉ có unplaced mà không có lý do riêng đáng tin cậy, giữ nguyên unknown.

Tóm tắt trạng thái, phần dư, nguồn kích thước và sheet review của XLSX phải lấy từ cùng snapshot/Plan. Người dùng không phải nhập UID/hash/run ID thủ công; ứng dụng sinh và điền các trường tham chiếu, còn giao diện tập trung vào SKU/lô, số đo và tác vụ.

## 12. Những probe quyết định trước khi mở rộng

Thực hiện theo [handoff](03_LOCAL_AGENT_HANDOFF.md), với dataset synthetic trong khi chờ lô/container thực: artifact/API Windows; kg + `copies_min`; all-fit/partial có required âm tính; mapping sáu rotations và lot identity; envelope/body/support và gap encoding; candidate đã repair vẫn đạt GOAL01; một scene data-driven khớp export. Bài test build chi tiết ở [02](02_ACCEPTANCE_AND_PILOT.md).

Nếu post-check thường xuyên loại candidate, phải ghi lý do và kết luận profile chưa được tối ưu hỗ trợ. Chọn một thu hẹp rõ ràng hoặc phương án recovery có bằng chứng trước khi tăng engine/runtime. Không có yêu cầu dựng đầy đủ physics, multi-container hay AI runtime để hoàn thành các probe này.

## 13. Nguồn kỹ thuật và giới hạn bằng chứng

- **[S1]** [PackingSolver — box](https://fontanf.github.io/packingsolver/box.html): Python API, `copies_min`, rotations, default weight, static stability và weight-above. Đã đọc tài liệu; chưa chạy thử tại máy đích.
- **[S2]** [Static stability and maximum weight above](https://fontanf.github.io/packingsolver/internals/box/static_stability.html): mô hình rigid-body/contact, optimistic force distribution, thuật toán check/repair có thể xóa kiện. Không coi đây là mô hình vật liệu carton.
- **[S3]** [Python box binding tại SHA đã nghiên cứu](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/python/src/box.cpp): đã xác minh source có `copies_min`, explicit weight, `maximum_weight_above`, setter stability. [Objectives](https://fontanf.github.io/packingsolver/objectives.html) có mục feasibility; phải kiểm API/objective thực tế của artifact pin, không suy từ docs tổng quát.
- **[S4]** [PyPI packingsolver 0.1.1373](https://pypi.org/project/packingsolver/0.1.1373/): wheel Windows có thật; Python ≥3.12. Mức evidence là publication/provenance, chưa phải Windows acceptance.

Các công thức transform, gap, hash, GOAL01 và `BOX_MODEL_FULL_BASE` trong v4.2 là **quyết định thiết kế của ứng dụng**, không gán thành bảo đảm upstream hoặc tiêu chuẩn vận hành. Nguồn nghiệp vụ/an toàn và bản đồ finding xem [05](05_AUDIT_RESOLUTION_AND_SOURCES.md).

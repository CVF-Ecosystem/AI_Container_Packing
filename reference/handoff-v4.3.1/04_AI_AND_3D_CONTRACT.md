# 04 — Giao diện mở cho agent và mô phỏng chuyển động 3D

**Phiên bản:** v4.3.1 — 19-11-2026. **Trạng thái:** baseline thiết kế để local kiểm chứng và triển khai theo thẩm quyền hiện có. Tài liệu này không khẳng định đã chạy solver, cài Windows hay đóng hàng thực tế. Core schema vẫn `0.2.0`, không thêm mode hay mục tiêu tối ưu.

Đọc cùng [baseline MVP hiện hành](00_CURRENT_MVP_BASELINE.md), [hợp đồng kỹ thuật](01_TECHNICAL_CONTRACT.md), [nghiệm thu/pilot](02_ACCEPTANCE_AND_PILOT.md), [đo và đối chiếu thực địa](06_MEASUREMENT_AND_FIELD_REVIEW.md), [trình bày kết quả/khoảng dư](07_RESULT_PRESENTATION_AND_MARGIN.md) và [nhập/xuất/cập nhật dữ liệu](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md). Các bản trong `archive/` giữ lịch sử; v4.3.1 là hợp đồng hiện hành.

## 1. Phạm vi bắt buộc và phần mở rộng

| Nội dung | MVP hiện hành |
|---|---|
| Nhập/sửa bảng container, cargo và chính sách; chạy solver; xem/xuất kết quả | Bắt buộc, dùng được offline và không có tài khoản AI |
| Dùng chung dịch vụ kiểm tra đầu vào và tối ưu giữa GUI với adapter tương lai | Bắt buộc ở ranh giới nội bộ; chưa buộc mở API ra ngoài |
| Carton thật của phương án chuyển động từ staging đến vị trí tính được | Bắt buộc; gắn đúng UID, kích thước thân kiện, orientation và snapshot |
| Play/Pause/Next/Previous/Reset, tốc độ, bước hiện tại, chọn kiện, orbit/zoom | Bắt buộc |
| Tóm tắt mục tiêu, hàng chưa xếp, kiểm tra và lý do có bằng chứng | Bắt buộc; tổng quát trước, bấm vào mới mở chi tiết/UID/nguồn |
| Khoảng dư sau mọi allowance đã khai báo | Hiện cho hàng/vùng có scope được xác định; nếu không xác định được thì N/A, không dựng một số dư chung cho container |
| Kiểm tra đường qua cửa/va chạm liên tục trong mô hình chuyển động giới hạn | Tùy chọn có probe; phải công bố chính xác trạng thái |
| Adapter AI, CLI/API bên ngoài, MCP, màn hình chọn provider | Tùy chọn theo nhu cầu đã xác định; không phải điều kiện nghiệm thu MVP |
| Forklift/robot kinematics, biến dạng carton, physics engine, Blender, xác nhận an toàn vận tải | Ngoài MVP |

Giữ tên sản phẩm hiện tại không đồng nghĩa phải đưa LLM vào thuật toán xếp. Lợi ích của adapter AI phải được đo riêng khi có triển khai.

## 2. Dịch vụ dùng chung và sửa đầu vào

Luồng chuẩn: GUI hoặc adapter được phép gọi **InputService → Canonical Job → OptimizationService → SolverAdapter → kiểm tra độc lập → Plan/Replay/Export**. Đây là ranh giới chức năng; local có thể thực hiện bằng các hàm/module trong một tiến trình. Không cần service network, framework điều phối hay cơ sở dữ liệu riêng chỉ để đáp ứng tên gọi này.

### 2.1 Bảng dữ liệu có thể sửa

- **Container:** loại/ID, kích thước trong, vị trí và kích thước cửa nếu có, payload, nguồn và trạng thái xác minh. Không biến preset chưa đo thành dữ liệu đã xác minh.
- **Cargo:** `cargo_type_id`, SKU, lot/profile, số lượng, kích thước danh nghĩa và số đo theo mode, physical bulge, virtual reserve, khối lượng cả bì mỗi kiện, allowed orientations, required/optional và quy tắc xếp chồng. `priority_policy_id` chỉ chọn policy đã hỗ trợ; không có cột priority tùy ý bị solver bỏ qua.
- **Chính sách:** mục tiêu, target UIDs, gap/clearance, required checks và phiên bản chính sách. Budget/seed của một lần chạy thuộc RunRecord, không thuộc hash khả thi của Job.

Các kiểu, công thức và kiểm tra đơn vị tuân theo file 01. Khối lượng dùng decimal string chuẩn hóa ba chữ số thập phân; dữ liệu có độ chính xác lớn hơn phải báo lỗi để xử lý rõ, không âm thầm làm tròn. Thiếu số đo, khối lượng hay nguồn không được tự biến thành 0 hoặc dữ liệu đã kiểm chứng.

Ba chế độ đã có là **Danh nghĩa / Đo thực tế / Bảo thủ** (`NOMINAL / MEASURED / CONSERVATIVE`). Đây là cách chọn kích thước body; không phải ba thuật toán solver, ba mục tiêu hay một chức năng mới. MEASURED dùng kích thước ngoài đã đo, không cộng physical bulge lần nữa. Chọn mode/profile nào thì summary, 3D, export và khoảng dư dùng cùng snapshot đó. Nguồn đo và lô được trình bày theo [06](06_MEASUREMENT_AND_FIELD_REVIEW.md).

**Giao diện thường dùng:** người dùng nhập SKU/lô, số lượng, kích thước, kg, hàng bắt buộc và hướng đặt. UID, `cargo_type_id` và hash được hệ thống sinh; không bắt người dùng gõ ID kỹ thuật để tạo Job. Reserve, source, target set và policy chi tiết mở ở phần nâng cao; thông tin khái quát hiển thị trước, chi tiết khi cần.

### 2.2 Revision và proposal

Mọi thay đổi đã áp dụng tạo revision mới qua cùng InputService. GUI có thể sửa/apply theo quyền hiện có; không cần dựng vòng phê duyệt lại cho từng thao tác đã được cho phép.

Một `UpdateProposal` tối thiểu chứa **`expected_job_id`, `expected_job_revision`, `expected_job_hash`**, patch, nguồn/actor và lý do. Ứng dụng lấy expected tuple từ snapshot làm nền của proposal; không bắt người dùng gõ hash. Proposal chỉ là diff; chỉ một hành động `apply_input_patch` được phép mới thay đổi Job. Có thể dùng cùng quy tắc cho GUI, import và script mà không cần AI.

**Compare và commit phải nguyên tử đối với mọi đường ghi.** InputService thực hiện dưới cùng lock hoặc single-writer queue: so expected tuple với active Job → áp patch lên bản tạm → kiểm dữ liệu → tạo revision `current + 1` và tính lại hash → commit/công bố snapshot mới. Có thể parse và chuẩn bị dữ liệu tạm trước đó, nhưng phải kiểm lại expected tuple bên trong thao tác được bảo vệ. Hai lời gọi cùng expected tuple chỉ được tối đa một commit; lời gọi còn lại trả `STALE_PROPOSAL`, không tự áp patch lên revision mới. Không cần database hay cơ chế phân tán để đáp ứng bản local.

Hash nhận diện **nội dung** làm nền; tính nguyên tử ngăn **hai lần ghi cùng thắng**. Chỉ thêm hash vào proposal rồi kiểm ngoài lock không giải quyết race. Mọi lỗi parse, validation, conflict hoặc ghi dữ liệu phải giữ nguyên active Job và revision/hash trước thao tác; không công bố revision mới trước khi commit thành công.

Import snapshot phải kiểm nội dung và tính lại hash trước khi so identity; không tin hash do file tự khai. Quy tắc tối thiểu:

| Snapshot được nhập | Xử lý |
|---|---|
| Cùng `job_id`, `job_revision` và hash đã kiểm lại | No-op hoặc dùng lại snapshot đã lưu; không coi là chỉnh sửa mới, ghi đè metadata lịch sử hay tự đổi active Job khác |
| Cùng `job_id`, `job_revision` nhưng khác hash đã kiểm lại | `IMPORT_REVISION_CONFLICT`; từ chối hoặc tạo Job mới bằng thao tác rõ, không ghi đè bản đã lưu |
| Revision cũ hoặc snapshot khác với active Job | Có thể mở như lịch sử; muốn thay dữ liệu hiện hành phải đi qua cùng InputService/expected tuple, tạo revision mới hoặc Job mới theo thao tác đã chọn |

Hash giống nhau nói về các trường tham gia hợp đồng hash, không chứng minh toàn bộ bytes/metadata giống nhau: file 01 loại một số trường như timestamps khỏi Job hash. Nếu bản import trùng tuple nhưng khác metadata bị loại khỏi hash, ghi nhận sai khác khi cần và giữ metadata lịch sử đã lưu. Không tái sử dụng cặp ID/revision đã lưu để gán nội dung khác. Các giới hạn parse, xử lý text và round-trip import/export nằm ở [08](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md); A21 kiểm đường ghi thực, không dùng mock thay bằng chứng chống mất cập nhật.

Không cho agent tự bỏ hàng required, đổi số đo thành giả định, hạ yêu cầu kiểm tra hoặc tăng phạm vi được phép để làm kết quả đẹp hơn. Những thay đổi đó cần nằm trong quyền đã cấp hoặc được người dùng chấp thuận qua diff, đồng thời tạo Job revision mới. Agent không được dùng dữ liệu tự suy đoán như nguồn đã đo.

## 3. Adapter AI/agent tùy chọn

| Thao tác nội bộ | Ý nghĩa |
|---|---|
| `get_job`, `inspect_schema`, `validate_input` | Đọc snapshot/schema và kiểm tra đầu vào |
| `propose_input_patch` | Tạo diff có nguồn; chưa ghi dữ liệu |
| `apply_input_patch` | Áp dụng theo quyền, expected ID/revision/hash và compare+commit nguyên tử |
| `start_solve`, `cancel_run`, `get_run_status` | Chạy/hủy trong budget đã cho phép |
| `get_plan`, `get_replay_manifest`, `export_plan` | Đọc/xuất đúng snapshot và giữ trạng thái kiểm tra |

Chỉ triển khai transport khi có client thực cần dùng: in-process trước; CLI hoặc loopback API sau; MCP chỉ khi có nhu cầu cụ thể. GUI và adapter không được có đường ghi dữ liệu hay nhận phương án bỏ qua kiểm tra độc lập.

Nếu bổ sung advisor, đầu ra là đề xuất có giới hạn: sửa tham số trong phạm vi được phép, chọn run budget/strategy, so sánh kết quả hoặc yêu cầu chạy lại. Placements do agent tạo vẫn là dữ liệu chưa tin cậy và phải qua cùng validator, bao gồm `GOAL01`. Không dùng lời giải thích của model làm bằng chứng hình học hay bằng chứng tối ưu.

Khi có kết nối model/cloud, phải nêu rõ dữ liệu nào được gửi và quyền đang áp dụng, giữ giới hạn thời gian/chi phí và cho hủy. Không có model, lỗi mạng, output sai schema hay hết budget không làm mất luồng solver offline. Nội dung ô CSV, tên cargo, ghi chú và output agent là dữ liệu; không thực thi như lệnh, đường dẫn tùy ý hoặc quyền thay đổi quy trình.

Nếu mở loopback API, chỉ bind local và bảo vệ write endpoints theo transport đã chọn; không tự mở unauthenticated service ra mạng. Các chi tiết này áp dụng khi có adapter, không kéo theo việc bắt buộc xây một hệ quản trị AI cho MVP.

## 4. Một run, một snapshot; so sánh được nhiều snapshot khác nhau

Mỗi run giữ Job snapshot, placements, kết quả kiểm tra, goal và provenance bất biến. Viewer, replay và export của run đó cùng tham chiếu snapshot; không tính lại layout trong renderer.

Evidence kinds theo file 01 §11 phải được đọc theo đúng lớp dữ liệu:

| Lớp | Nhãn và ý nghĩa | Không suy ra từ nhãn |
|---|---|---|
| RunRecord | `RUNTIME_EXECUTION`: record do ứng dụng tạo trong luồng chạy thực; trạng thái/log cho biết đã đến bước nào | DRAFT/RUNNING/ERROR không tự chứng minh đã nhận output; COMPLETED không chứng minh goal đạt |
| Plan | `SOLVER_OUTPUT`: placements thực sự từ solver rồi được adapter chuẩn hóa | Plan vẫn có thể FAIL/INCOMPLETE; không tự xác nhận dữ liệu đầu vào là hàng thật |
| ReplayManifest | `DERIVED_FROM_SOLVER_PLAN`: manifest do ứng dụng dựng từ Plan solver đó | Chưa chứng minh UI đã phát đúng, đường đi đã kiểm hay bốc xếp được ngoài thực tế |
| Fixture viết tay | `SYNTHETIC_HAND_AUTHORED`; Run `DRAFT`, `solver=null` | Không được gọi là “solver đã tìm thấy” dù các phép kiểm của fixture PASS |
| Nguồn đầu vào | Nguồn container và từng lô/profile: `SYNTHETIC`, `MEASURED`, `DECLARED`, `DOCUMENTED` | Nguồn của một phần không nâng cả Job thành dữ liệu đã đo/xác minh; đo kích thước không chứng nhận an toàn vận tải |

UI nêu nguồn kết quả và nguồn đầu vào riêng. Solver chạy thật trên Job synthetic có thể tạo Plan `SOLVER_OUTPUT`, nhưng phải hiện “Phương án từ solver trên dữ liệu thử”. Với fixture viết tay, dùng “Ví dụ viết tay — kiểm tra theo mô hình đã khai báo”. Với Job có nhiều nguồn, hiện “Dữ liệu đầu vào có nhiều nguồn” và mở được nguồn từng container/lô. Motion, route và field evidence phải được ghi riêng; không dùng một badge “đã kiểm chứng” để thay tất cả các lớp này.

- Snapshot đang hiện hành phải khớp **`job_id` + `job_revision` + `job_hash`** với Job active. Chỉ khớp hash nhưng khác revision vẫn là archived/stale đối với Job active; không tự tái sử dụng kết quả.
- Sửa dữ liệu giữa playback phải dừng/đánh dấu stale. Chọn archived run thì phát lại đúng snapshot cũ, có nhãn nguồn/revision; không ghép với cargo hiện tại.
- Hai run đem so sánh **được phép khác `job_hash`**. UI hiển thị diff đầu vào, mode/profile/policy và cảnh báo phạm vi so sánh. Trong mỗi run vẫn phải nhất quán viewer/export/replay.
- Camera, highlight và tốc độ playback không đổi Job/Plan hash. Manual placement edit, nếu sau này được triển khai, cần plan mới và kiểm tra lại.

Hash và canonicalization theo file 01, `hash_contract_version='v42-canonical-json-1'`. Replay không nằm trong vòng tự tham chiếu của `plan_hash`.

`run_state`, `plan_validation` và `goal_result` luôn riêng biệt. Một candidate đúng hình học nhưng thiếu hàng required có thể được xem như **kết quả chẩn đoán chưa đạt mục tiêu**; chuyển động đẹp không làm candidate đó thành phương án thành công. Badge thành công phải qua currentness, required checks và `GOAL01`. Phương án có lỗi hình học hoặc thiếu kiểm tra bắt buộc không được trình bày thành successful loading animation.

**Hết thời gian không tự loại phương án đã tìm được.** Nếu Run `TIMEOUT` đã lưu an toàn một incumbent của **chính run đó**, incumbent có đúng source/hash, đủ inventory/goal và required checks đạt theo file 01, UI được trình bày phương án đó: “Có phương án đạt các kiểm tra đã khai báo; lần tìm kiếm dừng vì hết thời gian; chưa chứng minh tối ưu”. Check đạt là `PASS` hoặc `NOT_APPLICABLE` thật có căn cứ theo policy đã kiểm; không dùng tải phía trên bằng 0 để tự miễn `S02` khi giới hạn sức chịu tải chưa biết. Không bắt đổi Run thành `COMPLETED` để dùng phương án. `ERROR` có candidate lưu an toàn cũng giữ đúng trạng thái lỗi và giới hạn theo file 01; không biến lỗi thành chạy hoàn tất.

Nếu timeout chỉ có candidate thiếu required hoặc thiếu check, hiển thị chẩn đoán tương ứng; nếu không có candidate của run đó, không dựng Plan PASS. Phương án từ run trước vẫn mang run ID cũ và nhãn kết quả trước, kể cả cùng Job hash. Ngược lại, Run `COMPLETED` với Plan FAIL, INCOMPLETE hoặc goal chưa đạt không là thành công nghiệp vụ. Schema PASS chỉ xác nhận cấu trúc; không thay các điều kiện này.

### 4.1 Kết quả ngắn gọn, mở được bằng chứng

Sau một run, đầu màn hình trả lời bốn câu: **đã đạt mục tiêu chưa; xếp được bao nhiêu kiện/bắt buộc; còn việc gì cần xử lý; kết quả dùng dữ liệu nào**. Ngay dưới là 3D và bảng kiện. Nhóm cảnh báo theo vấn đề/UID/lô; không lặp một thông báo cho từng kiện giống nhau. Khi bấm, mở check, giá trị, phạm vi và nguồn gốc dẫn tới kết luận. Mã hash, solver option và ID kỹ thuật nằm trong phần nguồn chi tiết, không thành ô bắt người dùng nhập.

Lý do phải được suy từ evidence: lỗi dữ liệu, precheck của Job, lỗi của một candidate, hết budget, capability chưa hỗ trợ hoặc chưa xác định. Ví dụ G03 fail chứng minh **candidate hiện tại overlap**; timeout nói lần tìm kiếm dừng vì hết thời gian, còn việc đạt goal hay chưa xét riêng. Cả hai không tự chứng minh Job vô nghiệm hay giải thích riêng vì sao một UID chưa được xếp. Không có evidence nguyên nhân thì ghi “Chưa xác định nguyên nhân riêng của kiện này”, không đoán “thiếu chỗ/kiện quá lớn/quá tải”. Contract và ví dụ ở [07](07_RESULT_PRESENTATION_AND_MARGIN.md).

Khoảng dư của một hàng có nghĩa là phần còn lại **sau** body, reserves, gap tối thiểu và wall clearance đã khai báo. Nếu là phép tính hàng giả định thì phải mang nhãn đó; chưa nhận diện được hàng từ Plan thì phần khoảng dư Plan là N/A. Không coi tổng khe trống vật lý là toàn bộ khoảng còn có thể dùng, không trừ allowance lần thứ hai. Không bắt buộc chạy cả ba mode, dựng dashboard so sánh hay sensitivity sweep để hiển thị đúng kết quả của mode đang chọn.

## 5. Hợp đồng replay và tọa độ hiển thị

### 5.1 Dữ liệu nguồn

ReplayManifest tối thiểu có `schema_version`, `source`, `sequence_id`, `sequence_kind`, `sequence_policy_version`, `scene_transform_id`, path evidence và danh sách steps. `source` chứa `job_id`, `job_revision`, `job_hash`, `run_id`, `plan_hash`; các giá trị phải khớp Plan và frozen Job. Plan dùng `source` cho Job/run refs và placements dạng `uid`, `body_origin_mm`, `body_size_mm`, `orientation`; schema/examples là cùng một hợp đồng.

Mỗi step chứa UID duy nhất, `from_mm`, `to_mm`, orientation, motion kind, đoạn chuyển động có duration và trạng thái đường. Kích thước, khối lượng và final pose phải resolve từ frozen Job/Plan; bản sao trong manifest, nếu dùng để render nhanh, phải được kiểm bằng nguồn đó. Không tạo thêm carton cho đẹp, bỏ qua UID hay nhân bản UID giữa các bước.

`from_mm`/`to_mm` là **góc nhỏ nhất của BODY AABB trong hệ canonical**, không phải tâm mesh và không phải góc envelope. `to_mm` phải bằng body origin của Placement. X âm chỉ được dùng cho staging, không phải vị trí xếp cuối trong container. Mỗi step kết thúc đúng orientation và kích thước thân kiện của plan. Các đoạn trung gian không được thay kích thước cargo để chui qua cửa.

### 5.2 BODY và envelope

BODY là hình hộp ngoài theo mode đã chọn, tuân theo file 01: NOMINAL, MEASURED hoặc CONSERVATIVE. Physical bulge đã góp vào BODY; virtual uncertainty reserve là không gian dự phòng, không phải vật liệu chịu tải.

Renderer vẽ BODY chính và có thể bật shell reserve riêng. Không dùng shell để làm carton trông lớn hơn thực tế mà không giải thích. Không giả định nominal carton nằm chính giữa measured body khi không có dữ liệu offset. Kiểm support/weight ở vị trí cuối dùng BODY theo file 01; kể cả contact do envelope X/Y tạo ra cũng không trở thành contact chịu tải. `E01` của solver là evidence upstream riêng, không thay kiểm độc lập.

### 5.3 Đổi hệ canonical sang scene

Hệ canonical: gốc door-left-floor; +X vào trong container, +Y sang phải khi nhìn từ cửa, +Z lên trên; đơn vị integer mm. Orientation và phép đổi các mặt tuân theo bảng signed-axis ở file 01.

Scene chuẩn cho viewer Y-up dùng `scene_transform_id='door_front_y_up_v1'`:

```text
T_scene(x, y, z) = (y / 1000, z / 1000, -x / 1000)
center_canonical = body_origin_mm + oriented_body_size_mm / 2
center_scene = T_scene(center_canonical)
box_extents_scene = (dy / 1000, dz / 1000, dx / 1000)
```

Camera từ phía cửa ở scene Z dương nhìn theo chiều Z âm; scene X sang phải, scene Y lên. Kích thước scene luôn dương. Với body origin `[1000, 200, 0]` mm và oriented size `[600, 400, 300]` mm, tâm canonical là `[1300, 400, 150]`, tâm scene là `[0.4, 0.15, -1.3]` m và extents scene là `[0.4, 0.3, 0.6]` m. Đây chỉ là ví dụ đổi tọa độ, không phải kết quả solver.

Phép đổi hệ trên có đảo handedness; không coi nó là Euler rotation/quaternion thông thường. Với box procedural không texture, tạo extents dương và đặt tâm như trên là đủ. Nếu render face labels/normals, chuyển corners và labels nhất quán; không áp reflection vào mesh rồi bỏ qua winding/normal. Nếu dùng ma trận orientation `R`, phép biểu diễn scene cần theo cùng basis (`A R A^-1` khi local mesh dùng basis tương ứng), không đổi trực tiếp `A R` thành quaternion.

## 6. Mô hình chuyển động giới hạn và cửa container

### 6.1 Chuyển động bắt buộc

MVP hỗ trợ một kiện chuyển động tại một thời điểm, orientation cố định trong suốt step, theo một hoặc vài đoạn dịch chuyển song song trục canonical. Giữa hai đầu đoạn chỉ một tọa độ thay đổi. Các kiện đã hoàn thành step ở đúng pose cuối; kiện chưa đến lượt ở staging hoặc ẩn theo quy tắc hiển thị đã khai báo.

Thứ tự mặc định là **`PRESENTATION_ORDER`**, có policy/version và tie-break xác định. Không suy ra thứ tự bốc xếp khả thi chỉ từ thứ tự solver hoặc sort tọa độ. Không cần quay carton giữa cửa, mô hình tay người, robot hay forklift để làm playback MVP.

### 6.2 Geometry route check tùy chọn

Nếu triển khai route checker, giới hạn capability đầu tiên là **fixed-orientation, axis-aligned translations qua một mặt phẳng cửa**. Cần dữ liệu aperture rõ tại `x=0`: `y_min_mm`, `y_max_mm`, `z_min_mm`, `z_max_mm`, nguồn/revision, cùng interior geometry. Chỉ có width/height chưa xác định vị trí cửa thì chưa đủ cho claim này. Mô hình mặt phẳng không tự chứng minh độ dày khung cửa, thiết bị nâng hay khoảng trống ngoài staging.

Với mỗi đoạn dịch chuyển theo một trục, swept AABB chính xác là hộp bao union của AABB ở hai đầu đoạn. Checker kiểm swept volume với các kiện đã đặt, forbidden zones có trong scope, biên phía trong và mặt phẳng cửa. Khi moving AABB cắt qua `x=0`, toàn bộ tiết diện Y/Z tại phần cắt phải nằm trong aperture. Không chỉ kiểm vị trí đầu và cuối. Phải nêu rõ geometry kiểm là BODY hay envelope có reserve/clearance; không âm thầm đổi model giữa các bước.

Tiếp xúc biên có thể được cho phép nếu đúng quy tắc interval/clearance ở file 01. Các yêu cầu vật lý không nằm trong model — support khi đang nâng, tiếp cận của người, reach, tốc độ, lực, door-frame depth — phải giữ là giới hạn. Route PASS chỉ nói về model đã kiểm, không thay final static checks hoặc xác nhận đóng hàng thực tế.

Nếu chỉ lấy mẫu frame, ghi `SAMPLED_ONLY`, bước lấy mẫu và giới hạn. Không gọi đó là bằng chứng không va chạm trên toàn đường liên tục. Không kiểm được zone/geometry bắt buộc thì không phát hành claim `GEOMETRY_PATH_CHECKED` cho yêu cầu đó.

## 7. Trạng thái đường và fallback phải trung thực

| Trạng thái | Ý nghĩa và hành vi |
|---|---|
| `NOT_CHECKED` | Chưa chạy phép kiểm đường phù hợp. Hiện `PRESENTATION_ORDER` + `UNVERIFIED_LOADING_PATH`; không hứa phát hiện mọi va chạm |
| `PASS` | Đã kiểm đúng sequence, model, geometry và segments được ghi. Chỉ gắn `GEOMETRY_PATH_CHECKED` trong phạm vi đó |
| `FAILED` | Đã biết có segment không đạt. Giữ failure/segment/reason; dừng hoặc đánh dấu đường lỗi, không phát như đường thành công |
| `ERROR` | Checker không hoàn thành hoặc dữ liệu kiểm hỏng. Giữ lỗi, không chuyển thành PASS |

Một path đã `FAILED` không được hạ thành `NOT_CHECKED` để mất dấu vấn đề. Chỉnh đường tạo version mới; bằng chứng fail cũ vẫn thuộc replay cũ. Tổng hợp route: có một step FAILED thì toàn bộ sequence không PASS; nếu không fail nhưng có ERROR thì báo lỗi kiểm tra; còn step chưa kiểm thì sequence chưa được kiểm đầy đủ.

Nếu checker chưa được xây, playback minh họa vẫn có thể chạy với nhãn rõ. **Không có checker thì không được cam kết tự phát hiện carton xuyên nhau.** Nếu ứng dụng đã biết đường cụ thể bị lỗi từ phép kiểm/evidence, phải thể hiện lỗi đó; không phát như một thao tác hợp lệ rồi chỉ đặt cảnh báo chung.

Fallback reveal chỉ áp dụng **từng UID có vấn đề**, với nhãn “Hiện vị trí cuối — đường chuyển động chưa đạt/chưa được kiểm”, giữ nguyên trạng thái thực. Có thể dùng ghost/translucent box để phân biệt đây là hiện vị trí cuối, không phải đã đóng thành công; ghost không được che/xóa failure. Reveal không được thay toàn bộ chức năng cargo motion bắt buộc. Fixture nghiệm thu chuyển động phải thể hiện carton thực sự di chuyển theo dữ liệu; fade-in hàng loạt, camera orbit hoặc video mẫu không đạt.

Các dòng chữ về giới hạn phải gắn với trường hợp cụ thể; không để một nhãn cảnh báo chung che khuất kiện nào thiếu, check nào fail hay step nào có vấn đề.

## 8. Playback xác định theo manifest

- Renderer lấy thời gian/step làm đầu vào và suy ra pose; không cộng dồn sai số từ frame trước. Quay lại step k phải cho cùng pose và visible UID set với lần trước.
- `Play` chạy từ thời điểm hiện tại; `Pause` giữ nguyên pose. Gọi `b0=0, b1, …, bn` là các mốc hoàn thành step: `Next` đến mốc nhỏ nhất lớn hơn thời điểm hiện tại (hoặc giữ ở `bn`); `Previous` đến mốc lớn nhất nhỏ hơn thời điểm hiện tại (hoặc giữ ở `b0`); `Reset` về `b0`. Như vậy khi đang giữa step, Next hoàn thành step đó và Previous trở về trạng thái trước step đó; tại mốc chính xác thì chuyển thêm một step.
- Speed chỉ thay đổi tốc độ thời gian playback; không đổi đường, pose cuối hay evidence. Selection/highlight không đổi bố trí. Khi đổi step, chọn UID của step đó theo một quy tắc cố định; chọn thủ công không sửa plan.
- Dừng tại frame cuối phải khớp toàn bộ placements được xếp và export theo từng UID, không chỉ khớp số lượng/CBM tổng.
- Không gọi solver lại ở mỗi frame. Cache frozen plan/replay; điều khiển camera độc lập với solve.

Tính xác định ở đây là **cùng manifest và thời điểm cho cùng cảnh**, không hứa solver luôn trả cùng phương án ở mọi CPU/thread/seed.

## 9. Nghiệm thu có điều kiện đúng phạm vi

Các mã test chi tiết theo file 02. Nguyên tắc áp dụng:

| Nhóm | Yêu cầu |
|---|---|
| `AI-01` | Bắt buộc: không key/Internet vẫn nhập, sửa, solve, replay và export được trong môi trường đã cài dependencies offline |
| Revision/conflict tại InputService | Bắt buộc kiểm ở đường ghi service/import: expected ID/revision/hash, hai lời gọi cạnh tranh, import trùng/xung đột và giữ Job khi lỗi; xem A21. Không cần agent adapter mới test được |
| `AI-02`–`AI-08` | Chỉ áp dụng khi có adapter tương ứng. Chưa triển khai adapter: `NOT_APPLICABLE`, không PASS giả và không buộc build AI để đủ test |
| Motion/data parity | Bắt buộc: UID/count/body size/orientation/final pose đúng; dữ liệu đổi làm snapshot/replay stale; điều khiển xác định; export cùng nguồn |
| Summary/diagnostics/margin | Dùng đúng snapshot, goal và phạm vi evidence; lý do unknown không bị đoán; khoảng dư đã trừ allowances một lần; row chưa xác định thì N/A. Vectors/QA ở [07](07_RESULT_PRESENTATION_AND_MARGIN.md) |
| Nguồn kết quả/trạng thái run | Phân biệt viết tay với solver, synthetic input với runtime thật; TIMEOUT giữ được incumbent hợp lệ cùng run; COMPLETED/Schema PASS không tự thành business success |
| Route checker | Nếu chưa triển khai: `NOT_APPLICABLE` cho năng lực checker, nhưng UI/evidence vẫn phải không tuyên bố PATH_VERIFIED và không xóa failure đã biết |
| Route khi đã bật | Kiểm case qua cửa, đường va chạm giữa hai đầu đoạn, failure persistence và per-UID fallback; chạy đúng model đã công bố |

Một fixture nhỏ **được viết tay theo dữ liệu synthetic** là hợp lệ để thử transform, controls, binding và export parity. Phải ghi `SYNTHETIC_HAND_AUTHORED`; không gán solver version/run provenance giả, không dùng fixture đó làm bằng chứng solver tìm được layout hay có thể đóng hàng thật.

Phải có kiểm thử chuyển động bắt buộc tách khỏi kiểm thử route: **route chưa hỗ trợ không làm test motion tự PASS hoặc tự N/A**. Ngược lại, motion chạy đúng không chứng minh route PASS. Khi có vertical slice với solver thật, lưu riêng kết quả solver, command/log, validator và replay phát sinh từ run đó.

## 10. Cách triển khai gọn cho local

1. Dùng chung InputService và immutable run snapshot; chốt schema với file 01/examples trước khi GUI tự tạo field khác.
2. Dựng scene nhỏ từ fixture synthetic, BODY + optional reserve shell, transform chuẩn và controls; xác minh final pose/export.
3. Nối một candidate đã qua validator từ solver thật; giữ riêng trạng thái goal và hình học.
4. Chỉ thêm bounded route checker nếu probe có lợi và phù hợp dữ liệu cửa; nếu chưa làm, giữ playback minh họa đúng nhãn.
5. Hoãn adapter AI/router/MCP tới khi có nhu cầu sử dụng và quyền phù hợp. Khi thêm, tái dùng dịch vụ sẵn có.

Các bước này thực hiện trong phạm vi thẩm quyền local hiện có; chỉ xin bổ sung phạm vi khi quy tắc CVF thực tế yêu cầu. Không tạo thêm tầng governance, physics hay mesh pipeline để hoàn thành MVP.

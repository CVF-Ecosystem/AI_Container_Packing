# 02 — Kiểm chứng kỹ thuật, nghiệm thu MVP và pilot thực tế

**Phiên bản:** v4.3.1 — 19-11-2026. **Trạng thái:** kế hoạch kiểm chứng; các runtime/Windows/pilot được yêu cầu dưới đây chưa được xác nhận chỉ bằng việc cập nhật gói.

Đọc cùng [baseline MVP](00_CURRENT_MVP_BASELINE.md), [hợp đồng kỹ thuật](01_TECHNICAL_CONTRACT.md), [AI và 3D](04_AI_AND_3D_CONTRACT.md), [hướng dẫn local](03_LOCAL_AGENT_HANDOFF.md), [đo lô và review hiện trường](06_MEASUREMENT_AND_FIELD_REVIEW.md), [trình bày kết quả/khoảng dư](07_RESULT_PRESENTATION_AND_MARGIN.md) và [an toàn nhập/xuất/cập nhật](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md). Các tiêu chí dưới đây kiểm chứng một công cụ hỗ trợ lập kế hoạch trong phạm vi đã khai báo; không chứng nhận thao tác bốc xếp, sức bền bao bì hay chằng buộc vận tải.

## 1. Ba mức công việc, ba loại kết luận

| Mức | Mục đích | Có thể dùng dữ liệu giả lập? | Kết luận được phép |
|---|---|---|---|
| A. Thử nghiệm kỹ thuật giới hạn | Xác nhận solver, phép đổi dữ liệu và 3D có thể ghép thành một lát cắt chạy được | Có; phải ghi rõ `SYNTHETIC` | Tiếp tục thiết kế/triển khai phạm vi cụ thể, sửa adapter hoặc đổi ứng viên |
| B. Nghiệm thu MVP đã xây | Kiểm tra đúng dữ liệu, mục tiêu, kết quả, replay, export và vận hành offline | Có cho hồi quy; thêm bộ hàng đại diện khi có | MVP đạt các kiểm tra được liệt kê trên môi trường đã thử |
| C. Pilot nghiệp vụ/thực tế | So với cách làm hiện tại và đối chiếu dự báo với hàng/container thực | Dữ liệu giả lập không thay thế bằng chứng thực tế | Có/không có tín hiệu hữu ích trong những ca đã quan sát; chưa suy rộng thống kê |

**Không yêu cầu chạy toàn bộ F/U/R/SIM/AI của v4.1 trước khi khóa SPEC.** Trước hết chạy tập nhỏ ở mục 2; các kiểm tra sản phẩm thuộc mức B thực hiện khi phần chức năng tương ứng tồn tại. Tập ca mức C có thể chuẩn bị song song. Thiếu dữ liệu hiện trường không chặn thử nghiệm giả lập, nhưng chặn tuyên bố đã chứng minh hiệu quả đóng hàng thực tế.

Local sử dụng quyền hiện có trong phiên làm việc và quy định CVF thực sự áp dụng. Không suy diễn tài liệu này thành quyền BUILD mới, cũng không yêu cầu xin lại quyền đã có. Nếu cần một work order riêng cho spike, xác định một phạm vi giới hạn cho cả thử nghiệm; không thêm gate xin phép từng lệnh.

### Cách ghi kết quả

- `PASS`: có bằng chứng quan sát đáp ứng kỳ vọng.
- `FAIL`: đã chạy và không đáp ứng; lưu input, phiên bản, log/kết quả.
- `NOT_RUN`: chưa chạy hoặc môi trường/dữ liệu chưa có; không tính là đạt.
- `N/A`: ngoài phạm vi thực sự; ghi lý do. Không dùng N/A để bỏ kiểm tra bắt buộc.

Đây là trạng thái **ca kiểm thử**, khác `constraint.status`, `run_state`, `plan_validation` và `goal_result` của sản phẩm. Các trạng thái sản phẩm phải theo hợp đồng kỹ thuật. Ví dụ: một test cố ý đưa plan sai có thể `PASS` khi sản phẩm trả `FAILED` đúng như mong đợi.

## 2. Tập thử nghiệm nhỏ trước khi chốt lựa chọn kỹ thuật

Sáu nhóm dưới đây đủ làm vòng đầu. Dùng fixture nhỏ, một solver ứng viên và script/viewer thử nghiệm cô lập. Không xây nhiều adapter, UI hoàn chỉnh hay bộ cài hoàn chỉnh chỉ để trả lời các câu hỏi này.

| Probe | Thực hiện tối thiểu | Điều cần kết luận | Liên hệ nghiệm thu |
|---|---|---|---|
| P01 — Artifact/API | Pin package/commit; import; tạo bin và vài kiện; ghi API thực có cho khối lượng, `copies_min`, rotations, stability; thử trên Windows mục tiêu nếu sẵn | Artifact/API dùng được ở môi trường nào; việc nào mới thấy trong source; Windows chưa thử ghi NOT_RUN | A06, A09, A15 |
| P02 — Khối lượng và mục tiêu | Một ca tải trọng với kg khai báo rõ; một kiện bắt buộc nhỏ cạnh kiện tùy chọn lớn; thử all-fit và partial | Không dùng volume thay kg; required không bị bỏ để lấy fill; chưa tìm thấy không bị gọi là vô nghiệm | A07, A09 |
| P03 — Kích thước và mặt đỡ | Ca Measured không cộng phồng lần hai; tách body/reserve; ca âm mặt đỡ; chạy solver thật trên positive stacked reference bên dưới | Không chỉ reject được plan sai: phải thử tìm candidate thỏa body support, strength và goal sau repair | A03–A05, A08–A09 |
| P04 — Lot và rotation | Cùng SKU khác lot/kích thước; một phép xoay có đảo dấu mặt; round-trip adapter | Không nhập nhầm hai loại hàng; orientation và offsets giữ đúng | A06 |
| P05 — Mất kiện sau xử lý | Candidate có đủ accounting nhưng required nằm ở unplaced; thử output sau repair nếu API có | GOAL01 tự phát hiện thất bại, kể cả geometry/UID accounting đều đạt; không tin cờ success của solver | A07, A08 |
| P06 — Lát cắt 3D | Có thể bắt đầu từ plan giả lập; trước kết luận M1, nối ít nhất một output thật đã kiểm của solver vào chuyển động/controls/export/mở lại | UID/kích thước/pose đúng; replay cũ stale; metadata phân biệt fixture với run thật | A10–A14 |

Nếu probe cần code thử, giữ script nhỏ và dữ liệu giả lập cùng log; không gọi chúng là sản phẩm hoàn chỉnh. Với P05, nếu chưa quan sát được repair thật thì **chèn một output giả lập bị mất required** để kiểm tra hàng rào của ứng dụng, đồng thời ghi phần native repair là `NOT_RUN`; không báo rằng đã tái hiện hành vi runtime của upstream.

### Positive stacked reference — phép thử bắt buộc trong M1

Dùng [job_stacked_positive.json](examples/job_stacked_positive.json) với [plan_stacked_positive.json](examples/plan_stacked_positive.json) là **layout viết tay đã biết thỏa mô hình khai báo**, không phải output solver. Ca này có required cargo, body phồng ước lượng, reserve/gap ngang và hai lô cùng SKU; đủ hàng không thể chỉ nằm trên sàn. Phải gọi solver thật trên Job và kiểm **output cuối sau mọi repair/postprocess**. Không yêu cầu solver tìm đúng các tọa độ của plan mẫu; bất kỳ layout nào đạt cùng Job/policy đều được chấp nhận.

Ghi artifact/options, budget, thời gian quan sát, run/plan ref, GOAL01, S01, S02 và nguyên nhân candidate bị loại. Nếu API/log **thực sự cung cấp**, ghi thêm số candidate phát sinh/được chấp nhận/bị loại và biến động trước–sau repair; nếu không expose, ghi “không quan sát được qua API”, không suy tổng số candidate từ một output cuối. Số lần ứng dụng chủ động gọi/retry có thể ghi riêng, không gán thành số candidate nội bộ.

Đây là **một thí nghiệm của M1**, không phải điều kiện phải hoàn thành trước khi được bắt đầu M1. Nếu native chưa tạo candidate đạt, giữ kết quả NOT_RUN/FAIL đúng thực tế và thu hẹp profile/sửa adapter hoặc cân nhắc một fallback theo evidence. Các phần thử được phép khác vẫn tiếp tục; không đánh dấu solver hỗ trợ xếp chồng chỉ vì validator biết từ chối. M1 giữ xuất **JSON + CSV hoặc XLSX**; đủ JSON/CSV/XLSX ở nghiệm thu MVP.

**Đầu ra vòng thử:** bảng PASS/FAIL/NOT_RUN, bản pin môi trường, một quyết định tiếp tục/sửa/đổi ứng viên cho các điểm đang vướng. Nếu không tìm được candidate thỏa policy trong số lần thử giới hạn, trả “chưa có phương án được chấp nhận”; không retry vô hạn, không gọi là chứng minh vô nghiệm.

## 3. Tập nghiệm thu hiện hành cho MVP

**Bắt buộc ở mức B:** A01–A04, A06–A12, A14–A16; A05 và A13 có nhánh áp dụng nêu rõ dưới đây. Các nhánh cốt lõi về trạng thái/khai báo giới hạn của A05/A13 vẫn phải kiểm tra dù capability nâng cao chưa triển khai. AI-01 được bao gồm trong A15; AI-02…AI-08 chỉ áp dụng khi thực sự bật tích hợp AI/agent.

Mỗi nhóm có thể dùng chung fixture và bằng chứng; không cần nhân đôi thành nhiều suite chỉ vì cùng lỗi có nhiều mã lịch sử.

**Phần v4.3 bổ sung:** A17 kiểm quy tắc chọn profile, A18 kiểm phương pháp pilot, A19 kiểm sheet review hiện trường. Có thể thử kỹ thuật bằng dữ liệu synthetic có nhãn; các nhánh quan sát thực chỉ áp dụng khi chuyển sang pilot thực. Chúng không phải ba gate mới trước P01–P06. Schema tham chiếu giữ core version `0.2.0`; mẫu đo/review ở `templates/` là hồ sơ hỗ trợ, không phải một loại Job mới.

**Patch v4.3.1:** A20 kiểm đường nhập/xuất dữ liệu khi chúng được xây; A21 kiểm cập nhật/import nguyên tử dùng chung, không phụ thuộc có AI. Các nhánh này bắt buộc trước khi chấp nhận đường nhập/xuất/cập nhật tương ứng của MVP; không cần dựng mọi adapter hoặc toàn bộ app trước thử nghiệm M1. A10, A16 và positive stacked reference được làm rõ bằng evidence cụ thể.

### A01 — Input, đơn vị và số học khối lượng

- Nhập số lượng âm, kích thước bằng 0, đơn vị thiếu/nhầm, dữ liệu không hữu hạn hoặc UID không tồn tại: từ chối với dòng/trường rõ ràng.
- Kích thước chuẩn là integer mm. Việc làm tròn dữ liệu import phải được định nghĩa và hiển thị; không ngầm cắt phần thập phân làm kiện nhỏ lại.
- `gross_mass_kg` dùng decimal chuẩn theo hợp đồng: `0.100 + 0.200 = 0.300` chính xác. Thiếu khối lượng không được thay bằng 0 hoặc volume của solver.
- CSV/XLSX/manual cho cùng dữ liệu chuẩn hóa phải có cùng ý nghĩa; không yêu cầu byte input giống nhau.
- Dùng [schema tham chiếu](schemas/README.md) kiểm cấu trúc Job/Run/Plan/Replay: version không hỗ trợ, tên constraint gõ sai, MEASURED thiếu dữ liệu và kg vượt độ chính xác phải bị từ chối. Schema PASS không thay kiểm geometry, goal hoặc tính trung thực của nguồn đo.

### A02 — Hình học và bounds

- Bin 1000³ mm, tám kiện 500³ mm: validator chấp nhận một layout đúng; chín kiện cùng cỡ không thể được chấp nhận đồng thời trong bin đó.
- Cố ý overlap, tọa độ âm, kích thước sai hoặc vượt tường: validator từ chối. Đặt đúng sát biên vẫn hợp lệ theo half-open AABB nếu clearance bằng 0.
- Kiểm tra body và collision envelope theo đúng vai trò; không chỉ kiểm tra hình đang vẽ.
- Vùng cấm không thuộc Dry pilot mặc định. Nếu input yêu cầu vùng cấm mà adapter không hỗ trợ, phải trả unsupported/thiếu coverage; không âm thầm bỏ vùng cấm.

### A03 — Measured, phồng vật lý và reserve không cộng trùng

Fixture gợi ý: nominal `[450,300,250]`; measured outer `[470,310,260]`; bulge vật lý `[10,10,5,5,5,5]` mm theo sáu mặt.

- NOMINAL dùng kích thước nominal; MEASURED dùng measured outer đã chứa phồng; CONSERVATIVE dùng nominal cộng bulge vật lý theo mặt.
- Với fixture này, body ở MEASURED là `[470,310,260]`, **không** thành `[490,320,270]` vì cộng lại bulge.
- Thêm reserve ảo `[2,2,2,2,0,0]`: collision envelope là `[474,314,260]`; body vẫn `[470,310,260]` và kg không đổi.
- Số đo thiếu ở MEASURED phải bị chặn hoặc yêu cầu chọn rõ chế độ khác; không tự chuyển sang “đo thực tế” với số danh nghĩa.
- Tái hiện hàng ngang 5 × 470 mm trong bề rộng 2350 mm: không còn dư. Thêm gap ngang 1 mm giữa 5 kiện thì cần 2354 mm. Kết luận chỉ áp dụng hàng ngang này, không tự chứng minh toàn bài toán vô nghiệm.

### A04 — Mặt đỡ thuộc body, không thuộc khoảng dự phòng

- Policy pilot `BOX_MODEL_FULL_BASE`: body nằm trên sàn hoặc hợp các hình chữ nhật tiếp xúc cùng cao độ phủ 100% đáy. Tính diện tích hợp, không cộng chồng phần giao nhau.
- Hai body tiếp xúc đúng theo Z có thể đạt; hai body cách nhau một khoảng dù shell reserve chạm nhau phải không được coi là có mặt đỡ.
- Nonzero reserve Z/gap Z/floor clearance khi xếp chồng chưa được mô hình hỗ trợ phải trả `UNSUPPORTED_PROFILE`; không âm thầm bỏ clearance hoặc cho kiện “lơ lửng”. Đây không phải cấm chiều cao phồng vật lý đã đưa vào body.
- Có hai mặt đỡ, có vùng giao nhau và có khe hở: validator không được nhầm tổng diện tích đủ thành phủ đủ đáy.
- Kiểm tra adapter tìm được ít nhất một candidate đạt policy trên fixture đơn giản. Chỉ có validator từ chối mọi output không chứng minh ứng dụng đã hỗ trợ tối ưu có xếp chồng.

Kết quả này là kiểm tra mô hình hộp chữ nhật bảo thủ đã chọn; không thay thế dữ liệu sức chịu nén carton.

### A05 — Không xếp chồng và giới hạn tải phía trên

- `stackability=false`: không cho đặt kiện lên body đó.
- Khi khai báo `max_weight_above_kg`, phải thử vượt ngưỡng và chuỗi nhiều tầng. Đếm các UID phía trên duy nhất; không đếm trùng một kiện vì có nhiều đường trong đồ thị đỡ.
- Theo policy bảo thủ hiện hành, tải toàn phần của kiện phía trên được tính cho từng body đỡ liên quan; không tự chia tải theo diện tích khi chưa có mô hình được chấp nhận.
- Nếu không có dữ liệu sức bền, kiểm tra sức chịu nén là `NOT_CHECKED` với giới hạn hiển thị. Không bịa một ngưỡng mặc định.

Giữ policy hiện hành: `max_weight_above_kg=null` là unknown và cho S02 `NOT_CHECKED`, **kể cả candidate floor-only chưa có tải phía trên**. Không tự thêm ngoại lệ zero-load → N/A trong patch này. Giá trị đã biết `"0.000"` là giới hạn bằng không thực sự, khác null. Ca hồi quy phải bao gồm floor-only unknown; S02 required + unknown → Plan `INCOMPLETE` nếu không có required check khác FAIL; nếu có required FAIL thì Plan `FAILED`. Known strength và tải trong giới hạn → PASS; vượt giới hạn → FAIL. S01 không bị thay thế bởi trạng thái S02.

Nhánh tính tải được yêu cầu khi pilot dùng giới hạn tải chồng. Nếu capability chưa có, input yêu cầu kiểm tra đó phải bị chặn; không ghi PASS. Các nhánh no-stack và xử lý unknown/unsupported phải được kiểm tra trước nghiệm thu.

### A06 — Rotation, sáu mặt và phân biệt lot

- Thử các orientation được hỗ trợ theo bảng signed local axes trong hợp đồng kỹ thuật; rotation không được phép phải bị từ chối.
- Ví dụ transform: body `[200,300,400]`, reserve local `[1,2,3,4,0,0]`; `YXZ=[+Y,-X,+Z]` cho body oriented `[300,200,400]`, reserve world `[3,4,2,1,0,0]`. Đây là fixture biến đổi tọa độ; profile dùng xếp chồng còn phải qua A04.
- Kiểm tra vị trí body suy ra từ envelope origin cộng reserve phía âm đã xoay; mesh center từ body origin cộng nửa oriented body size. Final pose/export không lệch do dùng lẫn center/corner.
- Cùng SKU nhưng khác lot/profile/kích thước/mass hoặc đặc tính ảnh hưởng tính khả thi phải có `cargo_type_id` khác. Các UID giữ liên kết đúng sau solver gộp copies và xuất kết quả.
- Mapping rotation của solver phải được xác minh trên artifact đã pin, không giả định token cùng tên có cùng nghĩa.
- Đối chiếu bộ [contract vectors](examples/contract_vectors.json) khi có phần liên quan; vector biến đổi hình học không tự trở thành profile được phép xếp chồng. Round-trip backend là nguồn hash chính, không bắt frontend tự viết lại thuật toán hash.

### A07 — Inventory accounting khác với đạt mục tiêu

- Duplicate UID, UID lạ, thiếu khỏi cả placed/unplaced, hoặc xuất hiện ở cả hai: kiểm tra integrity thất bại.
- Ca âm bắt buộc: mọi UID đã được accounting đầy đủ, geometry hợp lệ, nhưng một required UID nằm trong unplaced. I02 có thể PASS; **GOAL01 phải FAIL** và không có nhãn kết quả thành công.
- `CAN_ALL_FIT`: toàn bộ `target_uids` phải được xếp; target mặc định là tất cả UID và luôn chứa mọi required UID.
- `BEST_FEASIBLE_PARTIAL`: chỉ các optional mới có thể thiếu theo policy. Một required nhỏ không bị hy sinh để xếp optional lớn làm đẹp fill.
- Candidate không đạt goal vẫn có thể hiện để chẩn đoán, với nhãn rõ ràng. Không tự sửa required/target để hợp thức hóa kết quả.

### A08 — Kiểm tra lại sau repair/postprocess

- Lấy output cuối sau mọi bước sửa của solver/adapter; tính lại inventory, geometry, payload và GOAL01 từ snapshot Job.
- Chèn candidate bị loại một required trong repair: không được giữ success của candidate trước repair; kiện mất phải được ghi nhận, không biến mất khỏi accounting.
- Nếu native repair có thể thay output, thử ca thật và lưu trước/sau nếu API cho phép. Nếu không quan sát được, test giả lập chỉ chứng minh hàng rào ứng dụng; native behavior còn `NOT_RUN`.
- Không chấp nhận “solver từng xếp đủ” làm bằng chứng cho output cuối đã mất kiện.

### A09 — Solver đúng capability và kg thực

- Đối chiếu options truyền vào với artifact/API thực tế; ghi rõ mass, payload, allowed rotations, copies và required/objective mapping.
- Ca vượt payload phải bị independent validator từ chối; không để trọng lượng solver mặc định bằng thể tích lọt qua.
- Thử required constraint bị thiếu/không hỗ trợ: không công bố supported mode. Không coi post-validation là khả năng tự tìm/repair nghiệm hợp lệ.
- `copies_min` có trong source/API chưa đủ: cần ca runtime xác nhận selected objective và bước xử lý cuối giữ required.
- Không tuyên bố tối ưu lexicographic hoặc vô nghiệm nếu adapter/solver không cung cấp bằng chứng tương ứng.

### A10 — Timeout, lỗi và coverage không tạo thành công giả

- Ép timeout/cancel/crash: run trả đúng trạng thái; nếu giữ candidate thì phải là output đã kiểm tra của đúng run hoặc archive có nhãn rõ.
- Required check bị bỏ khỏi report, `NOT_CHECKED` hoặc `ERROR`: plan không được thành `VALIDATED_DECLARED_CHECKS`. Required FAIL có ưu tiên FAILED theo hợp đồng.
- Mọi check đạt nhưng GOAL01 không đạt vẫn không có success badge.
- Không lấy kết quả run trước trình bày thành kết quả mới. Candidate chưa tìm thấy trong budget không bị gọi là `PROVEN_INFEASIBLE`.
- Chẩn đoán theo [07](07_RESULT_PRESENTATION_AND_MARGIN.md): phân biệt precheck có bằng chứng trên Job, candidate bị loại, hết budget và capability không hỗ trợ. Chỉ có `unplaced` không đủ để kết luận “thiếu chỗ”, “quá tải” hoặc “do carton phồng”; hiển thị phạm vi bằng chứng và UID liên quan.

Các ca nguồn bằng chứng tối thiểu:

| Ca | Hành vi đúng cần quan sát |
|---|---|
| Plan viết tay, `SYNTHETIC_HAND_AUTHORED`, run DRAFT/solver null, checks đạt | Có thể minh họa kết quả kiểm fixture; không hiển thị “solver đã tìm được” hoặc bằng chứng runtime |
| Solver chạy thật trên Job chứa dữ liệu synthetic | Có thể nói solver đã tìm được candidate đạt các check được liệt kê; vẫn giữ rõ nguồn đầu vào synthetic, chưa có quan sát đóng hàng thực |
| Run TIMEOUT có incumbent của **chính run đó**, đã validate đủ checks và GOAL01 | Giữ candidate có thể dùng trong phạm vi đã kiểm; vẫn báo timeout/đã hết budget, không biến run thành COMPLETED hoặc hứa tối ưu |
| Candidate có geometry đạt nhưng thiếu required | Hiện chẩn đoán/kiện thiếu; không có nhãn hoàn thành mục tiêu dù animation chạy đúng |
| Run mới lỗi/không có candidate, run cũ có plan đạt | Plan cũ chỉ xuất hiện với attribution archived rõ; không nhận run cũ là nghiệm của lần chạy mới |

Có thể dùng trạng thái giả lập để thử UI/adapter khi chưa có native event tương ứng; ghi đó là test mô phỏng. Khả năng runtime giữ incumbent khi TIMEOUT chỉ được xác nhận bằng run/log thực; chưa làm thì NOT_RUN.

### A11 — Snapshot, hash và so sánh hai run

- Đổi measured profile, source revision, required/target, objective hoặc policy làm đổi `job_hash`; plan/replay cũ hiển thị stale so với input đang chỉnh.
- Chỉ đổi budget, seed hoặc camera/speed không làm đổi feasibility `job_hash`; budget/seed thuộc RunRecord. Một run mới vẫn có `run_id` riêng.
- Round-trip chuẩn hóa giữ hash theo `hash_contract_version`. Không dựa vào thứ tự ngẫu nhiên của JSON keys/UID arrays.
- Hai run có input khác **được phép có hash khác**. Nếu triển khai comparator, nó hiển thị khác biệt đầu vào và không ghép geometry của run này với metrics của run kia. Mức tối thiểu là lưu hai immutable snapshots cùng metadata và diff trong bằng chứng để đối chiếu; UI so sánh vẫn có điều kiện như baseline.
- Chọn archive phát lại đúng snapshot gốc; không ghi đè bằng dữ liệu hiện tại. Deterministic hashing/replay không đồng nghĩa solver luôn trả cùng layout.

### A12 — Chuyển động 3D thật và trạng thái điều khiển

- Dùng fixture có ít nhất hai loại kích thước, nhiều UID, một rotation và một profile phồng; mỗi kiện chuyển từ staging đến đúng final body pose theo plan.
- Play/Pause/Next/Previous/Reset/speed/selection hoạt động; quay lại bước k tạo cùng trạng thái từ cùng manifest. Camera chuyển động đơn thuần hoặc fade-in toàn cảnh không đạt yêu cầu này.
- Không sinh thêm/mất/nhân đôi UID. Final frame khớp placement JSON/Excel theo phép mm → scene units đã định nghĩa và tolerance render được ghi rõ.
- Đổi số lượng/kích thước/run thì replay phù hợp dữ liệu mới sau solve/validate; sửa input giữa lúc chạy phải dừng hoặc đánh dấu stale rõ.
- Staging X âm được phép cho minh họa; vị trí đóng hàng cuối vẫn tuân thủ bounds. Phải nhìn được UID, loại hàng và giới hạn đường đi; thông tin kỹ thuật chi tiết có thể mở khi chọn kiện.

### A13 — Trạng thái đường đi và fallback trung thực

**Mọi MVP phải kiểm tra nhánh chưa kiểm tra đường đi:** `PRESENTATION_ORDER` + `UNVERIFIED_LOADING_PATH`; không hứa phát hiện va chạm nếu chưa có bộ kiểm tra. Không hiển thị cảnh như thao tác xe nâng/đóng hàng đã được xác nhận.

**Khi có route-check capability:** dùng movement model orientation cố định, các đoạn tịnh tiến theo trục; kiểm tra swept AABB và cửa theo bounds/offset khai báo. Chạy một đường thông và một đường bị kiện/khung cửa cản.

- Đường có path status `FAILED` phải dừng/highlight tại vấn đề; giữ `FAILED`, không đổi thành `NOT_CHECKED`. Đây là enum route; kết quả constraint/test riêng vẫn dùng `FAIL`.
- Cho phép reveal vị trí cuối của **UID bị chặn** với nhãn rõ; không âm thầm thay toàn bộ tính năng moving cargo bằng reveal.
- Nếu chỉ sampling, test thêm vật cản mỏng giữa hai mẫu; không gắn nhãn bảo đảm liên tục nếu phương pháp không chứng minh được điều đó.
- Path qua mô hình hình học không xác nhận reach, thao tác, ổn định trong quá trình nâng hay securing. Một path đơn giản thất bại không chứng minh mọi đường đưa kiện vào đều bất khả thi.

Nhánh route-check chưa làm ghi `N/A — capability không thuộc bản này`; các nhánh khai báo giới hạn và không đổi path `FAILED` thành unknown vẫn áp dụng với dữ liệu/path evidence mà sản phẩm nhận.

### A14 — Import, export và một nguồn kết quả

- Nạp bảng manual/CSV/XLSX; xuất JSON/CSV/XLSX; so theo UID: cargo type/lot, body dimensions, oriented dimensions, mass, xyz, orientation, placed/unplaced, goal và coverage.
- UI, replay và export dùng cùng snapshot/plan hash. CSV/XLSX chứa đủ metadata hoặc sheet metadata để người nhận không nhầm scenario.
- Kết quả diagnostic/không đạt goal nếu cho export phải có trạng thái đúng; không xuất như kế hoạch đạt yêu cầu.
- Save/open lại cùng job/run: dữ liệu và kết quả đã lưu còn đúng; không cần DB hay tích hợp WMS để đạt test này.
- Sheet xem nhanh/review theo A19 phải cùng Plan/UID, không tự suy lại layout. Khoảng dư chỉ hiển thị theo phạm vi có thể xác định của [07](07_RESULT_PRESENTATION_AND_MARGIN.md), sau toàn bộ reserve/gap/clearance đã khai báo; không trừ lần hai và không lấy khoảng trống vật lý làm dư dự phòng.
- Parity text ở CSV/XLSX đối chiếu giá trị nghiệp vụ theo export encoding đã công bố ở [08](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md), giữ raw Job/JSON. Không đòi một chuỗi CSV có prefix bảo vệ phải giống byte raw input, và không coi prefix là SKU/lô mới. Round-trip CSV chính xác chỉ được tuyên bố cho workflow có mapping nhận biết được đã thử; JSON giữ đường round-trip chuẩn.

### A15 — Windows/offline và AI không bắt buộc

- Ghi Windows version, kiến trúc máy, Python/runtime, solver/version và cách cài thực đã thử. Có wheel công bố trên web không thay thế test máy mục tiêu.
- Sau chuẩn bị đủ artifact/dependency hợp lệ, ngắt Internet; mở ứng dụng và làm hết manual/edit → solve → replay → export; không cần key/model account.
- Đảm bảo frontend/font/script/mesh cần thiết được cung cấp offline, không phụ thuộc CDN ngầm. Kiểm tra đường dẫn có khoảng trắng/ký tự tiếng Việt trên máy mục tiêu nếu là môi trường người dùng.
- Ghi cold start riêng; đóng/mở lại, lỗi solver và hướng dẫn khôi phục không cần thao tác quản trị ngoài phạm vi đã chọn.
- Một script chạy được trên máy dev chưa chứng minh gói phân phối offline chạy được trên máy khác. Cài đặt target chưa thử phải giữ `NOT_RUN`.

Test này bao phủ **AI-01**. Không yêu cầu MCP server, model router hay Electron để vượt nghiệm thu.

### A16 — Người dùng thực hiện tác vụ và hiệu năng đúng quy mô

- Người dùng nhập/import 5 SKU, chọn profile/container, chạy, thấy kiện chưa xếp và giới hạn, xem Play/Step, xuất báo cáo mà không cần terminal.
- Đo import → bản đầu có thể review → export cuối; ghi số lần sửa input, warning khó hiểu và trợ giúp cần thiết.
- Đo solve/render/memory trên quy mô pilot thực tế; thêm 500–1000 kiện chỉ khi đây là quy mô có ý nghĩa hoặc phép thử stress đã chọn.
- Dùng bảng thuật ngữ/nhãn tiếng Việt; người dùng giải thích lại được “đã kiểm tra gì”, “chưa kiểm tra gì”, “không tìm thấy trong budget” và “đủ hàng bắt buộc chưa”.
- Không lấy 90% fill hoặc 2 giây làm ngưỡng mặc định. Ngưỡng thời gian/chất lượng được chốt dựa trên baseline và nhu cầu người dùng; vài lần đo chỉ là số quan sát, không chứng minh SLA p95 ổn định.
- Giữ ba mode Nominal/Measured/Conservative. Người dùng xem đúng mode/profile của run hiện tại và hiểu margin của hàng/corridor nào; không cần chế độ thứ tư, một sweep dung sai bắt buộc hay dashboard so sánh nhiều run mới hoàn thành tác vụ.

Trước nghiệm thu MVP, ghi **một workload đại diện đã chọn** cùng máy mục tiêu: số SKU/lô, tổng kiện, mode/kích thước, orientations, kiểu chồng/reserve/gap, required/optional, budget và nguồn dữ liệu. Input synthetic có thể đại diện về quy mô nếu có lý do, nhưng không thay bằng chứng field pilot. Ghi thời gian đến bản review được, solve/render, phản hồi Play/Step/cancel và memory ở mức công cụ quan sát được. Thêm stress case chỉ khi còn rủi ro cụ thể về quy mô dự kiến; không áp số kiện 500/1000 hay FPS cố định cho mọi người dùng. Máy đích/workload chưa có thì ghi NOT_RUN, không suy từ probe 5–20 kiện.

### A17 — Chọn profile từ số đo gốc có thể tái lập

- Theo [06 §2–4](06_MEASUREMENT_AND_FIELD_REVIEW.md), giữ trạng thái carton khi đo, phương pháp, đơn vị, SKU/lô, thời điểm và từng observation gốc. Không dùng số danh nghĩa/ước đoán như quan sát đã đo.
- Quy tắc pilot `PER_AXIS_OBSERVED_MAX` lấy max từng trục trên **tập observation hợp lệ được chọn**, cùng reference axes/trạng thái đo. Thứ tự dòng không đổi kết quả; `sample_count` là số `sample_id` vật lý khác nhau trong tập chọn. Số lần đo giữ riêng ở `selected_observation_count` trong companion selection, không thêm vào core Job.
- Ca đếm lặp: cùng một carton có ba observation hợp lệ, cùng `sample_id`, đều được chọn thì `sample_count=1`, `selected_observation_count=3`. Giữ cả ba observation trong evidence; có thể lấy max trên cả ba nhưng không báo đã đo ba carton.
- Ca tổng hợp nhân tạo để test phép tính, **không phải kết quả đo thực**: hai bộ `[470,310,260]` và `[472,308,262]` mm cho `[472,310,262]`. Kết quả có thể là hộp tổng hợp không trùng hoàn toàn một kiện trong mẫu; không được gọi là bảo đảm lớn hơn mọi kiện trong lô.
- Dòng thiếu kích thước/nhầm đơn vị/khác lot hoặc trạng thái không tương thích phải được giải quyết rõ trước khi chọn; không lặng lẽ bỏ dòng. Loại observation cần lý do và trace; không loại chỉ vì kết quả xếp không đẹp.
- Lưu selection record bất biến; ánh xạ vào `measured_outer_mm`, `profile_revision` và `measurement_source` hiện có. Đổi nguồn/profile được tham chiếu tạo Job revision; không sửa lại snapshot cũ.
- File template còn trống hoặc field null là chưa có dữ liệu, không biến thành 0, nguồn MEASURED hay sample đã xác minh. Test synthetic chỉ xác nhận phép tổng hợp, không đóng nhánh thực địa.

### A18 — Hiệu chỉnh và ca kiểm chứng giữ riêng

- Trước chạy pilot, xác định ca dùng hiệu chỉnh và ít nhất một ca giữ riêng để kiểm chứng nếu muốn đánh giá profile sau hiệu chỉnh. Không cần dữ liệu này để làm P01–P06.
- Ghi profile/policy revision và tiêu chí thực dụng sau khi biết baseline nhưng trước khi xem kết quả tool trên ca kiểm chứng. Bảng còn trống không được coi là đã chốt target.
- Nếu thay allowance/phương pháp chọn số đo sau khi xem ca kiểm chứng, giữ kết quả cũ, ghi ca đó đã tham gia hiệu chỉnh và chọn ca khác cho lần kiểm chứng tiếp theo khi có. Không gộp lại thành một tỷ lệ chính xác độc lập.
- Giữ core invariants: thiếu required, sai kg, thiếu required check hoặc claim sai không được bù bằng thời gian/fill tốt. Các target về thời gian, công sức sửa, margin và kết quả thực do người dùng/local chọn theo baseline, không áp một con số mẫu mặc định.
- Nếu mới có một ca, ghi rõ chỉ có hiệu chỉnh/quan sát ban đầu; tiếp tục công việc kỹ thuật và giữ phần kiểm chứng thực tế là NOT_RUN, không bịa một ca giữ riêng.

### A19 — Sheet review hiện trường cùng Plan và phản hồi có nguồn

- Ứng dụng tạo sheet XLSX theo [06 §6](06_MEASUREMENT_AND_FIELD_REVIEW.md) cùng lần export hiện có. Không yêu cầu người dùng lập một workbook mới hay nhập hash/UID kỹ thuật bằng tay.
- Metadata, số kiện và các nhóm vị trí/lớp resolve về đúng Plan/UID. Tên nhóm giúp đọc bố trí; không đổi nhãn presentation order thành trình tự đóng hàng đã kiểm chứng.
- Người review chọn một nhóm/kiện trên viewer và tìm đúng dòng trên sheet; nhận xét gắn đúng UID hoặc group có membership xác định và đúng run. Totals không đếm trùng và không giấu unplaced/goal chưa đạt.
- Cột phản hồi để trống đến khi quan sát: vị trí/kiện phải đổi, trở ngại thao tác, sai lệch số đo, nguồn ảnh/ghi chép nếu có. Ghi nhận phản hồi không tự sửa Job, Plan, route status hay dấu kiểm an toàn.
- Khi phản hồi dẫn tới đổi profile/input, áp dụng qua revision mới và kiểm lại; không ghi đè evidence của bản đã review. Margin không xác định được phạm vi phải là N/A có lý do, không lấy một giá trị cho toàn container.

### A20 — Nhập/xuất giữ dữ liệu là dữ liệu

Áp dụng theo [08 — An toàn nhập/xuất/cập nhật](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md), trên các đường CSV/XLSX/JSON đã triển khai. Không tạo hay chạy payload độc hại để chứng minh yêu cầu; dùng chuỗi kiểm thử vô hại và giới hạn nhỏ được cấu hình trong môi trường cô lập.

- **Trường text:** SKU/lô/ghi chú bắt đầu bằng `=`, `+`, `-`, `@` hoặc có whitespace/control prefix cần được xử lý theo policy export đã công bố. XLSX phải ghi **kiểu text rõ ràng**, không tạo formula; mở bằng ứng dụng được hỗ trợ và kiểm nội dung hiển thị. Các trường số được parse theo kiểu riêng, không escape hàng loạt làm sai kg/kích thước.
- **CSV:** bọc dấu nháy CSV chỉ xử lý cú pháp, không tự ngăn spreadsheet thực thi công thức. Phải nêu ứng dụng/phiên bản và cách mở/import CSV được hỗ trợ, cách bảo vệ trường text, giới hạn và quy tắc round-trip của export profile. Không hứa một cách escape an toàn cho mọi spreadsheet.
- **Giữ canonical raw:** giá trị gốc trong Job/JSON vẫn nguyên; biến đổi phòng vệ chỉ ở ranh giới export. Nếu tuyên bố hỗ trợ round-trip CSV được bảo vệ, phải có profile/metadata nhận biết được; không tự bỏ apostrophe/prefix ở mọi file CSV ngoài vì đó có thể là dữ liệu thật. Kiểm chứng giá trị canonical sau round-trip được hỗ trợ, tách khỏi biểu diễn vận chuyển. Nếu CSV chỉ phục vụ xem/trao đổi có giới hạn, ghi rõ giới hạn và dùng JSON cho round-trip chính xác.
- **Import lỗi/quá giới hạn:** đặt và ghi rõ giới hạn bytes, rows, columns, cell/text length và với XLSX các giới hạn giải nén/archive cần thiết. Thử corrupt input và fixture vượt từng giới hạn theo cấu hình nhỏ; dừng có lỗi dễ hiểu, không làm hỏng hoặc sửa một phần Job đang mở. Giới hạn nguồn phải được kiểm trước/trong parsing, không chỉ sau khi đã nạp hết dữ liệu quá lớn vào bộ nhớ.
- **Literal input:** SKU/lô/ghi chú, tên sheet và cell content không được thực thi thành lệnh, đường dẫn xuất hoặc URL tự mở. Destination export do thao tác ứng dụng được phép chọn; không suy đường dẫn từ text cargo. Không chạy macro, external link hoặc công thức spreadsheet khi đọc input.
- **Kiểu file và nội dung nhập:** theo policy MVP ở `08`, ô công thức thật trong vùng XLSX nghiệp vụ bị từ chối có sheet/hàng/cột; không âm thầm lấy cached result. Chuỗi literal `=…` trong ô text vẫn là text. JSON duplicate keys/số không hữu hạn phải bị từ chối; không tự nhận XLSM hoặc định dạng chưa hỗ trợ bằng cách đổi đuôi.

Chỉ báo PASS cho app/version/cách mở đã thử. Chưa thử môi trường spreadsheet mục tiêu ghi NOT_RUN. Các adapter bên ngoài chưa có không phải lý do xây thêm chúng; khi triển khai, kiểm quyền mutate và giới hạn payload tương ứng.

### A21 — Cập nhật và import nguyên tử, chống ghi đè nội dung cũ

Áp dụng cho shared InputService của GUI/import và adapter khi có, theo [08](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md). Không cần AI, network service hay database để kiểm tra.

- Caller giữ **`expected_job_id` + `expected_job_revision` + `expected_job_hash` của snapshot nền**. Khi commit, so cả ba với Job active phía ứng dụng; candidate mới có thể có hash khác vì chính patch đang đổi dữ liệu. Không so expected hash với hash của candidate mới rồi chặn mọi chỉnh sửa hợp lệ.
- Ca đúng: expected tuple khớp, candidate qua validation → commit trọn vẹn một revision mới; các plan/replay cũ được xử lý freshness theo hợp đồng. Không cập nhật rời từng hàng của Job active trong quá trình parse/preview.
- Ca conflict: Job active đã đổi revision; hoặc cùng id/revision nhưng hash khác do import/nhánh nội dung; hoặc active job_id khác → từ chối apply với conflict rõ, không ghi đè hoặc tự rebase. Caller lấy snapshot mới để review/retry theo quyền hiện có.
- Ca race: hai thao tác cùng giữ một expected tuple; sau khi thao tác thứ nhất commit, thao tác thứ hai phải thất bại. Cũng thử thay đổi xảy ra giữa validate/preview và commit. Kiểm tuple và commit phải là một vùng nguyên tử/compare-and-swap tương đương, không chỉ check lúc mở form.
- Candidate import không hợp lệ, vượt giới hạn, bị hủy hoặc phát hiện conflict phải giữ nguyên Job active, revision/hash và file snapshot đang hợp lệ. Chuẩn bị/validate ở vùng tạm; chỉ publish kết quả khi toàn bộ thao tác được chấp nhận.

Local có thể dùng một writer có khóa và thao tác thay snapshot phù hợp runtime; không bắt xây cơ sở dữ liệu/transaction framework. Chưa triển khai adapter AI thì test service/import vẫn bắt buộc, còn nhánh transport AI riêng không áp dụng.

## 4. Kiểm tra AI/agent chỉ khi triển khai adapter

Giữ nguyên mã **AI-01…AI-08** trong [hợp đồng lịch sử](archive/v4_1/16_OPTIONAL_AI_AGENT_EXTENSION_CONTRACT.md), áp dụng theo [hợp đồng hiện hành](04_AI_AND_3D_CONTRACT.md).

| Nhóm | Áp dụng hiện tại |
|---|---|
| AI-01 — Không key/Internet vẫn chạy đầy đủ | Bắt buộc; đã đưa vào A15 |
| AI-02 — Proposal/diff; AI-03 — revision conflict | Adapter chưa làm: AI-specific N/A. Shared InputService vẫn phải kiểm tra validate/version và không ghi đè revision cũ bằng lời gọi nội bộ |
| AI-04 — Không tự bỏ required/nới policy; AI-05 — placement qua validator | Bắt buộc trước khi bật tác vụ agent tương ứng; không được bỏ qua A07–A10 |
| AI-06 — Quyền/budget; AI-07 — nội dung cargo là dữ liệu | Bắt buộc khi adapter có quyền gọi tool/model hoặc xử lý đề xuất ngoài; key/account thật không cần cho các test mock phù hợp |
| AI-08 — Cùng contract GUI/agent | Bắt buộc trước khi cho agent tạo/chỉnh job, solve hoặc export |

Không chặn release của tool không có AI chỉ vì AI-02…AI-08 chưa chạy. Nếu bật adapter sau, ghi thành scope/version mới và chạy tập test tương ứng.

## 5. Pilot có dữ liệu thực: đo giá trị và độ khớp dự báo

### 5.1 Chọn ca và phương pháp đối chiếu

Đề xuất **3–5 job**, trong đó ưu tiên có **1–2 ca có bằng chứng đo/đóng thực**, gồm một ca sát bề ngang hoặc chồng carton. Một job có thể đáp ứng nhiều tiêu chí: mixed SKU, gần đầy, required không xếp đủ, carton phồng. Chưa có đủ job thì báo số ca thực có; không tự tạo thêm “kết quả thực tế”.

- Chọn một Dry profile và hàng carton nằm trong policy đã thử. Ghi mã thiết bị/lô, nguồn/số đo, ngày đo, người đo và cách chọn kích thước đưa vào model.
- So tool với Excel/quy trình hiện tại trên cùng hàng, mục tiêu, orientations, kích thước nền và giả định. Nếu khác, ghi khác biệt và hạn chế so sánh.
- Luân phiên thứ tự thao tác hoặc người thực hiện nếu khả thi; ghi hiệu ứng học. Không thiết kế nghiên cứu thống kê phức tạp cho pilot nhỏ.
- Đo thời gian cả tác vụ, không chỉ solve. Tách thời gian đo hàng/chuẩn bị dữ liệu khi đó là việc mới tool đòi hỏi.
- Chưa có strength data không được kể kiểm tra mặt đỡ hình học thành kiểm chứng độ bền carton.

**Bổ sung v4.3:** chọn rõ ca `CALIBRATION` và ca `HELD_OUT_VERIFICATION` theo [06 §5](06_MEASUREMENT_AND_FIELD_REVIEW.md). Profile/policy và mục tiêu đánh giá được ghi trước khi mở kết quả ca giữ riêng; ca đã được dùng để chỉnh không còn là kiểm chứng giữ riêng. Đây là cách tổ chức 3–5 job hiện có, không bắt buộc tăng cỡ mẫu hoặc tạo một nghiên cứu thống kê.

### 5.2 Hai phép đối chiếu tối thiểu nên có

**V01 — Hàng ngang hoặc cụm carton đã đo:** đo cùng lô, hướng đặt và bề rộng sử dụng thực. Ghi dự báo chiều rộng chiếm chỗ, khoảng dư/thiếu và kết quả xếp thử/quan sát. So Nominal với Measured/Conservative theo cùng ràng buộc. Nếu chỉ thử một hàng, kết luận giới hạn cho hàng đó.

**V02 — Ca đã đóng hoặc chồng thực tế có bằng chứng:** đối chiếu số kiện dự báo xếp được, số kiện thực đã xếp, phần phải chỉnh/bỏ lại và lý do. Ghi rõ quan sát do kích thước/phồng, thao tác, chồng, dữ liệu sai hay một nguyên nhân chưa xác định. Không quy toàn bộ sai lệch cho solver. Nếu chỉ có layout lịch sử từng đóng thành công, kiểm tra model có biểu diễn được layout đó; không đòi heuristic tìm lại chính xác cùng layout.

Ca khác lô hoặc khác container chỉ là tham khảo, không coi là đối chứng trực tiếp. Độ bảo thủ quá mức cũng cần ghi: mô hình có thể dự báo thiếu chỗ trong khi cách đóng đã quan sát vẫn làm được. Điều này gợi ý xem lại dữ liệu/policy, không tự động cho phép bỏ allowance hay ép carton.

### 5.3 Các bảng ghi bằng chứng — để trống đến khi đo

**Bảng nhận diện dữ liệu**

| Case ID | REAL / SYNTHETIC | Container/source/revision | SKU/lot/profile | Phương pháp/ngày đo | File/ảnh/log bằng chứng | Hạn chế |
|---|---|---|---|---|---|---|
| … | … | … | … | … | … | … |

**Bảng so tác vụ lập kế hoạch**

| Case ID | Cách làm | Chuẩn bị dữ liệu | Đến bản review được | Đến export cuối | Lần sửa/trợ giúp | Required đặt/tổng | Optional đặt/tổng | Giới hạn người dùng hiểu? |
|---|---|---|---|---|---|---|---|---|
| … | Manual / Tool | … | … | … | … | … | … | … |

**Bảng đối chiếu kích thước/kết quả ngoài thực tế**

| Case ID | Phạm vi quan sát | Dự báo kiện hoặc bề rộng mm | Quan sát thực | Margin dự báo/thực mm nếu đo được | Chỉnh/bỏ lại | Nguyên nhân/unknown | Kết luận giới hạn |
|---|---|---|---|---|---|---|---|
| … | Một hàng / cụm chồng / cả cont | … | … | … | … | … | … |

**Bảng kỹ thuật tối thiểu**

| Test/Case ID | Build + môi trường | Job hash / run ID / plan hash | PASS/FAIL/NOT_RUN/N/A | Evidence | Việc cần sửa/chốt |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

Không điền sẵn số liệu giả để làm mẫu “đẹp”. Có thể tạo CSV từ các bảng này ở local khi bắt đầu chạy; không cần hệ thống báo cáo riêng.

Các mẫu trống dùng ngay nằm trong [templates/README.md](templates/README.md): số đo gốc, lựa chọn profile, pilot case và báo cáo local. Chúng là Markdown/JSON hỗ trợ, tách khỏi canonical Job. Workbook XLSX review được **ứng dụng tạo từ Plan thực ở thời điểm export**; gói bàn giao không cung cấp bảng tính giả có dữ liệu đóng hàng sẵn.

### 5.4 Quyết định sau pilot

1. **Tiếp tục:** có candidate đạt policy/goal, người dùng hoàn thành tác vụ, kết quả thực quan sát không mâu thuẫn không giải thích được với mô hình, và lợi ích đủ rõ cho phạm vi thử.
2. **Sửa có mục tiêu:** khoanh đúng vấn đề dữ liệu, policy, adapter hoặc UX; chỉ chạy lại nhóm test liên quan và các gate bị ảnh hưởng.
3. **Dùng công cụ hiện có / thu hẹp / tạm dừng:** workflow đang dùng đạt mục tiêu với công sức thấp hơn, hoặc ràng buộc cốt lõi chưa được hỗ trợ đáng tin cậy.

Một candidate bỏ required, dùng thiếu kg, bỏ required check hoặc gắn claim sai không được chấp nhận dù fill/tốc độ tốt. Với chưa đủ dữ liệu hiện trường, có thể chốt “đạt thử nghiệm kỹ thuật, hiệu quả thực tế chưa xác minh”; không đổi thành kết luận sản phẩm vô ích hoặc đã chứng minh thành công.

## 6. Đối chiếu bộ mã lịch sử v4.1

Các file trong `archive/v4_1` giữ nguyên để truy xuất, không phải một danh sách gate bắt buộc bổ sung. Ma trận này giữ liên kết lịch sử; tập hiện hành là mục 2–5 ở trên.

| Mã cũ và nguồn | Áp dụng v4.3.1 |
|---|---|
| [F01–F07, F16](archive/v4_1/03_DECISION_AND_ACCEPTANCE.md) | A02, A03, A06: hình học, phồng, gap, rotations |
| F08–F11, F15 | A07, A11: integrity và stale; thêm GOAL01 vì đủ accounting chưa có nghĩa đủ required |
| F12–F14 | A04, A05, A09: kg, body support, tải chồng theo phạm vi đã khai báo |
| F17, F19 | A13: cửa/path và giới hạn; route chưa làm không được ngụ ý đã kiểm tra |
| F18 | Reefer ngoài pilot: N/A; nếu thêm thì phải có scope và test riêng |
| F20 | Manual drag/edit ngoài MVP mặc định: N/A; thay input/version vẫn kiểm tra A11 |
| F21–F22 | A10, A14: timeout/error và parity |
| [U23–U29](archive/v4_1/10_ORIGINAL_WORKFLOW_RECONCILIATION.md) | A10–A16: replay, rerun, responsiveness, source change, export, axes, môi trường; PDF theo scope, không tự thành bắt buộc |
| [U30–U33](archive/v4_1/11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md) | A12–A16: 3D, KPI đúng, JSON portable; Dry phải đúng, Reefer chưa hỗ trợ không được quảng bá như đã có |
| [R34–R36, R39–R43](archive/v4_1/12_INDEPENDENT_CRITICAL_REVIEW.md) | A01, A03, A06–A11: objective, required, kg, rotations, profile và trạng thái; sửa goal/policy làm đổi job hash |
| R37, R44 | A02, A09: thiếu capability phải được xử lý rõ; không yêu cầu xây 3D zones cho pilot không cần zones |
| R38 | A12–A13: motion thật, path status/fallback; không chứng nhận thao tác |
| R45 | Ngoài kiểm chứng tải sàn/động lực của pilot: ghi giới hạn; nếu có metric thì không trình bày là chứng nhận |
| R46 | A16: thử quy mô có ý nghĩa trên máy thực, không gán ngưỡng chưa đo |
| [SIM-01…SIM-12](archive/v4_1/17_DATA_DRIVEN_3D_SIMULATION_CONTRACT.md) | A11–A14: nhóm replay bắt buộc được gom lại; path-check nâng cao áp dụng có điều kiện theo A13 |
| [AI-01…AI-08](archive/v4_1/16_OPTIONAL_AI_AGENT_EXTENSION_CONTRACT.md) | Mục 4: offline bắt buộc; các nhánh AI/agent chỉ trước khi bật adapter tương ứng |

## 7. Điều kiện dừng kiểm tra và bàn giao

Khi nhóm test cần thiết cho quyết định đang làm đã có bằng chứng đủ, dừng mở rộng kiểm tra tùy tiện và chuyển sang bước tiếp theo. Chỉ chạy thêm khi còn rủi ro cụ thể, phát hiện regression, thay dependency/policy ảnh hưởng kết quả hoặc có gate thực sự áp dụng.

Bàn giao cùng version của source/package đã thử, các snapshot/log tối thiểu, kết quả test và giới hạn còn mở. Các số đo/pilot phải gắn nguồn; những việc chưa chạy phải giữ nguyên NOT_RUN. Không biến số lượng tài liệu hoặc số lượng ca kiểm thử thành thước đo chất lượng thay cho kết quả quan sát.

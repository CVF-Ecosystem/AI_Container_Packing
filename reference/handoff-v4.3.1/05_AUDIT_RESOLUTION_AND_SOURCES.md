# 05 — Xử lý finding và nguồn kiểm chứng

**Phiên bản:** v4.3.1 · **Ngày:** 19-11-2026 · **Nguồn đầu vào:** gói v4.1/v4.2/v4.3, trao đổi người dùng và báo cáo phản biện v4.3 ngày 19-11-2026.

Người dùng yêu cầu tạo phiên bản mới và điều chỉnh các finding của đánh giá độc lập để giao cho agent local. Bản v4.2 sửa hợp đồng/handoff; v4.3 tích hợp sáu đề xuất với đính chính phần dư sau tolerance và ba mode kích thước. V4.3.1 sửa các vấn đề đã xác nhận từ phản biện, đồng thời giữ đúng việc nào cần local chạy thực. **Đã xử lý trong thiết kế không có nghĩa đã xác minh runtime hoặc thực địa.**

## 1. Quyết định tổng thể

Giữ kiến trúc ứng dụng mỏng: dữ liệu chuẩn → adapter solver → kiểm tra độc lập → kết quả chung cho 3D/xuất file. Giữ official PackingSolver là ứng viên đầu tiên. Giữ AI tùy chọn và chuyển động carton theo dữ liệu thật trong MVP. Tập trung probe nhỏ trước, rồi hoàn thiện sản phẩm; chưa có lý do phải tự viết optimizer, thêm nhiều solver hoặc xây mô phỏng vật lý.

## 2. Ma trận finding → sửa đổi → bằng chứng còn cần

| ID | Finding của vòng độc lập | Đã điều chỉnh trong v4.2 | Local còn cần kiểm chứng |
|---|---|---|---|
| V42-01 | Measured chưa có công thức nền rõ, nguy cơ cộng phồng hai lần | `01`: mỗi mode có công thức; body/reserve phân biệt; ví dụ `examples/` | Import/mode selection thực không cộng lại bulge; dữ liệu đo theo lô |
| V42-02 | Collision envelope có thể tạo mặt đỡ ảo | `01`: body-origin, reserve offset, S01/S02 trên body; policy full-base; virtual Z/floor/gap hạn chế rõ | Native candidate đáp ứng body support; không chỉ liên tục reject tất cả output |
| V42-03 | Inventory accounting chưa kiểm xếp đủ required | `01`: GOAL01 độc lập; trạng thái goal riêng; `examples/plan_required_missing.json` là ca âm | Hàng rào thực từ output cuối sau repair tới UI/export |
| V42-04 | Chữ native che khác biệt giữa search/check/repair | `01`: matrix tách SEARCH/CHECK/REPAIR; `02` probe mất required sau repair | Chất lượng và latency trên ca đã biết có cách xếp hợp lệ |
| V42-05 | Chưa khai thác cụ thể copies_min; objective để unknown quá rộng | `01`/`03`: thử native minimum copies trước cơ chế nhiều pass; giữ limits về UID/lot/priority | API artifact đã pin, objective thực, behavior sau repair; không hứa lexicographic tối ưu |
| V42-06 | SKU đơn lẻ không đủ làm khóa nhóm solver | `01`: cargo_type_id gắn lot/profile/dims/kg/rotations/stacking; ví dụ cùng SKU hai lô | Adapter gộp copies và map UID đúng khi số đo hoặc priority khác nhau |
| V42-07 | Hướng quay/offset/corner-center chưa thành một hợp đồng | `01`/`04`: sáu phép đổi trục có dấu, body corner, scene map; QA ví dụ bất đối xứng | Mapping token native và 3D cuối đúng trên runtime đã chọn |
| V42-08 | Motion bắt buộc nhưng fallback reveal có thể thay toàn bộ | `04`: fixture chuyển động bắt buộc; fallback per-UID; FAILED không bị đổi unknown | Play/Step thật trên UI; biết kiểm đến đâu nói đến đó |
| V42-09 | Pilot thiếu đối chiếu vấn đề carton thực tế | `02`: V01/V02, margin dự báo/thực, số kiện/chỉnh/bỏ lại và nguồn dữ liệu | Có 1–2 ca đo/đóng thật; synthetic không thay thế được |
| V42-10 | Handoff bắt mọi AI test dù AI optional | `00`/`02`/`04`: AI-01 offline bắt buộc; các nhánh tích hợp chỉ áp dụng khi có adapter | Chạy luồng đầy đủ không key/Internet; adapter chưa có ghi N/A |
| V42-11 | Comparison runs bị yêu cầu chung một job_hash | `01`/`04`: mỗi run giữ snapshot riêng; compare có thể khác hash, hiện input diff | Không trộn source khi xem hai mode/lô; active ID/revision/hash đúng |
| V42-12 | Nhiều addendum và gate dễ tạo vòng lặp trước SPEC | `00` là phạm vi hiện hành; `03` phân probe/product/release; `02` tập nhỏ trước | Áp dụng CVF thật, không tạo thêm approval mặc định hoặc kiểm mọi khả năng ngoài MVP |
| V42-13 | Ví dụ cũ dùng trạng thái valid nhưng bỏ nhiều check row | Ví dụ mới có toàn bộ required checks, goal riêng, hash thực, evidence synthetic rõ | Local xây schema/validator sản phẩm; QA gói không thay chúng |
| V42-14 | Windows wheel availability còn để unknown chung | `03` và nguồn S04 ghi artifact có sẵn | Cài/import/run/offline trên đúng máy mục tiêu; wheel khác source commit phải đối chiếu |

**Mức đóng finding:** V42-01…14 đã có quyết định/hợp đồng hoặc kế hoạch kiểm chứng cụ thể trong hồ sơ. Các cột cần runtime/field evidence vẫn mở cho local; không đánh dấu các capability đó đã PASS.

## 3. Những nhận định đã kiểm chứng ở cấp nguồn

- Official Python binding có `static_stability`, `maximum_weight_above` và `copies_min`; mass bỏ trống có thể lấy mặc định theo volume. Vì vậy adapter phải truyền kg thực. [S01, S03]
- Tài liệu mô tả kiểm tra ổn định/tải phía trên và bước repair có thể loại kiện. Đây là rủi ro cần đo cho mục tiêu đủ hàng. [S02]
- Bản wheel Windows được công bố trên PyPI; sự tồn tại artifact khác với cài/chạy thành công ở môi trường đích. [S04]
- Hình học hộp không đủ mô tả việc chịu lực của carton ngoài thực tế; tài liệu CTU đề cập cách xếp và truyền tải qua bao bì. [S05, S06]

Phần nghiên cứu từ v4.1 về Stowly, LoadZa, unofficial binding và các lựa chọn khác được giữ nguyên trong archive. Vòng cập nhật này không tuyên bố đã audit lại toàn bộ các repository đó hoặc chạy benchmark so sánh.

## 4. Danh mục nguồn sơ cấp

**Ngày đối chiếu cho v4.2: 18-11-2026.** Trang docs có thể thay đổi; local phải pin artifact/source thực dùng. URL docs là bằng chứng tính năng ở cấp tài liệu, không chứng minh binary đang cài có cùng behavior.

| Mã | Nguồn | Nội dung dùng |
|---|---|---|
| S01 | [PackingSolver box documentation](https://fontanf.github.io/packingsolver/box.html) | Input, rotations, weight, copies_min, tính năng và giới hạn |
| S02 | [Static stability and maximum weight above — internals](https://fontanf.github.io/packingsolver/internals/box/static_stability.html) | Mô hình tiếp xúc, kiểm tra và sửa nghiệm; thuật toán tìm kiếm khác phép kiểm nghiệm |
| S03 | [Python box binding tại SHA nghiên cứu](https://github.com/fontanf/packingsolver/blob/7a60840e62847a76ddb0e25ff6a3ddc7928c342b/python/src/box.cpp) | Có kwargs weight/maximum_weight_above/copies/copies_min; source đã đọc trực tiếp |
| S04 | [PyPI packingsolver 0.1.1373](https://pypi.org/project/packingsolver/0.1.1373/) | Có `packingsolver-0.1.1373-cp312-abi3-win_amd64.whl`, đăng 15-11-2026; target runtime chưa thử |
| S05 | [UNECE CTU Code — Principles of packing](https://wiki.unece.org/spaces/TransportSustainableCTUCode/pages/23102046/3%2BPrinciples%2Bof%2Bpacking) | Annex 7, mục 3.2.1–3.2.4 về tính chất hàng, hướng đặt và carton chịu tải |
| S06 | [IMO — CTU Code](https://www.imo.org/en/ourwork/safety/pages/ctu-code.aspx) | Phạm vi code thực hành, không phải chứng nhận do phần mềm phát ra |
| S07 | [PackingSolver objectives](https://fontanf.github.io/packingsolver/objectives.html) | Tài liệu tổng quát có feasibility; vẫn cần xác minh binding/objective của box artifact cụ thể |
| S08 | [JSON Schema — object](https://json-schema.org/understanding-json-schema/reference/object) | `properties`, `required` và kiểm soát trường bổ sung; đã đối chiếu 18-11-2026 khi đề xuất chuyển hợp đồng thành schema thực thi |

Wheel S04 có SHA-256 công bố `986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3`, provenance trỏ commit `a0669529ef8f07bd46c69084b484a36e9a7642e0`. SHA source S03 là `7a60840e62847a76ddb0e25ff6a3ddc7928c342b`; không coi hai artifact là cùng build. Local tải đúng artifact phải kiểm lại hash và metadata, không chép version này vào kết quả chưa chạy.

## 5. Những thay đổi là quyết định thiết kế của bản mới

Các nội dung sau là **đề xuất triển khai của v4.2**, không giả làm yêu cầu nguyên văn từ người dùng hoặc khả năng sẵn có của upstream:

- Tách physical-bulge model và virtual uncertainty reserve, policy xếp chồng full-base, hạn chế virtual Z ở mặt đỡ.
- Sáu phép đổi trục có dấu, body-corner anchor, scene map `door_front_y_up_v1`.
- Khối lượng decimal string ba chữ số, hash serialization có version và phạm vi hash tách runtime options.
- `GOAL01`, cách tính success và các kiểm tra độc lập.
- Chuyển động theo trục cố định, per-UID fallback và kiểm swept AABB có điều kiện.

Local có thể điều chỉnh các quyết định kỹ thuật này nếu probe chỉ ra phương án đơn giản/đúng hơn; phải ghi delta và chạy lại case liên quan, giữ mục tiêu và giới hạn người dùng đã nêu. Không phải xin người dùng chọn từng field, thư viện hay tên hàm.

## 6. Giới hạn của bản bàn giao

Chưa có: benchmark solver trên Windows đích; bằng chứng tải/chồng carton thật; chứng nhận đường thao tác/thiết bị; SBOM/CVE scan của bản sản phẩm; kết quả người dùng hoàn thành tác vụ trong UI đã xây. Đây là công việc theo giai đoạn của local, không phải thiếu sót được che bằng ví dụ JSON.

Các kết quả QA trong gói xác nhận schema tham chiếu, cấu trúc/hash, vectors và một số invariants trên ví dụ được viết tay. Chúng không chứng minh thuật toán tìm được phương án hoặc màn hình đã có animation. Xem phạm vi chính xác ở `qa/README.md` và `qa/QA_REPORT.md`.

## 7. Sáu đề xuất v4.3 và cách tích hợp

| ID | Nội dung được đồng ý | Tích hợp vào bản hiện hành | Bằng chứng thực thi còn cần |
|---|---|---|---|
| P43-01 | Đầu ra đầu tiên là luồng chạy xuyên suốt; hợp đồng có mã kiểm tra và giá trị chuẩn dùng chung | `00` M1; `01` §11; `03` C/D; `schemas/`; `examples/contract_vectors.json`; `qa/check_contracts.py` | Import/adapter/solver/3D/export runtime dùng đúng hợp đồng trên môi trường đã ghi; Windows chưa thử không đổi thành PASS |
| P43-02 | Chuẩn hóa đo và chọn kích thước đại diện của lô | `01` §3; `06`; mẫu số đo/profile trong `templates/`; A17 | Hai lần nhập cùng mẫu/quy tắc ra cùng dữ liệu; nguồn/phương pháp/trạng thái thật được lưu; max mẫu không bị quảng bá thành bảo đảm toàn lô |
| P43-03 | Đọc phần dư sau tolerance từ ba mode hiện có | `01` §5; `07`; `examples/margin_scenarios.json`; A10/A14/A16 | Hiển thị đúng body/reserve/gap/wall clearance và nguồn; dư 20 mm không bị trừ dự phòng lần nữa; trường hợp không xác định được hàng không bịa số |
| P43-04 | Thông báo có bằng chứng và tóm tắt dễ hiểu | `04`; `07`; `examples/diagnostic_examples.json`; A10/A16 | User phân biệt dữ liệu thiếu, candidate lỗi, proof, hết budget, unsupported và unknown; export cùng nghĩa với UI |
| P43-05 | Tách ca hiệu chỉnh và ca kiểm chứng chưa dùng để chỉnh | `02` §5/A18; `06`; mẫu pilot | Revision/tiêu chí chốt trước ca kiểm chứng; dự báo ghi trước quan sát; ca đã dùng chỉnh không gộp thành bằng chứng dự báo độc lập |
| P43-06 | Sheet review cho người đóng hàng | `04`; `06`; A19 | UID/nhóm/số lượng/hướng khớp Plan; phản hồi đúng nguồn; nhóm/lớp không tự được gọi là loading order đã kiểm |

### Đính chính theo người dùng về đề xuất số 3

Đã có ba mode **Nominal / Measured / Conservative** trong nguồn trước. V4.3 không thêm một bộ ba thuật toán, không thêm mode thứ tư và không yêu cầu sensitivity sweep để được bắt đầu MVP. Công việc chính là hiển thị rõ những khoản đã tính và phần dư còn lại, dựa trên snapshot của mỗi kịch bản hiện có.

Ví dụ 20 mm được giải thích bằng số liệu tổng hợp: lòng cont 2400 mm, wall clearance 10 + 10 mm → usable 2380 mm; bốn body 580 mm + reserve 5 + 5 mm mỗi kiện → tổng 2360 mm; gap 0 mm → dư 20 mm. Phần trống vật lý trong usable là 60 mm, trong đó 40 mm đã dành cho reserve. Các giá trị này chỉ minh họa một hàng; không phải thông số container/hàng thật hoặc chứng minh toàn bài toán.

### Tính chất các bổ sung

Người dùng đã đồng ý đưa sáu đề xuất vào hồ sơ. Những chi tiết như mã diagnostic, cách biểu diễn metadata, schema tham chiếu và quy tắc max theo trục là lựa chọn triển khai được đề xuất để local kiểm chứng/chốt khi làm, không phải nguyên văn một tiêu chuẩn bên ngoài. Các bài thử phần mới sử dụng dữ liệu synthetic và biểu mẫu trống. Không có lời khẳng định native solver hoặc thực địa đã đạt.

## 8. Phản biện v4.3 và quyết định của bản v4.3.1

### 8.1 Đúng nguồn được đánh giá

Báo cáo [CVF_AI_Container_Packing_v4_3_INDEPENDENT_AUDIT_2026-11-19.md](archive/audit/CVF_AI_Container_Packing_v4_3_INDEPENDENT_AUDIT_2026-11-19.md) đánh giá đúng ZIP v4.3 đã giao: SHA-256 `e7a5f6ac7fed43d2cdf119425e7e909cd17e182b071b88de4c247dade48c5b5a`, 403036 bytes, 70 tệp. ZIP đó được giữ nguyên ở [archive/v4_3](archive/v4_3/AI_Container_Packing_Local_Handoff_v4_3_2026-11-18.zip). Báo cáo gốc được giữ nguyên, kể cả những mức độ ưu tiên mà đánh giá độc lập dưới đây điều chỉnh.

Tiếp nhận kết luận tổng thể **giữ làm tài liệu kỹ thuật tham chiếu, sửa có trọng tâm**. Không có bằng chứng phải bỏ kiến trúc hoặc thiết kế lại MVP. Vòng này đã xác nhận lỗi reference S02 và bổ sung các hợp đồng/ca nghiệm thu còn thiếu; không biến mọi mục NOT_RUN thành gate trước khi bắt đầu M1.

### 8.2 Ma trận F01–F10

| Finding của web agent | Đánh giá độc lập | Xử lý trong v4.3.1 | Bằng chứng còn cần local |
|---|---|---|---|
| F01 — Mẫu bàn giao có vẻ cấp quyền BUILD | Nguyên tắc thẩm quyền đúng; chưa có bằng chứng P0 bypass. User đã yêu cầu soạn hồ sơ; quyền thực thi xét ở phiên local | Nhãn mẫu tin nhắn trong START_HERE/03; quyền hiện có được giữ, không bắt phê duyệt lại mặc định | Kiểm quy tắc/quyền thực tế nếu bước cụ thể cần; không suy từ ZIP thành Work Order |
| F02 — Solver phải tìm được phương án qua final support/goal checks | Rủi ro kỹ thuật quan trọng nhất của M1, đã được thừa nhận; chưa phải lỗi runtime đã chứng minh | Thêm bộ `*_stacked_positive.json`, chứng minh layout viết tay hợp lệ và việc phải xếp chồng; M1 yêu cầu chạy solver thật | Output cuối sau repair đạt GOAL01/S01/S02; thời gian, retries/candidate chỉ khi quan sát được. Không yêu cầu tái tạo đúng một layout |
| F03 — Boolean S02 biến unknown thành FAIL | **Finding đúng, đã tái hiện trên reference harness v4.3**; cần sửa cả check và reducer | `check_handoff.py` dùng trạng thái/evidence; regression suite mới; `01`/schema README/A05 thống nhất null khác 0 | Port cùng semantics vào product validator và thử trên runtime; PASS reference không thay test ứng dụng |
| F04 — Thiếu expected hash và invariant ghi/import | Khoảng trống hợp đồng thật. Hash và atomicity bổ sung nhau; chưa quan sát lost update ở app | `04`/`08` chốt expected tuple, atomic compare/apply/commit, collision snapshot; A21 | Hai writers cùng nền chỉ một commit; stale proposal và same-ID/revision/different-hash conflict; lỗi giữ Job cũ |
| F05 — Thiếu acceptance file/bảng tính | Thiếu ca nghiệm thu có thật; không có exploit sản phẩm đã chứng minh | File `08`, A20 và report mẫu: text, formula cells, CSV profile, file hỏng, budgets, không commit dở | Import/export thật, spreadsheet thực trên workflow đã chọn; xác minh cả bảo vệ và tính nguyên vẹn dữ liệu |
| F06 — 5–20 kiện chưa là workload đại diện | Đúng về giới hạn spike; A16 đã yêu cầu quy mô pilot | Ghi rõ workload/máy/constraints trước đo; stress case khi có nhu cầu/rủi ro cụ thể | Solve/render/memory và tác vụ trên quy mô có ý nghĩa; không áp cứng 500/1000 kiện hoặc FPS mặc định |
| F07 — Chưa có solver→UI/motion/user evidence | Phần lớn là công việc nghiệm thu đã có; không phải thiếu hợp đồng mới | A10/M1/report nêu evidence rõ; giữ motion và route checks riêng | Scene/controls/export từ solver output thật, người dùng hoàn thành tác vụ. M1 JSON + CSV hoặc XLSX; đủ định dạng khi nghiệm thu MVP |
| F08 — Schema reference có thể bị hiểu production-stable | Nhắc nhở hợp lý; v4.3 đã gọi reference | README/01/schema README nhấn mạnh phạm vi; giữ core 0.2.0/hash hiện hành | Nếu runtime khác, ghi delta và regression; dữ liệu không tương thích cần version/chuyển đổi rõ |
| F09 — Archive tốn context | Có thể xảy ra do đọc đệ quy; payload nhỏ không phải blocker | START_HERE/README/03 ghi không đọc archive mặc định; giữ lịch sử nguyên byte | Chỉ mở lịch sử khi cần; không thêm một cây tài liệu hiện hành song song |
| F10 — Nhãn synthetic/runtime/incumbent | Chủ yếu là làm cụ thể tiêu chí UI vốn có | `04`, A10 và report phân nguồn input/output, trạng thái run/goal/validation và currentness | Solver thật trên synthetic vẫn SOLVER_OUTPUT nhưng input synthetic; TIMEOUT có incumbent cùng run đạt checks vẫn có thể dùng; không tuyên bố tối ưu toàn cục |

### 8.3 Quyết định S02 chính xác của bản patch

Trong v4.3, đổi `max_weight_above_kg` thành `null` làm `computed_checks` trả S02 false, kể cả load phía trên bằng 0, rồi `validate_plan` chỉ chấp nhận FAIL/FAILED. Đây là lỗi semantic của harness; schema vốn đã cho phép nhiều trạng thái. Một câu trong `schemas/README.md` cũng gộp 0/null thành unknown và đã được sửa.

V4.3.1 **giữ policy unknown → NOT_CHECKED**, kể cả body không chịu tải phía trên. Không đưa ngoại lệ zero-load → N/A vào patch này. `"0.000"` là giới hạn đã biết: không tải phía trên có thể PASS, có tải dương thì FAIL. Muốn thêm quy tắc N/A theo scope ở một phiên bản sau phải nêu policy và evidence, không chỉ đổi nhãn để vượt required checks.

S02 tổng hợp known violation trước, rồi lỗi tính, rồi unknown: vi phạm đã biết không bị một kiện unknown che mất. Reducer Plan chỉ coi required FAIL là FAILED; required thiếu/NOT_CHECKED/ERROR hoặc N/A chưa có căn cứ làm INCOMPLETE. Unknown ở check optional vẫn hiển thị; không tự nâng thành PASS. S01/no-stack độc lập với dữ liệu sức chịu tải. Một giới hạn thật sự bắt buộc vận hành phải nằm trong policy required, không được hạ thành optional để đạt kết quả.

### 8.4 Những đề nghị được điều chỉnh về phạm vi

- Không đặt toàn bộ hồ sơ ở trạng thái chờ quyền mới; phạm vi thực hiện theo phiên local và quy định thực tế.
- Không đòi native solver đã chạy trước khi được bắt đầu M1. M1 chính là việc tạo bằng chứng đó.
- Không kéo cả JSON/CSV/XLSX vào mốc đầu: giữ JSON + một định dạng bảng ở M1, đủ bộ trước nghiệm thu MVP.
- Không thêm DB, nhiều engine, physics, framework AI hoặc mode kích thước thứ tư.
- Không coi mọi Run TIMEOUT là mất toàn bộ candidate. Chỉ giữ candidate của chính run đó, có nguồn và kiểm tra đủ, và nói rõ điểm dừng.
- Không hứa một cách escape CSV an toàn và phục hồi nguyên văn trên mọi phần mềm; chốt consumer/encoding/workflow và bảo toàn dữ liệu chuẩn.

Các yêu cầu bổ sung về nhập/xuất dựa trên nguồn S09–S13 ở [08 §6](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md). Phần kỹ thuật solver S01–S07 giữ ngày đối chiếu lịch sử; bản patch này không tuyên bố đã cập nhật/re-audit mọi upstream.

### 8.5 Mức hoàn tất khi giao

**Đã hoàn tất ở gói:** hợp đồng và hướng dẫn, sửa reference semantics, ví dụ xếp chồng tổng hợp, regression QA, ma trận xử lý phản biện và gói tự đủ để gửi local. Kết quả chạy cụ thể ở [QA_REPORT](qa/QA_REPORT.md).

**Còn mở ở sản phẩm:** native search/repair, atomic writer thật, CSV/XLSX consumer thật, Windows/offline, scene/render/motion và thực địa. Các mục này có tiêu chí ở `02`/`03` và một [báo cáo trống](templates/LOCAL_VERIFICATION_REPORT.md) để local ghi bằng chứng; không đánh PASS trước khi chạy.

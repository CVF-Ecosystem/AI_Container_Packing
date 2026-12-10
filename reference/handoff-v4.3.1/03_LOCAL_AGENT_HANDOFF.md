# 03 — Hướng dẫn agent local

**Phiên bản:** v4.3.1 · **Ngày:** 19-11-2026.

## 1. Mục tiêu công việc

Đưa phương án này đến một luồng thử nghiệm có thể quan sát: nhập Job → chuẩn hóa kích thước → solver → kiểm tra độc lập → xem carton chuyển động → xuất và mở lại cùng dữ liệu. Đây là **M1**, đầu ra đầu tiên; dùng kết quả để khóa SPEC MVP vừa đủ rồi tiếp tục các phần đã được phép. **M2** hoàn thiện nhập số đo, giải thích kết quả, phần dư và sheet review. **M3** kiểm chứng giá trị ngoài thực tế bằng ca hiệu chỉnh tách ca kiểm chứng.

Đọc `00` trước. Không quay lại đánh giá hàng loạt repo khi chưa có blocker cụ thể của ứng viên đầu tiên. Không coi các test chưa chạy là PASS và không dùng dữ liệu synthetic làm bằng chứng đóng hàng thật.

`LOCAL_AGENT_START_HERE.txt` là mẫu tin nhắn để người dùng gửi cho phiên local; chỉ đọc file trong ZIP không tự tạo quyền thực thi mới. Thực hiện theo yêu cầu người dùng và quyền thực tế của phiên local, không xin lại các quyền đã được cấp. Không đọc/quét recursive `archive/` mặc định; chỉ mở phần lịch sử cần cho một câu hỏi truy xuất cụ thể.

Gói đã có [schemas](schemas/README.md), [test vectors/ví dụ](examples/README.md), [hướng dẫn số đo/pilot](06_MEASUREMENT_AND_FIELD_REVIEW.md), [hướng dẫn kết quả/phần dư](07_RESULT_PRESENTATION_AND_MARGIN.md) và [mẫu ghi nhận](templates/README.md). Dùng trực tiếp những phần phù hợp, không viết lại toàn bộ hồ sơ trước khi chạy M1.

## 2. Quyền và môi trường

1. Kiểm tra quy tắc workspace/CVF hiện hành, repository đang làm, branch/worktree và quyền user đã cấp tại local. Không sửa canonical CVF chỉ để phù hợp hồ sơ này.
2. Tiếp tục các việc đọc, rà soát và probe cô lập thuộc quyền đang có. Không xin lại phê duyệt cho các bước đã được user cho phép.
3. Nếu actual CVF đòi work order riêng cho spike và chưa có, chuẩn bị một phạm vi ngắn: những file tạm được tạo, các câu hỏi cần trả lời, ngân sách chạy, đầu ra và cách hoàn tác. Trình một lần với lý do cụ thể; không yêu cầu khóa cả app trước khi được làm thử.
4. Chưa được suy từ gói ZIP rằng có quyền phát hành sản phẩm, gửi dữ liệu thương mại ra cloud hoặc bật dịch vụ ngoài máy. Những hành động đó phụ thuộc yêu cầu/quyền thực tế của phiên local.

## 3. Bước A — Chốt phạm vi thử nhỏ

- Một Dry container hoặc fixture có nhãn synthetic.
- Một bộ 5–20 kiện có nhiều kích thước/hướng; ít nhất một case hai lô cùng SKU.
- Mọi kiện required mặc định; thêm một case có optional để thử ý nghĩa mục tiêu.
- Chọn mô hình chồng đơn giản của `01`; không thêm tải sàn/xe nâng/chằng buộc vào spike.
- Trong M1 phải thử [job_stacked_positive.json](examples/job_stacked_positive.json) bằng solver thật. [Plan mẫu](examples/plan_stacked_positive.json) chỉ chỉ ra một cách xếp hợp lệ theo mô hình; không phải output solver và không buộc runtime khớp layout viết tay.
- Ghi những dữ liệu thật đang thiếu nhưng tiếp tục thử với fixture khi hợp lý.

**Đầu ra:** một mục `Pilot profile` trong báo cáo local, không cần một tài liệu mới cho mỗi câu hỏi.

## 4. Bước B — Kiểm tra ứng viên solver

Ứng viên đầu tiên là official `fontanf/packingsolver`, không phải wrapper `packingsolver3d`. Wheel Windows 0.1.1373 đã được nhận diện ở PyPI; đây là điểm bắt đầu thử, không bắt buộc phải dùng version đó nếu local có bản phù hợp hơn.

- Pin đúng artifact/version/hash của bản thực sự cài. Source nghiên cứu và wheel phát hành có thể khác commit.
- Thử import, `InstanceBuilder`, kg thật, `copies_min`, hướng đặt, payload và timeout ở môi trường đích.
- Với chế độ xếp đủ, thử native objective thực có trong artifact; có thể thử `copies_min=copies` nếu phù hợp. Tên objective trong docs tổng quát không chứng minh API `box` của mọi version hỗ trợ.
- Đọc và kiểm tra kết quả sau toàn bộ bước sửa ổn định; required bị mất phải bị `GOAL01` phát hiện.
- Với positive stacked case, lưu output cuối và GOAL01/S01/S02, budget và thời gian; phải có stacked body thực trong candidate đủ hàng. Known strength có trong fixture; unknown strength ở case khác vẫn NOT_CHECKED theo policy, không hạ check để làm ca đạt.
- Candidate counters/phân bố bị loại/trước–sau repair chỉ ghi nếu API hoặc log thực expose. Không suy tổng candidate từ một output cuối hoặc bịa số 0. Số lần gọi/retry của ứng dụng ghi riêng; không cần sửa native solver để bổ sung telemetry cho spike.
- Tách SEARCH/CHECK/REPAIR như file `01`. Không dùng chữ native như bằng chứng chất lượng tìm kiếm.
- Chỉ đánh giá một fallback khi có blocker được tái hiện: wheel/API không dùng được, không đáp ứng ràng buộc cần thiết hoặc chất lượng tìm phương án không đủ trên case pilot.

Thời gian thử 2/10/30 giây trong tài liệu cũ là ngân sách minh họa. Local chọn ngân sách phù hợp, ghi lại và không biến thành cam kết tốc độ.

## 5. Bước C — Kiểm chứng hợp đồng dữ liệu và hình học

Dùng `examples/` và tự thêm case nhỏ, không viết cả ứng dụng để làm việc này:

- Chuyển Job/Run/Plan/Replay thành runtime schema/model dùng chung; chạy các fixtures và ca âm qua chính đường import của ứng dụng. Tham khảo `schemas/`, không coi PASS cấu trúc là PASS nghiệp vụ.
- Dùng một bộ giá trị chuẩn cho sáu signed rotations, body/envelope/corner/center/scene và hash. Backend tạo hash; frontend không cần thêm một bộ hashing nếu không sử dụng.

- Measured dùng số đo đã phồng, không cộng phồng lần hai.
- Tách thân hộp/vùng dự phòng; chuyển từ corner của envelope về corner thân hộp đúng offset.
- Gap ngang được tính một lần; gap đứng/floor reserve không tạo support giả.
- Sáu hướng quay có dấu, nhất là allowance bất đối xứng.
- Same SKU/different lot không bị gộp sai kích thước/kg.
- Kê khai đủ UID nhưng thiếu required vẫn phải fail mục tiêu.
- Snapshot/revision/hash và kết quả cũ không bị trộn.
- Thiếu số đo ở Measured, kg quá độ chính xác, schema version chưa hỗ trợ hoặc trường constraint chưa biết đều báo rõ; không tự làm tròn/bỏ trường để nhận input.
- Khi xây shared InputService/import, áp expected id/revision/hash và kiểm–commit nguyên tử theo [08](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md)/A21; cả trường hợp cùng id/revision nhưng hash khác cũng conflict. Không cần bật AI hoặc dựng DB để thử đường ghi này.

`qa/check_handoff.py` chỉ kiểm gói/ví dụ, không thay validator độc lập của sản phẩm. Phải có kiểm tra candidate từ solver trên input thật của probe.

Có thể chạy toàn bộ QA của hồ sơ bằng `python qa/run_all.py`; nhóm schema cần dependency tại `qa/requirements.txt`. Các test đó là tham chiếu để local đưa vào luồng runtime, không phải bằng chứng native solver hoặc giao diện đã chạy.

## 6. Bước D — Một scene 3D động và xuất dữ liệu

Chọn công nghệ local thấy phù hợp với Windows/offline; Python + giao diện web local/Three.js là một hướng, không khóa React/Electron hoặc tên framework.

- Render đúng body, UID, hướng và vị trí; theo phép đổi hệ của `04`.
- Chuyển động thật từ staging đến vị trí của phương án, một kiện mỗi lần, có Play/Pause/Step/Reset.
- Fixture JSON viết tay chỉ được dùng kiểm viewer, ghi rõ synthetic. Kết luận luồng solver→viewer phải có ít nhất một kết quả thật do solver tạo.
- Khi chưa kiểm route, hiện minh họa/chưa kiểm chứng; không hứa phát hiện mọi collision.
- Khi có route checker và gặp đường bị chặn, giữ trạng thái thất bại, dừng/highlight, fallback riêng kiện đó; không đổi cả demo thành fade-in để né yêu cầu.
- Xuất JSON và CSV hoặc XLSX từ cùng placements, đối chiếu UID/vị trí/hướng. Trước nghiệm thu MVP cần đủ các định dạng bắt buộc trong `00`.
- Mở lại Job/run đã lưu để đối chiếu; gắn input, log/output cuối và ảnh/clip scene với cùng source. Chỉ ảnh đẹp hoặc replay viết tay không chứng minh luồng solver đã nối thành công.

**Bằng chứng M1 tối thiểu:** positive stacked case phải được solver thực sự thử và có kết quả ghi rõ; để xác nhận native hỗ trợ profile chồng, output cuối phải đạt GOAL01/S01/S02 và các required checks. Nối ít nhất một output thật đã kiểm vào scene chuyển động và file xuất cùng nguồn; có thể dùng chính positive stacked output. Dữ liệu input có thể synthetic. Ghi riêng môi trường đã thử; Windows chưa thử vẫn là NOT_RUN.

Phép thử chồng là công việc **trong M1**, không phải gate trước khi được bắt đầu. Nếu chưa tìm được candidate đạt, báo chưa hỗ trợ/tái hiện blocker và xử lý có giới hạn; không đổi native FAIL thành PASS bằng layout mẫu viết tay. M1 vẫn chỉ cần **JSON + CSV hoặc XLSX**; đủ các định dạng ở nghiệm thu MVP. Nhãn UI phải phân biệt plan viết tay, solver chạy thật trên input synthetic, TIMEOUT có incumbent cùng run và plan archived; ma trận A10 là kiểm tra liên quan.

## 7. Bước E — Chốt lựa chọn theo bằng chứng

Hoàn thành tập probe nhỏ ở `02`, rồi đưa ra một trong bốn kết luận:

| Kết luận | Khi áp dụng |
|---|---|
| `PROCEED_WITH_MVP` | Các hợp đồng quan trọng chạy nhất quán; ứng viên đáp ứng được case pilot; phần còn lại có phạm vi rõ |
| `REVISE_LIMITED_SCOPE` | Cần thu hẹp một profile/kiểu xếp hoặc sửa adapter; vẫn có đường đi rõ |
| `TRY_ONE_FALLBACK` | Có blocker cụ thể của engine/package; giữ nguyên hợp đồng dữ liệu để so một phương án khác |
| `USE_EXISTING_TOOL_OR_DEFER` | Chi phí/giới hạn không tương xứng lợi ích hoặc thiếu dữ liệu thiết yếu cho công dụng được yêu cầu |

Không kết luận no-go cho cả dự án chỉ vì một thuộc tính ngoài MVP chưa hỗ trợ. Không kéo dài retry không giới hạn để che một required constraint chỉ được hậu kiểm mà không tìm được candidate phù hợp.

## 8. Bước F — Hoàn thiện việc dùng công cụ và pilot

Sau M1, thực hiện theo quyền hiện có; không coi các mốc dưới đây là các vòng xin phép bổ sung:

1. **M2 — Nhập số đo/profile:** theo `06`, dùng cùng một phương pháp và giữ số đo gốc; người dùng nhìn được cách chọn kích thước. Nếu dùng max theo từng trục, ghi rõ chỉ là max của mẫu đã đo. Thiếu dữ liệu thực vẫn dùng synthetic để làm UI/import.
2. **M2 — Kết quả có căn cứ:** theo `07`, hiển thị đủ hàng bắt buộc chưa, mode/nguồn dữ liệu, kiểm tra đã/chưa làm và việc còn cần xử lý. Reason/next action lấy từ precheck hoặc validator; không đoán nguyên nhân riêng chỉ từ unplaced.
3. **M2 — Phần dư đúng tolerance:** giữ Nominal/Measured/Conservative. Với hàng đủ điều kiện, hiển thị body + reserve + gap + wall clearance và phần dư sau các khoản đó. Ví dụ 20 mm không bị trừ tolerance lại. Nhận diện hàng chưa làm được thì hiển thị lý do chưa tính, không bịa số dư của cả cont. A10/A14/A16 và các vectors trong `examples/` kiểm nhánh này.
4. **M2 — Sheet review XLSX:** tạo từ cùng Plan/UID, thêm dòng ghi nhận vị trí phải đổi và nguyên nhân. Metadata do app điền; người dùng không phải nhập hash. Nhóm vị trí/lớp là cách đọc, không tự thành thứ tự đóng hàng đã chứng minh.
5. **M2 — Nhập/xuất/cập nhật:** theo `08`, giữ XLSX text, CSV profile được hỗ trợ và canonical raw; giới hạn parse/giải nén; import lỗi hoặc conflict không thay Job active. Thực hiện A20/A21 ở đường runtime tương ứng, không thêm một vòng pentest/framework trước M1.
6. **M3 — Pilot:** tách ca hiệu chỉnh với ít nhất một ca chưa dùng để chỉnh; chốt profile/policy, phạm vi và tiêu chí trước ca kiểm chứng. Ghi dự báo so thực tế, sửa thủ công và thời gian cả tác vụ. Nếu chưa có ca thật, ghi NOT_RUN và tiếp tục phần phát triển được phép.

Trước nghiệm thu MVP, chốt một workload đại diện và máy đích theo A16: số SKU/lô/kiện, profile/rotations/kiểu chồng, budget, nguồn dữ liệu, thời gian đến review, phản hồi Play/Step/cancel và memory quan sát được. 5–20 kiện của M1 chưa chứng minh quy mô đó. Stress case chỉ thêm khi cần giải quyết một rủi ro quy mô cụ thể; không đặt gate chung 500/1000 kiện hoặc FPS cho mọi người dùng.

Không cần thêm một engine thử độ nhạy, chạy tất cả tổ hợp tolerance, dựng dashboard so sánh hoặc thêm thuật toán tối ưu thứ ba để hoàn thành v4.3.1. So sánh hai/ba mode có thể bắt đầu bằng lưu kết quả và trình bày rõ nguồn; UI comparator vẫn có điều kiện.

## 9. Đầu ra tối thiểu của local

Một thư mục evidence nhỏ có thể đủ, với các phần sau trong `LOCAL_VERIFICATION_REPORT.md`:

1. Môi trường, quyền/phạm vi thực hiện và artifact solver đã pin.
2. Bảng từng probe `PASS/FAIL/NOT_RUN/NOT_APPLICABLE` kèm lệnh/log/input/output liên quan.
3. Kết quả solver trước/sau repair nếu API có cung cấp; nếu không có, ghi rõ giới hạn quan sát.
4. Dữ liệu, ảnh hoặc video của scene 3D + file xuất cùng nguồn; không dùng ảnh đẹp thay kiểm tra tọa độ.
5. Những thay đổi nhỏ local đề nghị cho hợp đồng; lý do và tác động.
6. Quyết định bước tiếp theo, phạm vi MVP và công việc còn lại.
7. Khi làm M2/M3: profile/raw measurement tham chiếu; ví dụ thông báo và phần dư; XLSX review; ca hiệu chỉnh/kiểm chứng, tiêu chí đã chốt và kết quả thực sự quan sát.
8. Positive stacked runtime, S02 unknown/required status, ma trận attribution A10; workload/máy mục tiêu; A20 app/version/export profile và A21 commit/conflict. Chưa chạy ghi NOT_RUN; counter API không expose ghi rõ giới hạn quan sát.

Dùng [mẫu báo cáo local](templates/LOCAL_VERIFICATION_REPORT.md) nếu phù hợp; xóa mục không áp dụng hoặc ghi N/A có lý do, không bịa evidence để điền đủ mẫu. Có thể thêm `SPEC_DELTA.md` khi cần tách quyết định, nhưng không bắt buộc sinh 5–10 báo cáo rỗng. Mọi kiểm tra Windows/physical pilot/AI chưa làm phải ghi chưa làm.

## 10. Khi nào cần dừng một thao tác?

- Phát hiện lẫn dữ liệu lô, mất required, kg sai, hình học sai nhưng báo đạt: dừng công bố phương án thành công, giữ evidence để sửa.
- Thiếu quyền cho một hành động cụ thể: hoàn tất các phần được phép và chỉ hỏi đúng quyền thiếu.
- Sắp gửi dữ liệu ra mạng/cài dịch vụ/phát hành ngoài phạm vi: xác minh quyền tương ứng trước.
- Chưa biết strength/thiết bị thực: giữ mode mô hình/planning và disclosure; không tự tạo thông số hoặc kết luận operationally loadable.

Không cần dừng toàn bộ việc phát triển vì chưa có ca đóng hàng thật; chỉ chưa được công bố hiệu quả thực địa.

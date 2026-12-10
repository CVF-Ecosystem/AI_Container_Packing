# 00 — Phạm vi hiện hành v4.3.1

**Ngày:** 19-11-2026. **Trạng thái:** hồ sơ bàn giao đã tích hợp audit, sáu đề xuất hoàn thiện được người dùng đồng ý, đính chính tolerance và các sửa đổi chọn lọc sau phản biện v4.3. Sẵn sàng để local thực hiện một luồng chạy xuyên suốt rồi hoàn thiện MVP theo bằng chứng. Đây là hợp đồng triển khai và tài liệu tham chiếu; không phải chứng nhận runtime hoặc biên bản nghiệm thu sản phẩm.

## 1. Kết quả người dùng cần

Người dùng nhập hoặc sửa bảng carton/container, nhận phương án xếp, biết còn thiếu kiện nào và tại sao, xem các kiện chuyển động đến vị trí tính toán, rồi xuất dữ liệu để xem xét/phối hợp chuẩn bị đóng hàng. Công cụ phải giúp giảm sai lệch giữa kích thước tính toán và carton thực tế, đồng thời giảm thời gian lập phương án.

Không dùng fill rate để che việc bỏ hàng bắt buộc. Không đồng nhất bố trí hình học với khả năng thao tác, sức chịu nén carton, tải sàn hoặc chằng buộc vận tải đã được xác nhận.

## 2. MVP bắt buộc

| Nhóm | Phạm vi hiện hành |
|---|---|
| Thiết bị/hàng | Một cấu hình Dry có nguồn/override; một container mỗi Job; carton hình hộp, nhiều SKU/lô |
| Vận hành | Windows local, dùng offline sau khi cài; không cần tài khoản AI |
| Nhập liệu | Bảng chỉnh sửa, CSV/XLSX; lỗi chỉ rõ hàng/trường; lưu/mở Job bằng JSON; schema và kiểm tra nghiệp vụ dùng chung |
| Kích thước | Giữ ba mode Nominal, Measured, Conservative; nguồn đo/lô, cách chọn số đo đại diện, phần phồng vật lý ước tính và dự phòng tách riêng |
| Mục tiêu | `CAN_ALL_FIT` và `BEST_FEASIBLE_PARTIAL`; mọi kiện bắt buộc được giữ; `GOAL01` suy ra từ dữ liệu và placements |
| Tính toán | Một solver adapter đầu tiên; timeout/cancel; trạng thái lần chạy tách khỏi kiểm tra phương án và kết quả mục tiêu |
| Kiểm tra | UID, tính đầy đủ, thuộc tính lô, mm/kg, bounds/overlap/gap, hướng đặt, payload, hỗ trợ thân hộp trong chính sách pilot, freshness và coverage |
| 3D động | Đúng kiện, đúng kích thước/hướng/vị trí; Play/Pause/Next/Previous/Reset, tốc độ và chọn kiện; dữ liệu thay đổi làm replay cũ stale |
| Kết quả | Số kiện đã xếp/còn thiếu, mức dùng khối lượng/thể tích, lý do có căn cứ và danh sách kiểm tra; tóm tắt dễ hiểu; JSON/CSV/XLSX chung nguồn placements |
| Dư kích thước | Với hàng/cụm đủ điều kiện tính: hiển thị kích thước thân, dự phòng, gap, wall clearance và phần dư sau các khoản đã khai báo. Không suy từ một hàng sang toàn cont; trường hợp không tính được phải ghi rõ |
| Review thực địa | Một sheet xem nhanh trong XLSX, liên kết đúng Plan/UID, chỗ ghi nhận thay đổi và nguyên nhân; dữ liệu phản hồi tách khỏi phương án đã lưu |
| AI sẵn sàng mở rộng | Giao diện nghiệp vụ nội bộ dùng chung; adapter ngoài/LLM không bắt buộc |

V4.3.1 làm rõ chất lượng những đường chức năng đã có: trạng thái unknown của sức chịu tải, ghi Job nguyên tử, import không sửa dở dữ liệu, text trong bảng tính và nhãn kết quả. Chi tiết ở `01`/`04`/`08`, nghiệm thu ở A05/A10/A20/A21. Không thêm engine, dimension mode, cơ sở dữ liệu hay một tầng approval.

Mặc định thận trọng cho pilot xếp chồng: `BOX_MODEL_FULL_BASE` trong `01`, không lơ lửng/không overhang; chỉ kiểm sức chịu tải nếu có dữ liệu. Đây là giới hạn mô hình được đề xuất cho pilot, không phải quy luật áp dụng mọi carton. Local được điều chỉnh bằng SPEC delta có lý do sau probe; không âm thầm nới ràng buộc để nâng fill.

## 3. Có điều kiện hoặc để sau

| Hạng mục | Cách xử lý |
|---|---|
| So sánh hai lần chạy | Ưu tiên nếu làm gọn; mỗi run giữ snapshot riêng, có thể khác hash; tối thiểu lưu được hai kết quả để đối chiếu |
| Thử độ nhạy kích thước bổ sung | Tùy chọn sau luồng cơ bản; không tạo mode thứ tư, không bắt quét hàng loạt tham số. Ba mode hiện có là nền để đọc và đối chiếu kết quả |
| Kiểm tra đường vào hình học | Probe giới hạn; chỉ bật tuyên bố đã kiểm tra khi thực sự có kiểm tra; chuyển động minh họa vẫn bắt buộc |
| PDF, ảnh báo cáo, thêm Dry presets | MVP+; không chặn luồng input → solve → replay → export |
| CLI/loopback API ngoài GUI | Thêm khi client local thật sự cần; dùng cùng services, không dựng framework mới |
| AI advisor | Tùy chọn sau khi có lợi ích đo được; không bắt user đăng nhập model để chạy solver |
| Reefer, pallet phức tạp, nhiều container | Sau MVP hoặc đổi pilot bằng quyết định phạm vi rõ ràng |
| Xe nâng/robot, mô phỏng biến dạng, chằng buộc, airflow | Ngoài mô hình MVP; cần dữ liệu và đánh giá chuyên biệt nếu mở rộng |
| DB lịch sử, WMS/TOS/BI, cloud nhiều người dùng, GPU/RL/GA riêng | Hoãn đến khi có bài toán thực tế và bằng chứng cần thiết |

## 4. Những quy tắc hiện hành

1. **Đo thực tế không cộng phồng hai lần.** `MEASURED` dùng kích thước ngoài đã đo; phần dự phòng riêng chỉ được cộng một lần.
2. **Vùng dự phòng không chịu lực.** S01/S02 dùng thân hộp được mô hình hóa. Native equilibrium trên hộp đã nới chỉ là bằng chứng riêng từ solver.
3. **Không bỏ hàng bắt buộc.** Có đủ tất cả UID ở hai danh sách không đồng nghĩa xếp đủ required. Kết quả mục tiêu được tính lại độc lập.
4. **Không tìm được không có nghĩa vô nghiệm.** Chỉ dùng kết luận chứng minh bất khả thi khi có chứng cứ kiểm tra được; các vi phạm hiển nhiên như required gross mass vượt payload có thể được chứng minh bằng precheck riêng.
5. **So sánh hai run được phép khác hash.** Mỗi viewer/export/replay phải khớp nguồn của chính run đó. Kết quả cũ không tự trở thành kết quả của revision mới.
6. **Chuyển động thật không bị thay bằng fade-in toàn bộ.** Bước bị chặn có thể dừng/highlight/reveal riêng, giữ đúng trạng thái lỗi đường đi.
7. **AI optional phải optional cả trong nghiệm thu.** Offline bắt buộc; bài thử adapter chỉ áp dụng khi adapter có triển khai.
8. **Thực địa là một phần của đánh giá giá trị.** Tối thiểu có đối chiếu số đo/kết quả thực khi muốn khẳng định công cụ giải quyết sai lệch đóng hàng.
9. **Phần dư là kết quả sau dự phòng.** Ví dụ dư 20 mm chỉ có nghĩa khi biết các khoản đã tính. Không dùng 20 mm đó làm một tolerance bổ sung; Measured không cộng lại phần phồng có trong số đo.
10. **Ba mode kích thước không phải ba thuật toán.** Nominal/Measured/Conservative chọn cách mô hình hóa kích thước; hai mục tiêu xếp đủ/xếp một phần giữ nguyên. Không mặc định Conservative luôn lớn hơn mọi số đo thực.
11. **Ca hiệu chỉnh và ca kiểm chứng được phân biệt.** Chốt profile/policy và tiêu chí trước ca kiểm chứng chưa dùng để chỉnh; nếu chỉnh sau khi xem kết quả thì ghi vòng hiệu chỉnh mới.
12. **Lý do phải có căn cứ.** Candidate chưa xếp được, lỗi mặt đỡ của một placement và chứng minh input bất khả thi là ba loại evidence khác nhau. Không tự gọi unplaced là thiếu chỗ khi chưa chứng minh.

## 5. Những thông tin local còn cần lấy, không phải yêu cầu user thiết kế kỹ thuật

| Cần biết | Cách tiến hành khi chưa có |
|---|---|
| Dry container nào thử trước; nội thất/cửa/payload thực tế | Dùng fixture synthetic để phát triển phép thử; không gắn thông số đó thành dữ liệu container thật |
| Một lô carton đại diện và nguồn đo | Bắt đầu từ mẫu tổng hợp có nhãn; khi có lô thật, giữ số đo gốc, trạng thái carton, phương pháp, số mẫu và quy tắc tổng hợp; mẫu tại `templates/` và hướng dẫn `06` |
| Hàng bắt buộc/tùy chọn, hướng đặt, giới hạn chồng | Mặc định mọi kiện required; không đoán sức chịu nén; các quy tắc vận hành phải được người có dữ liệu xác nhận |
| Máy Windows đích và môi trường cài | Local kiểm tra trực tiếp; dùng wheel có sẵn làm ứng viên, không tự hứa chạy trên mọi Windows |
| Người lập kế hoạch và cách làm hiện tại | Quan sát một tác vụ mẫu rồi chọn chỉ tiêu thời gian/độ hữu ích phù hợp |

Không cần chờ đủ tất cả dữ liệu thực để làm probe hình học/goal/replay. Những dữ liệu đó cần trước khi đánh giá giá trị thực địa và phát hành cấu hình pilot đã xác nhận.

## 6. Quyền và tiến trình

Người dùng đã yêu cầu tạo phiên bản mới, đưa các finding và đầy đủ sáu đề xuất hoàn thiện vào hồ sơ, với cách hiểu tolerance đã đính chính. Việc chấp thuận hồ sơ không được diễn giải thành bằng chứng test. Local được tự quyết các chi tiết triển khai thường lệ theo quyền của phiên thực tế; không biến từng đề xuất thành một vòng xin phép mới.

Local áp dụng CVF thực tế của workspace, gồm các giai đoạn INTAKE → DESIGN → SPEC → WORK ORDER → BUILD → REVIEW → FREEZE nếu đó là quy định hiện hành. Hồ sơ này không tự xác nhận HEAD/revision của CVF và không tái xây CVF trong ứng dụng.

Ranh giới công việc:

- **Probe/spike:** code tạm và fixture giới hạn để trả lời vài câu hỏi kỹ thuật; cô lập, có thể bỏ/hoàn tác, báo rõ evidence. Dùng quyền đang có; chỉ xin một quyền cụ thể khi quy tắc thật sự yêu cầu mà phiên local chưa có.
- **Product build:** triển khai phạm vi MVP sau khi đã chốt các lựa chọn cần thiết và có quyền tương ứng.
- **Release/field claims:** cần bằng chứng nghiệm thu và dữ liệu thực; không suy từ việc đọc source hoặc ví dụ tổng hợp.

## 7. Ba mốc triển khai

| Mốc | Đầu ra cần có | Điều kiện áp dụng |
|---|---|---|
| M1 — Luồng chạy xuyên suốt | Một input nhỏ qua chuẩn hóa, solver thật, validator, 3D chuyển động, export và mở lại; schema/test vectors cùng được thử qua runtime | Có thể dùng synthetic; Windows thử khi máy đích sẵn sàng. Chưa thử Windows ghi NOT_RUN, không suy từ Linux |
| M2 — Người dùng đọc và xử lý được | Cách đo/profile, thông báo có căn cứ, phần dư đã tính tolerance, sheet review; chi tiết kỹ thuật nằm trong phần mở rộng | Hoàn thiện cùng các chức năng tương ứng; không cần một dashboard hoặc framework mới |
| M3 — Giá trị ngoài thực tế | Ca hiệu chỉnh tách ca kiểm chứng, revision và tiêu chí chốt trước; ghi dự báo/thực tế, công sửa, thời gian toàn tác vụ | Cần dữ liệu/quan sát thực để kết luận giá trị thực địa; chưa có dữ liệu không chặn M1 |

Đây là thứ tự tạo bằng chứng, không phải ba approval gate mới. Khi kết quả và quyền hiện có cho phép, local tiếp tục bước tiếp theo; chỉ hỏi đúng thông tin hoặc quyền đang thực sự thiếu.

## 8. Cách dùng tài liệu

Phạm vi lấy ở file này. Quy tắc kỹ thuật xem `01`; bài thử và pilot xem `02`; công việc local xem `03`; service ghi/AI/replay xem `04`; lịch sử sửa và nguồn xem `05`/`CHANGELOG`; cách đo/pilot/review xem `06`; cách trình bày kết quả/phần dư xem `07`; nhập/xuất và cập nhật dữ liệu xem `08`. `schemas/`, `examples/` và `templates/` là đầu vào thực thi/tham chiếu. `archive/` chỉ giữ lịch sử, không ghi đè v4.3.1; không đọc đệ quy mặc định.

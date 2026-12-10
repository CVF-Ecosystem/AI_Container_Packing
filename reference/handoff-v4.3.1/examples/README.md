# Ví dụ v4.3.1 — dữ liệu tổng hợp, không phải kết quả solver

Tất cả dữ liệu ở đây là **SYNTHETIC_HAND_AUTHORED**. Kích thước container, số đo lô và giới hạn tải là giá trị phục vụ kiểm tra hợp đồng, không được dùng như thông số thiết bị/hàng thực. Run ở trạng thái `DRAFT`, `solver=null`; không có lệnh solver nào đã được chạy để tạo các layouts này.

13 core files gốc (Job/Run/Plan/Replay, catalog và CSV) giữ nguyên từ v4.2 để đối chiếu tương thích; các mã `SYN-V42`/schema 0.2.0/hash v42 phản ánh đúng nguồn fixtures. Support artifacts v4.3 giữ phạm vi riêng. Ba file `*_stacked_positive.json` được bổ sung ở v4.3.1, dùng cùng schema `0.2.0` và hash `v42-canonical-json-1`; không sửa catalog lịch sử và không giả là Plan do solver tạo.

## Các tệp

| Tệp | Mục đích |
|---|---|
| [job_measured.json](job_measured.json) | 4 UID, cùng SKU nhưng hai lô/type với kích thước đo, kg và reserve khác nhau |
| [run_measured.json](run_measured.json) | Tham chiếu fixture revision 1, không giả có solver |
| [plan_measured.json](plan_measured.json) | Layout viết tay đặt đủ bốn kiện; toàn bộ required checks có row và được QA tính lại |
| [replay_measured.json](replay_measured.json) | Bốn step có đoạn chuyển động thật về mặt dữ liệu, BODY corner và rotation đúng; đường chưa kiểm, không có UI được dựng trong gói |
| [export_measured.csv](export_measured.csv) | Cùng UID/body pose/hash với plan; đọc được bằng Excel như CSV UTF-8 BOM |
| [job_conservative.json](job_conservative.json) | Revision 2, đổi mode/profile và bulge ở lô A; hash đầu vào khác |
| [run_conservative.json](run_conservative.json) | Run fixture khác, giữ đúng snapshot revision 2 |
| [plan_conservative.json](plan_conservative.json) | Layout viết tay khớp body lớn hơn; dùng để kiểm so sánh khác hash |
| [plan_required_missing.json](plan_required_missing.json) | Ca âm: A-001 required nằm ở unplaced; I02 accounting PASS nhưng GOAL01 FAIL, plan FAILED |
| [job_partial.json](job_partial.json), [run_partial.json](run_partial.json), [plan_partial.json](plan_partial.json) | Mode partial, required đủ, một optional nằm ở unplaced; minh họa tính hợp lệ nghiệp vụ, không khẳng định candidate này tối ưu |
| [catalog.json](catalog.json) | Liên kết bốn case cùng kết quả mong đợi để QA chạy |
| [contract_vectors.json](contract_vectors.json) | Giá trị chuẩn cho signed rotations, phép đổi corner/center/scene, hash và Unicode; một vector toán học không tự là profile stack hợp lệ |
| [margin_scenarios.json](margin_scenarios.json) | Ví dụ dư sau tolerance, gap và ba mode hiện có; mô hình một hàng, không phải chứng minh xếp được cả container |
| [diagnostic_examples.json](diagnostic_examples.json) | Ví dụ thông báo theo bằng chứng/phạm vi; không giả đã chạy timeout, precheck hoặc solver thật |
| [job_stacked_positive.json](job_stacked_positive.json) | Ca dương tính mới: năm UID đều required; tổng diện tích đáy vượt diện tích sàn với mọi orientation được phép nên buộc phải có chồng |
| [run_stacked_positive.json](run_stacked_positive.json) | Record `DRAFT`, `solver=null`, chỉ giữ attribution của fixture; time budget chưa được chạy |
| [plan_stacked_positive.json](plan_stacked_positive.json) | Witness viết tay: bốn kiện dưới sàn, một kiện được đỡ toàn đáy BODY; tải chồng, envelope/gap và GOAL01 được QA tính lại |
| [strength_vectors_v431.json](strength_vectors_v431.json) | Support artifact synthetic gồm 13 vector hữu hạn cho tải chồng/giới hạn chưa biết và tổng hợp trạng thái kiểm tra; không phải output solver hoặc đo sức bền thật |

## Những quy tắc được thể hiện

- Lô A nominal `[450,300,250]`, measured outer `[470,310,260]`. Dữ liệu vẫn lưu physical bulge để so mode, nhưng MEASURED không cộng nó lại. Reserve riêng `[2,2,2,2,0,0]` tạo envelope, không tăng kg hay mặt chịu lực.
- Lô B cùng SKU có type riêng, kg và size khác. `YXZ` đổi body world và reserve theo dấu; không gộp chỉ theo tên SKU.
- Tọa độ placement và replay là BODY minimum corner; kích thước placement là world extents. Không phải kích thước nominal, tâm mesh hoặc corner envelope.
- `CAN_ALL_FIT` xét cả optional nằm trong target; optional chỉ được bỏ ở mode partial theo policy. Required luôn thuộc target.
- `GOAL01` thuộc required checks; ca âm giữ tất cả các UID nhưng thiếu hàng bắt buộc. Đây là lỗi mục tiêu, không phải mất inventory hoặc lỗi overlap.
- Plan giữ hash/source đầy đủ. So revision 1 và 2 được phép khác job hash; không ép một hash chung để so sánh.
- Replay path vẫn `NOT_CHECKED`; việc QA xác nhận segment/endpoint đúng không có nghĩa đường đã được kiểm tra va chạm.

## Ca dương tính bắt buộc xếp chồng

`job_stacked_positive.json` là đầu vào nhỏ cho **M1 positive stacked reference**. Container giả lập có kích thước trong `[1200,900,1000]` mm, payload `150.000` kg. Năm UID đều required và thuộc target; chỉ được đặt `XYZ`. Hai type có cùng SKU nhưng khác lot, khối lượng và giới hạn tải, nên không được gộp chỉ theo SKU.

| Thành phần | Giá trị theo fixture |
|---|---|
| Nominal mỗi kiện | `[570,420,290]` mm |
| Physical bulge | 5 mm mỗi mặt, tạo BODY Conservative `[580,430,300]` mm |
| Virtual reserve | 5 mm mỗi mặt X/Y, 0 ở hai mặt Z; envelope `[590,440,300]` mm |
| Gap giữa envelopes | `[2,2,0]` mm; wall clearance bằng 0 |
| Khối lượng | Ba kiện lot A × 10 kg + hai kiện lot B × 12 kg = **54 kg** |
| Giới hạn tải phía trên | Lot A: 40 kg; lot B: 30 kg; đều là giá trị khai báo synthetic |

Chứng minh cần chồng chỉ dùng một điều kiện cần đơn giản: diện tích đáy của năm BODY là `5 × 580 × 430 = 1.247.000 mm²`, lớn hơn toàn bộ sàn `1200 × 900 = 1.080.000 mm²`. Vì tất cả kiện required, chỉ có `XYZ` và không được overlap, không có phương án đặt đủ năm kiện trực tiếp trên sàn. Việc thêm reserve/gap không làm điều kiện sàn này dễ hơn. Đây không phải proof Job vô nghiệm: Plan viết tay đi kèm cho một witness xếp chồng hợp lệ trong mô hình đã khai báo.

Trong witness, `STACK-A-001`, `STACK-A-002`, `STACK-A-003`, `STACK-B-001` đứng ở sàn. `STACK-B-002` đặt tại BODY origin `[5,5,300]`, ngay trên `STACK-A-001` tại `[5,5,0]`; hai mặt BODY tiếp xúc đúng và phủ đủ đáy `580 × 430` mm. Kiện dưới chịu đúng 12 kg ≤ 40 kg; bốn UID còn lại có tải phía trên bằng 0 và giới hạn đã biết. Không có reserve Z hoặc gap Z tạo mặt đỡ ảo. QA đồng thời kiểm envelopes nằm trong biên và đạt gap; native `E01`, đường đi, áp lực sàn và thực địa vẫn `NOT_CHECKED`.

Local dùng **Job** này để chạy solver thật trong M1, giữ `GOAL01`, `S01`, `S02` và các kiểm tra bắt buộc khác ở output cuối. Solver được tìm **bất kỳ layout hợp lệ nào**, không cần khớp tọa độ witness. Record command/version/options, thời gian, output và check report của run thật riêng; đếm candidate bị loại chỉ khi API thực có thể cung cấp. Incumbent hợp lệ của chính run `TIMEOUT` vẫn dùng được theo file 04; không ép trạng thái `COMPLETED`.

Nếu native gặp blocker, có thể tách một ca support đơn giản hơn để xác định lỗi mapping/capability; ghi rõ đó là ca chẩn đoán khác. Không bỏ required, reserve/gap hoặc load constraint khỏi ca chính rồi báo ca chính PASS. Việc witness qua reference QA chỉ xác nhận phép tính của fixture này, chưa chứng minh solver tìm được nó, hiệu năng trên Windows, đường bốc xếp hay sức chịu tải của carton thật.

## Cách sử dụng

Chạy `python qa/run_all.py` từ thư mục gốc gói; hướng dẫn dependency schema tại `qa/README.md`. Dùng fixtures để dựng InputService, validator, viewer và export ở local; sau đó nối kết quả solver thật và ghi evidence riêng.

Riêng ba file stacked chạy bằng `python qa/check_v431_reference_cases.py`. Script dùng evaluator reference đa trạng thái trong `check_handoff.py` và dependency JSON Schema đã có; chạy offline, không gọi solver, không viết lại fixtures. Nó kiểm schema/refs/hash, điều kiện buộc chồng, witness BODY/load và các biến thể âm trong bộ nhớ. Do dùng helper có assertion, script từ chối `python -O`; không báo PASS khi các assertion bị tắt.

Hợp đồng kiểu/field và semantics hiện hành nằm trong [01_TECHNICAL_CONTRACT.md](../01_TECHNICAL_CONTRACT.md) và [04_AI_AND_3D_CONTRACT.md](../04_AI_AND_3D_CONTRACT.md). [JSON Schema tham chiếu](../schemas/README.md) không kiểm hết các quan hệ nghiệp vụ, hình học hoặc evidence. Local có thể dùng JSON Schema/Pydantic hoặc công cụ phù hợp để thực thi hợp đồng; phải giữ các invariants đã chốt và các ca âm.

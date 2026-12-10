# Kết quả QA đóng gói v4.3.1

**Ngày:** 19-11-2026. **Môi trường tạo/kiểm hồ sơ:** Python 3.12.14, Linux, jsonschema 4.26.0. Đây không phải máy Windows đích.

**Kết quả hồ sơ:** PASS trong phạm vi sáu bộ kiểm bên dưới, chạy bằng `python -B qa/run_all.py` với manifest. Dữ liệu đều synthetic; các mẫu thực địa/runtime vẫn trống hoặc NOT_RUN. Không chạy solver, writer/importer/exporter sản phẩm hoặc ứng dụng hoàn chỉnh.

## 1. Kết quả đã kiểm ở phiên bản này

| Bộ kiểm | Kết quả | Phạm vi |
|---|---|---|
| Core fixtures + manifest | PASS — 20 nhóm | Bốn case core, goal/accounting/body/support/reserve/lot/rotation, source/hash/replay/CSV; liên kết Markdown và manifest mọi thành phần |
| Reference schemas + vectors | PASS — 100/100 case | 26 schema cases, 38 ca âm cấu trúc, 10 case schema/nghiệp vụ, 2 parser, 24 vector/hash/Unicode/mode; tăng ba case schema cho bộ stacked mới |
| S02 và reducer | PASS — 39/39 case, gồm 13 strength vectors | Unknown ở sàn/chồng; known zero; tải dưới/bằng/vượt ngưỡng; required/optional; mixed known FAIL + unknown; thiếu/error/N/A không có quy tắc; chống bỏ row FAIL |
| Positive stacked reference | PASS — 9 nhóm | Job/Run/Plan theo schema hiện có; refs/hash; tổng diện tích đáy buộc có chồng; BODY contact/load/envelope/goal; ba biến thể âm trong bộ nhớ |
| Margin/diagnostics | PASS — 6 margin + 6 diagnostic cases + 8 ca âm | Dư 20 sau reserve; body-empty 60 trong usable; ba mode; n−1 gaps; đúng phạm vi bằng chứng |
| Toàn vẹn nguồn và mẫu | PASS — 11 nhóm | ZIP v4.2/v4.3, 19 tệp v4.1, 13 core files, bốn schema JSON và audit gốc giữ nguyên; template trống; JSON hợp lệ; không bytecode/file tạm |

Các đơn vị kiểm khác nhau không được cộng thành tỷ lệ độ chính xác sản phẩm. PASS của ca âm nghĩa phát hiện đúng điều sai; witness viết tay không được gọi là một nghiệm solver đã tìm được.

`PACKAGE_MANIFEST.json` ghi mọi tệp trừ chính manifest. ZIP cuối được kiểm CRC, inventory, đường dẫn thành phần và so bytes với thư mục nguồn; QA mặc định được chạy lại trên bản giải nén để xác nhận gói tự đủ trong môi trường dependency đã cài. Không dùng `--skip-manifest` làm kết quả release.

## 2. Sửa F03 và kết quả quan trọng

Reference cũ biến unknown strength thành false/FAIL. V4.3.1 đổi API `computed_checks()` sang status strings và bổ sung report S02 theo UID, tải phía trên, giới hạn, descendant UIDs và reason. Callers phải so trạng thái rõ ràng; `all()` trên các chuỗi sẽ sai vì chuỗi `FAIL` cũng truthy.

| Ca hữu hạn | S02 | Plan khi S02 required và không có required FAIL khác |
|---|---|---|
| Không tải phía trên, giới hạn null | NOT_CHECKED | INCOMPLETE |
| Có tải phía trên, giới hạn null | NOT_CHECKED | INCOMPLETE |
| Không tải phía trên, giới hạn 0.000 đã biết | PASS | VALIDATED_DECLARED_CHECKS nếu các required checks khác đạt |
| Có tải dương, giới hạn 0.000 | FAIL | FAILED |
| Có tải đã biết ≤ giới hạn đã biết | PASS | Theo các required checks còn lại |
| Có tải đã biết > giới hạn; một UID khác unknown | FAIL | FAILED |
| Required check thiếu hoặc ERROR, không có required FAIL | Theo check cụ thể | INCOMPLETE |

Giữ policy unknown → NOT_CHECKED kể cả zero load; không thêm N/A exception. Với S02 optional, unknown vẫn có dòng kết quả và không tự biến thành PASS. S01/no-stack độc lập với strength.

Nếu thiếu row của check mà independent recomputation đã xác nhận FAIL, nhãn INCOMPLETE không được che vi phạm đó: FAILED vẫn ưu tiên. Hai ca hồi quy kiểm việc bỏ GOAL01 FAIL và G03 FAIL. Nếu chỉ thiếu row không có known required FAIL, Plan phải giữ INCOMPLETE.

Các required capability ngoài tập hữu hạn của harness trả `HarnessScopeError` rõ; không giả PASS. Harness này chưa là validator tổng quát cho mọi policy. Nó không có quy tắc required-N/A nào đã được chứng minh và không dùng một nhãn N/A tự khai để miễn kiểm tra.

## 3. Witness xếp chồng đã kiểm, native search chưa chạy

Bộ `job/run/plan_stacked_positive.json` có năm kiện required, hai lô cùng SKU và tổng khối lượng 54 kg. Chỉ cho orientation XYZ. Tổng diện tích đáy BODY 1.247.000 mm² lớn hơn diện tích sàn 1.080.000 mm², nên không thể xếp đủ cả năm trực tiếp trên sàn.

Witness đặt bốn kiện dưới sàn và một kiện lên đúng mặt BODY của kiện dưới. Tải chồng 12 kg so với giới hạn khai báo synthetic 40 kg; virtual reserve Z và gap Z bằng 0. Cả 11 required checks được reference tính lại thành PASS. Native equilibrium, route và field checks vẫn NOT_CHECKED. Run là DRAFT, solver=null, evidence là SYNTHETIC_HAND_AUTHORED.

Ba counterexamples trong bộ nhớ kiểm: nâng kiện trên thêm 1 mm làm S01 FAIL; hạ giới hạn thật xuống 11.999 kg làm S02 FAIL; bỏ required UID phía trên làm GOAL01 FAIL dù accounting đầy đủ và bốn kiện trên sàn vẫn đúng hình học.

Local phải chạy **Job** qua solver thật rồi kiểm output cuối. Không chép witness này thành output native và không bắt solver khớp đúng tọa độ mẫu.

## 4. Tính tương thích và các bổ sung tài liệu

- Core schema vẫn 0.2.0, hash contract vẫn v42-canonical-json-1. Bốn schema JSON giữ byte từ v4.3; original core fixtures/catalog/CSV giữ byte từ v4.2.
- Ba mode và quy tắc tolerance giữ nguyên. Phần dư 20 mm tiếp tục là sau body/reserve/gap/clearance, không bị trừ tolerance lần nữa.
- F04 đã có contract expected tuple/atomicity/import conflict; F05 đã có A20 và file 08. Đây là bổ sung yêu cầu, chưa là test implementation.
- A10/M1/template báo cáo phân biệt input/output provenance, timeout incumbent và archived result. M1 vẫn JSON + CSV hoặc XLSX.
- Báo cáo phản biện gốc và ZIP v4.3 được giữ nguyên trong archive; bảng F01–F10 ở file 05 xác định cách tiếp nhận hiện hành.

Hai suite mới gọi helper có assert nên từ chối chế độ `-O` với exit 2. Suite stacked báo thiếu dependency bằng exit 2; không tải package hoặc trả PASS khi chưa chạy. Runner cũng chặn `-O`. Lượt release dùng Python bình thường và dependency đã pin, không dựa vào assertion bị tắt.

## 5. Những bằng chứng vẫn cần local

| Việc | Trạng thái tại bàn giao |
|---|---|
| Native solver/API/copies_min/repair và tìm được stacked-positive output | NOT_RUN |
| InputService atomic writer, stale proposal, race và import conflict | NOT_RUN |
| CSV/XLSX consumer thật, formula/literal handling, giới hạn nhập/giải nén | NOT_RUN |
| Windows target, cài đặt và luồng offline | NOT_RUN |
| Parser/adapter/viewer/export sản phẩm cùng dùng đúng hợp đồng | NOT_RUN |
| UI 3D, Play/Pause/Step/Reset và workload đại diện | NOT_RUN |
| Nhận diện hàng/corridor trong Plan thật, hiển thị margin | NOT_RUN — mới có contract và finite vectors |
| Đường chuyển động liên tục/thiết bị | NOT_RUN |
| Carton thật, đo theo lô, calibration và held-out pilot | NOT_RUN |
| XLSX review do ứng dụng tạo và người đóng hàng sử dụng | NOT_RUN |
| SBOM/CVE của dependency sản phẩm đã chọn | NOT_RUN |

Các mục này được triển khai theo A01–A21 và M1–M3 khi chức năng/môi trường tương ứng có sẵn; không yêu cầu hoàn tất chúng trước khi bắt đầu M1. [Mẫu báo cáo local](../templates/LOCAL_VERIFICATION_REPORT.md) có chỗ ghi trạng thái và evidence thật.

## 6. Tái lập

Từ thư mục gốc giải nén, chạy:

```bash
python -B qa/run_all.py
```

Dependency schema theo [requirements.txt](requirements.txt). Sáu script chỉ đọc dữ liệu, chạy offline và không gọi solver. Chi tiết phạm vi tại [README.md](README.md); bỏ qua một suite hoặc thiếu dependency không được báo toàn gói PASS.

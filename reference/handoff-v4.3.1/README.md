# AI Container Packing — Local Handoff v4.3.1

**Ngày:** 19-11-2026 · **Ngôn ngữ:** Tiếng Việt · **Phạm vi:** một Dry container, carton hình hộp, Windows local/offline.

**Bản để giao agent local:** đã tích hợp finding độc lập của v4.2, đủ sáu đề xuất hoàn thiện của v4.3 và các sửa đổi có căn cứ sau phản biện v4.3. Ba chế độ Nominal/Measured/Conservative giữ nguyên; phần dư được tính **sau** các khoản phồng/dự phòng/khoảng chừa đã khai báo.

Mục tiêu đầu tiên là có một luồng chạy được: **nhập Job → chuẩn hóa → solver → kiểm tra độc lập → 3D chuyển động → xuất và mở lại kết quả**. Các cải thiện nhập số đo, giải thích kết quả và pilot được triển khai theo ba mốc ở `00`/`03`, không tạo vòng nghiên cứu hoặc phê duyệt mới.

## Bắt đầu ở đây

1. Đọc [00_CURRENT_MVP_BASELINE.md](00_CURRENT_MVP_BASELINE.md): phạm vi và ba mốc M1–M3.
2. Đọc [03_LOCAL_AGENT_HANDOFF.md](03_LOCAL_AGENT_HANDOFF.md): việc cần làm và bằng chứng cần trả.
3. Dùng [01_TECHNICAL_CONTRACT.md](01_TECHNICAL_CONTRACT.md), [02_ACCEPTANCE_AND_PILOT.md](02_ACCEPTANCE_AND_PILOT.md) và [04_AI_AND_3D_CONTRACT.md](04_AI_AND_3D_CONTRACT.md) theo phần đang triển khai.
4. Khi làm dữ liệu thực/UX, dùng [06_MEASUREMENT_AND_FIELD_REVIEW.md](06_MEASUREMENT_AND_FIELD_REVIEW.md) và [07_RESULT_PRESENTATION_AND_MARGIN.md](07_RESULT_PRESENTATION_AND_MARGIN.md).
5. Khi làm đường nhập/xuất/ghi, áp dụng [08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md](08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md). Muốn biết phản biện nào đã xử lý ở đâu, đọc bảng F01–F10 trong [05](05_AUDIT_RESOLUTION_AND_SOURCES.md).

Gửi nguyên ZIP này; mẫu tin nhắn bàn giao đã nằm ở [LOCAL_AGENT_START_HERE.txt](LOCAL_AGENT_START_HERE.txt). Không cần ghép với ZIP cũ; bản v4.3/v4.2, nguồn v4.1 và báo cáo phản biện gốc đã có trong `archive/` để truy xuất. **Không quét/đọc đệ quy archive mặc định**; chỉ mở nguồn lịch sử khi cần một quyết định cụ thể. QA toàn vẹn có thể kiểm bytes archive mà không yêu cầu agent đọc lại toàn bộ nội dung.

## Sửa đổi trọng tâm của v4.3.1

| Điểm | Thay đổi bàn giao |
|---|---|
| F03 — Trạng thái sức chịu tải | S02 trả trạng thái nhiều giá trị và evidence theo UID; required unknown/error/thiếu check dẫn tới INCOMPLETE, known violation của required check dẫn tới FAILED. `null` là unknown; `"0.000"` là giới hạn đã biết. Không thêm ngoại lệ N/A cho zero load. |
| F04 — Chống ghi đè dữ liệu | Expected ID/revision/hash và compare/apply/commit nguyên tử; import trùng identity nhưng khác nội dung phải conflict hoặc tạo Job mới. |
| F05 — Nhập/xuất | A20 và file 08 quy định literal text, công thức trong XLSX, CSV theo ứng dụng đích, input hỏng/vượt giới hạn và giữ nguyên Job khi lỗi. |
| F02 — Chứng minh solver tìm được bố trí | Thêm một Job xếp chồng dương tính cùng Run/Plan viết tay đã kiểm để local thử engine thật trong M1; không dùng layout này thay bằng chứng solver. |
| F10 — Nhãn bằng chứng và timeout | Kiểm riêng output viết tay, solver thật trên input synthetic, incumbent cùng run bị timeout và kết quả cũ; không ép mọi candidate dùng được phải có Run COMPLETED. |
| F01/F06–F09 — Cách bàn giao | Nhãn mẫu tin nhắn, quyền phiên local, workload/máy đại diện, schema reference và giới hạn đọc archive rõ hơn; M1 vẫn JSON + CSV **hoặc** XLSX. |

Chi tiết tiếp nhận/điều chỉnh của từng finding nằm trong `05`; QA đã thực hiện nằm trong `qa/QA_REPORT.md`. Quyết định thiết kế đã cập nhật không đồng nghĩa runtime đã PASS.

## Sáu đề xuất đã được tích hợp

| Đề xuất | Nội dung cụ thể | Tài liệu/đầu vào |
|---|---|---|
| 1. Luồng chạy xuyên suốt + hợp đồng thực thi | M1 có solver output thật, schema/model dùng chung, test vectors nối backend/3D/export | `01`, `03`, `schemas/`, `examples/contract_vectors.json` |
| 2. Chuẩn hóa đo và profile | Trạng thái carton, cách đo, mẫu gốc, quy tắc chọn số, nguồn/lô/revision; max quan sát không là bảo đảm toàn lô | `06`, `templates/`, A17 |
| 3. Giải thích khoảng dư sau tolerance | Giữ ba mode; hiển thị body/reserve/gap/wall clearance/phần dư; phân biệt dư theo cấu hình với khe trống vật lý | `07`, `examples/margin_scenarios.json` |
| 4. Thông báo có căn cứ | Tóm tắt bốn câu hỏi; phân biệt thiếu dữ liệu, precheck, candidate lỗi, hết budget, unsupported và unknown | `04`, `07`, `examples/diagnostic_examples.json` |
| 5. Pilot có ca kiểm chứng riêng | Ca hiệu chỉnh tách ca chưa dùng để chỉnh; chốt revision/tiêu chí trước khi so thực tế | `02`, `06`, A18, mẫu pilot |
| 6. Sheet review cho người đóng hàng | Nhóm/UID/lô/hướng từ đúng Plan; phản hồi hiện trường liên kết đúng phương án, không sửa Plan gốc | `04`, `06`, A19 |

Mục 3 được thu gọn theo ý kiến người dùng: **không thêm mode thứ tư, không cộng tolerance hai lần và không bắt chạy một engine thử độ nhạy mới**. So sánh nhiều run hoặc quét tham số chỉ làm khi hữu ích và có phạm vi riêng.

## Nội dung gói

| Tệp/thư mục | Vai trò |
|---|---|
| `00_CURRENT_MVP_BASELINE.md` | Nguồn duy nhất xác định phạm vi hiện hành |
| `01_TECHNICAL_CONTRACT.md` | Kích thước, hình học, mục tiêu, solver, validator, trạng thái, hash và hợp đồng thực thi |
| `02_ACCEPTANCE_AND_PILOT.md` | Probe nhỏ, nghiệm thu chức năng, pilot và bằng chứng cần có |
| `03_LOCAL_AGENT_HANDOFF.md` | Thứ tự triển khai, quyền theo phiên local và đầu ra tối thiểu |
| `04_AI_AND_3D_CONTRACT.md` | 3D động bắt buộc, path/fallback trung thực, AI tùy chọn, UX/export |
| `05_AUDIT_RESOLUTION_AND_SOURCES.md` | Ma trận finding/đề xuất, nguồn và giới hạn bằng chứng |
| `06_MEASUREMENT_AND_FIELD_REVIEW.md` | Cách đo, profile, hiệu chỉnh/kiểm chứng và sheet review |
| `07_RESULT_PRESENTATION_AND_MARGIN.md` | Thông báo có căn cứ và tính/hiển thị phần dư sau tolerance |
| `08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md` | Literal text, giới hạn nhập, lỗi không sửa Job và ghi/import snapshot có kiểm soát |
| `schemas/` | Bốn JSON Schema tham chiếu; không thay semantic/geometry validator |
| `examples/` | Core fixtures giữ nguyên từ v4.2; vectors/ví dụ giải thích và bộ stacked-positive đều có nhãn tổng hợp |
| `templates/` | Biểu mẫu trống và JSON bổ trợ để local ghi số đo, chọn profile, pilot và báo cáo; không phải Job runtime |
| `qa/` | Kiểm tra schema, vectors, ví dụ và toàn vẹn gói; kết quả đã chạy nằm trong `QA_REPORT.md` |
| `archive/v4_1/` | Toàn bộ 19 tệp nguồn v4.1 giữ nguyên byte |
| `archive/v4_2/` | ZIP v4.2 đã giao, giữ nguyên byte |
| `archive/v4_3/` | ZIP v4.3 được phản biện, giữ nguyên byte |
| `archive/audit/` | Báo cáo phản biện v4.3 nguyên bản; phản hồi áp dụng hiện hành nằm trong `05` |
| `CHANGELOG.md`, `PACKAGE_MANIFEST.json` | Lịch sử thay đổi và danh mục/kích thước/SHA-256 của bản này |

## Phiên bản và thứ tự ưu tiên

**Phiên bản hồ sơ là v4.3.1; core schema vẫn là `0.2.0`, hash contract vẫn là `v42-canonical-json-1`.** Các schema là hợp đồng tham chiếu, chưa là lời cam kết API/serialization production-stable. Mã version trong core fixtures không đổi vì cập nhật hướng dẫn; mẫu số đo/pilot/margin vẫn là tài liệu bổ trợ, không nhét vào Plan đã lưu hoặc dùng làm constraint ẩn. Nếu runtime cần delta không tương thích, ghi phiên bản/chuyển đổi và ca hồi quy tương ứng.

`00` quản lý phạm vi; `01` quản lý dữ liệu/hình học; `04` quản lý service ghi/AI/replay; `06` quản lý đo/pilot/review; `07` quản lý kết quả/phần dư; `08` chi tiết đường nhập/xuất/ghi theo `01`/`04`; `02` kiểm chứng các yêu cầu đó; `03` hướng dẫn công việc. Schema/ví dụ phải khớp các hợp đồng. Nếu phát hiện xung đột, sửa bằng delta ngắn và thử lại phần liên quan, không âm thầm chọn cách bỏ ràng buộc.

`archive/` chỉ là lịch sử. Các câu cũ về Play/Step là MVP+, bắt toàn bộ AI tests hoặc mô tả allowance chưa phân biệt đã được thay thế bởi bộ hiện hành.

## Trạng thái bằng chứng

Đã thực hiện cập nhật hồ sơ và các kiểm tra ghi ở [qa/QA_REPORT.md](qa/QA_REPORT.md). Core layouts đều được viết tay để kiểm hợp đồng; các ví dụ margin/diagnostic không phải kết quả chạy solver hoặc quan sát hiện trường.

Chưa thực thi native solver, chưa kiểm bộ cài/luồng Windows đích, chưa render UI ứng dụng và chưa đóng hàng thực. Những mục này có probe/tiêu chí cụ thể để local thực hiện. PASS của hồ sơ không được dùng thay PASS của M1/M2/M3.

Local tiếp tục các hành động đã được user cho phép trong phiên và tuân thủ quy tắc workspace thực tế. Không xin lại quyền đã có; chỉ xác minh quyền riêng khi bước cụ thể thật sự vượt phạm vi.

## Tự kiểm tra

Python 3.10 trở lên. Từ thư mục gốc vừa giải nén:

```bash
python qa/run_all.py
```

Nhóm JSON Schema dùng dependency được pin trong [qa/requirements.txt](qa/requirements.txt). Các nhóm còn lại dùng thư viện chuẩn. Scripts không tự cài thư viện, không gọi mạng hoặc solver, không sửa dữ liệu. Thiếu dependency phải báo chưa chạy, không báo PASS. Hướng dẫn chi tiết tại [qa/README.md](qa/README.md).

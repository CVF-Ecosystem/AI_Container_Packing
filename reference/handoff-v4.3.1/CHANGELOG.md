# Changelog — v4.3.1, 19-11-2026

## v4.3.1 — Cập nhật chọn lọc sau phản biện v4.3

Người dùng yêu cầu cập nhật và gom toàn bộ phần bàn giao vào một ZIP. Gói này tự đủ để local bắt đầu; không cần ghép thêm các phiên bản cũ.

1. **Sửa F03 trong reference QA:** thay S02 boolean bằng trạng thái/evidence, reducer Plan theo required checks, regression unknown/known-zero/optional/mixed failures. Unknown giữ NOT_CHECKED, kể cả zero load; chưa thêm policy N/A mới.
2. **Làm rõ F04:** UpdateProposal có expected ID/revision/hash, kiểm và ghi nguyên tử; import trùng ID/revision khác nội dung phải conflict hoặc tạo Job mới; A21 kiểm implementation thật.
3. **Bổ sung F05:** file 08 và A20 cho literal text, formula cell, CSV theo consumer/workflow, giới hạn tài nguyên và lỗi import không đổi active Job. Chưa có security-runtime PASS.
4. **Tăng giá trị M1:** bộ Job/Run/Plan viết tay xếp chồng dương tính có chứng minh không thể đặt hết trên sàn, để thử native solver thật. Bố trí viết tay chỉ là witness, không là solver output.
5. **Cụ thể F10:** tách nguồn input và output, run/goal/checks/currentness; TIMEOUT có incumbent đạt của chính run vẫn được giữ và giải thích rõ.
6. **Thu gọn cách bàn giao:** nhãn mẫu gửi local, không xin lại quyền đã có, không đọc archive đệ quy mặc định, chọn workload/máy phù hợp. M1 giữ JSON + CSV hoặc XLSX.
7. **Gom bằng chứng:** file 05 có phản hồi F01–F10; báo cáo audit gốc và ZIP v4.3 giữ nguyên trong archive; report template thêm các case runtime phải ghi.

### Tương thích

- Core schema vẫn `0.2.0`; hash contract vẫn `v42-canonical-json-1`; ba mode và quy tắc phần dư sau tolerance giữ nguyên.
- Bốn schema JSON và 13 core JSON/catalog/CSV từ v4.2 giữ nguyên byte. Hợp đồng UpdateProposal là contract service, không thêm field lạ vào Job/Run/Plan/Replay.
- `computed_checks()` trong reference QA trả status strings thay bool; các caller của gói được cập nhật. Không gọi `all()` trên chuỗi trạng thái để quyết định Plan.
- V4.1/v4.2/v4.3 và audit nguồn được lưu nguyên byte. `qa/QA_REPORT.md` chỉ ghi kiểm tra thực sự đã chạy ở bản này; không thừa kế runtime PASS từ phiên bản trước.

---

# Changelog — v4.3, 18-11-2026

## v4.3 — Tích hợp sáu đề xuất và đính chính tolerance

Người dùng đồng ý bổ sung đầy đủ các đề xuất độc lập để giao local. Trước đó người dùng nhắc lại rằng đã có ba kịch bản kích thước; v4.3 ghi nhận chính xác: Nominal/Measured/Conservative vẫn là ba mode, phần dư là kết quả sau cấu hình tolerance, không phải dự phòng mới.

1. **M1 có output chạy thật:** ưu tiên một luồng xuyên suốt trên môi trường đích; thêm bốn schema tham chiếu, test vectors dùng chung và kiểm tra cấu trúc có ca âm. Runtime validator và viewer vẫn cần local làm/thử.
2. **Số đo có phương pháp:** thêm hướng dẫn trạng thái carton/cách đo/mẫu gốc/quy tắc tổng hợp; max quan sát không chứng minh toàn lô. Dữ liệu/profile/source giữ revision.
3. **Dư sau tolerance:** phân rã body/reserve/gap/wall clearance; có ví dụ 20 mm, gap lẻ và ba mode. Không thêm mode thứ tư hoặc engine sensitivity bắt buộc; không gán row margin thành dư của toàn container.
4. **Kết quả dễ hiểu:** tóm tắt bốn câu hỏi, diagnostic có phạm vi/bằng chứng/hành động; tách precheck proof, candidate failure, budget, unsupported và unknown.
5. **Pilot kiểm chứng riêng:** tách ca hiệu chỉnh và ca chưa dùng để chỉnh; chốt revision/tiêu chí trước khi kiểm chứng; ghi công sửa và thời gian cả tác vụ.
6. **Sheet review:** quy định sheet XLSX theo nhóm/UID/Plan, phản hồi hiện trường và khớp số lượng; không gọi presentation order là trình tự đóng đã chứng minh.

### Tương thích và lịch sử

- Core schema 0.2.0 và hash contract v42-canonical-json-1 giữ nguyên; Core JSON fixtures, catalog và CSV của v4.2 được giữ nguyên byte. Các vectors mới là support artifacts.
- Các biểu mẫu là bản trống trong Markdown/JSON; chúng không thể được nạp như Job hợp lệ khi chưa có dữ liệu.
- Các đề xuất được tích hợp vào baseline/handoff/acceptance/UX; file 06/07 cung cấp chi tiết thực thi, không là các phạm vi song song.
- Toàn bộ 19 tệp nguồn v4.1 giữ nguyên ở archive/v4_1. ZIP v4.2 đã giao giữ nguyên ở archive/v4_2 với SHA-256 fc4ed8da58a06f74c9c6e7b3e6df1e30a3483dd2927df380fe6e85b093df8abf.
- QA của bản mới kiểm schema/vectors/examples/biểu mẫu/lịch sử/manifest. Chưa chạy solver, Windows app, UI animation hoặc physical pilot.

Tại thời điểm phát hành v4.3, bộ hợp đồng v4.3 thay phần lịch sử v4.2 dưới đây. Phiên bản hiện hành của gói được nêu ở đầu changelog và README.

---

# Changelog — v4.2, 18-11-2026

## Từ gói nghiên cứu v4.1 sang gói bàn giao local v4.2

Người dùng yêu cầu tạo bản mới sau đánh giá độc lập. Bản này giữ lịch sử nguyên vẹn, thay các tài liệu đang áp dụng bằng một bộ hợp nhất có thứ tự đọc rõ, và chuyển finding thành quy tắc/case kiểm chứng.

### Thay đổi chức năng/hợp đồng

1. Tách body size, physical bulge, virtual reserve và clearance. Chốt ba mode, offset, anchor và support.
2. Thêm GOAL01 và ví dụ thiếu required nhưng inventory đầy đủ; không dùng validation hình học thay kết quả nghiệp vụ.
3. Nêu đúng SEARCH/CHECK/REPAIR của engine, hướng thử copies_min và final output sau repair.
4. Chốt cargo type theo lô/đặc tính; không gộp chỉ bằng SKU.
5. Chốt signed orientation, mm→scene, currentness và hash của từng snapshot; compare có thể khác hash.
6. Giữ moving-cargo MVP, làm rõ route status và fallback chỉ từng kiện; AI adapter vẫn optional.
7. Tách probe giới hạn khỏi nghiệm thu đầy đủ; thêm đối chiếu dự báo/thực địa.
8. Thêm ví dụ tổng hợp và QA tự chạy offline; không chứa app, solver binary hoặc kết quả vận hành giả.

## Bảng chuyển tài liệu

| V4.1 | Nơi áp dụng hiện tại trong v4.2 |
|---|---|
| README + 05 Product Intent | README + 00_CURRENT_MVP_BASELINE |
| 02 Technical + 06 Practical + 15 Draft JSON | 01_TECHNICAL_CONTRACT + examples |
| 03 Acceptance + 14 Pilot | 02_ACCEPTANCE_AND_PILOT |
| 04 Local Handoff + 08 Roadmap | 03_LOCAL_AGENT_HANDOFF + phần quyền/phạm vi trong 00 |
| 07 UX + 16 AI + 17 Simulation | 04_AI_AND_3D_CONTRACT + 00 + các ca nghiệm thu trong 02 |
| 12 Independent Review + 13 Delta | 05_AUDIT_RESOLUTION_AND_SOURCES, với ma trận finding của vòng mới |
| 01 Research + 09 Traceability + 10/11 Historical brief | Giữ nguyên trong archive/v4_1; nguồn liên quan được nối lại trong 05 |
| PACKAGE_MANIFEST.json cũ | Giữ trong archive/v4_1; manifest gốc mới quản lý toàn bộ v4.2 |

Tất cả **19 tệp gốc** vẫn có trong `archive/v4_1`, kể cả những tệp đã có nội dung thay thế ở bộ hiện hành. Không thay đổi byte để làm bản lịch sử có vẻ đã tuân thủ quyết định mới.

## Không có thay đổi giả định về thẩm quyền hoặc bằng chứng

- Việc người dùng yêu cầu sửa hồ sơ được ghi nhận; không gán thành đã phê duyệt sản phẩm vận hành.
- Không sửa repository/workspace của local hoặc canonical CVF trong quá trình tạo ZIP.
- Không tự chọn container/lô hàng thật khi chưa có dữ liệu.
- Không báo đã chạy solver, animation UI, Windows installer hoặc ca đóng hàng.
- Những pending về runtime đã được thu hẹp thành phép thử cụ thể; không được đóng bằng nhãn “đã audit”.

# Ma trận đối chiếu A01–A21 — bằng chứng hữu hạn

Nguồn: `reference/handoff-v4.3.1/02_ACCEPTANCE_AND_PILOT.md` §3. Trạng thái theo từng nhánh được nêu; PASS hữu hạn không khẳng định toàn bộ hợp đồng, `PARTIAL`/`NOT_RUN` không được quy đổi thành PASS. Đây là kiểm thử nội bộ trên một máy Windows x64, dữ liệu synthetic. Kết quả M3 hay máy thứ hai chưa có.

| Tiêu chí | Trạng thái | Phạm vi/bằng chứng và nhánh còn mở |
| --- | --- | --- |
| A01 | PARTIAL | Nhập CSV/XLSX và unit check finite: `../cargo-csv/independent-review.md`, `../cargo-xlsx/independent-review.md`; không khẳng định mọi vector schema. |
| A02 | PARTIAL | Kiểm độc lập geometry/candidate trong `../editable-cargo/independent-review.md`, `../single-container-partial/independent-review.md`; không khẳng định forbidden zones. |
| A03 | PARTIAL | Ba mode/body trong `../dimension-profile/independent-review.md`; nhập reserve riêng chưa hỗ trợ. |
| A04 | PARTIAL | Case support và stacked native `../m1-native-probe.md`, `../editable-cargo/independent-review.md`; không suy mọi policy. |
| A05 | PARTIAL | Unknown/zero/known stack finite `../editable-cargo/independent-review.md`; không giả định sức chịu nén thực. |
| A06 | PARTIAL | XYZ và lot finite `../editable-cargo/independent-review.md`; signed non-XYZ rotation ngoài phạm vi. |
| A07 | PARTIAL | All-fit và all-optional partial `../single-container-partial/independent-review.md`; mixed required/optional chưa hỗ trợ, successor dự thảo. |
| A08 | PARTIAL | Validate final candidate và bảo lưu repair `../editable-cargo/independent-review.md`; native post-repair scenario riêng không khẳng định. |
| A09 | PARTIAL | Native Windows finite `../m1-native-probe.md`, `../editable-cargo/independent-review.md`; mixed required runtime chưa xác minh. |
| A10 | PASS (finite) | Timeout thật, cancel và candidate theo run `../cancel-timeout/independent-review.md`; không chứng minh mọi chế độ. |
| A11 | PARTIAL | Same-machine immutable/reopen `../dimension-profile/independent-review.md`; không nhận là portable JSON tự đủ. |
| A12 | PARTIAL | Viewer control và replay finite `../m1-integration/independent-review.md`; full non-XYZ fixture chưa chứng minh. |
| A13 | PASS (fallback) | Presentation order/đường đi chưa xác minh hiển thị; route-check thực N/A, `../m1-integration/independent-review.md`. |
| A14 | PARTIAL | Full/partial/live XLSX, JSON/CSV `results.json` và `check_flow.py`; import/open có giới hạn same-installation, không tuyên bố mọi trường/case. |
| A15 | PARTIAL | Extract cùng host và PATH giới hạn `../windows-offline/representative-results.json`; máy khác, Windows Sandbox và OS-wide ngắt mạng NOT_RUN. |
| A16 | PARTIAL | Workload synthetic 5 SKU/10 kiện, thời gian quan sát `../windows-offline/representative-results.json`; người dùng thực/máy đích, memory và field pilot NOT_RUN. |
| A17 | NOT_RUN | Chọn từ observations và selection record chưa hỗ trợ; khai báo profile khác với đo thực. Draft successor `../../work_orders/a17-a21-successor-draft.md`. |
| A18 | NOT_RUN | Hiệu chỉnh và ca giữ riêng là pilot thực sau này; chưa có quan sát thực. |
| A19 | PARTIAL | Workbook gắn source và UID, feedback trống `results.json`; review thực địa NOT_RUN. |
| A20 | PARTIAL | Parser/import giới hạn và formula-like text export `../cargo-xlsx/independent-review.md`, `results.json`; Microsoft Office Excel 16.0.20326.20440 đã mở XLSX và lưu lại feedback trên bản sao (`check_excel.ps1`, `excel-roundtrip.json`); nhánh mở CSV theo ứng dụng vẫn có giới hạn. |
| A21 | PARTIAL | Staged import + per-tab generation tests `../cargo-csv/independent-review.md`; chưa có CAS tuple shared cho active Job; successor dự thảo. |

Đây là bản kiểm tra ban đầu để reviewer đối chiếu; gói có thể cần dựng lại sau successor và phải ràng buộc hash artifact cuối. Không gọi các nhánh còn mở là hoàn thành M2 toàn diện.

Bổ sung nguồn độc lập: `python -B reference/handoff-v4.3.1/qa/run_all.py` exit 0 theo kết quả team. Đây là kiểm thử fixture của bộ tham chiếu cho các nhánh liên quan A01–A12, không phải bằng chứng ứng dụng/native tự động thỏa từng nhánh.

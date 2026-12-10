# 05 — Product Intent & Requirements Baseline
**AI Container Packing MVP | 2026-11-17 | PROPOSAL — chưa phê duyệt BUILD**

## 1. Tại sao làm sản phẩm này? (USER-ORIGIN, khôi phục từ trao đổi)
Người dùng có trải nghiệm thực tế về Merch/đóng container: tính trên Excel hoặc CBM lý thuyết có thể cho kết quả **xếp vừa**, nhưng khi đóng thực địa carton phồng, lún hoặc xê dịch khiến hàng không vào được. Trường hợp điển hình: carton phồng khoảng **1 cm mỗi bên**, sai số cộng dồn trên nhiều thùng dẫn đến phải bỏ lại hàng hoặc chuyển LCL. Đây không phải bài toán chỉ tối đa hóa thể tích; mục tiêu là **đưa ra phương án có thể tin cậy để chuẩn bị đóng hàng**, với cảnh báo minh bạch.

### Nguyên tắc sản phẩm từ người dùng
- **Practical feasibility và an toàn trước fill rate**. 85% dung tích là kết quả thực tế tốt; 90% rất xuất sắc/tham vọng; 98% được người dùng đánh giá là bất khả thi trong kinh nghiệm vận hành của mình. **Không dùng các mức này như định luật vật lý hay điều kiện PASS/FAIL cố định**.
- Phần mềm phải phân biệt **kết quả trên máy** với **khả năng đóng hàng tại hiện trường**, không biến kết quả toán học thành cam kết xếp được.
- Công cụ được phát triển **trong CVF Workspace**, tuân thủ **INTAKE → DESIGN → SPEC → WORK ORDER → BUILD → REVIEW → FREEZE**.
- **Web Researcher** phụ trách nghiên cứu nguồn ngoài, đề xuất khung ban đầu và phản biện; **Local Agent** phụ trách lập kế hoạch chi tiết, implementation, testing và evidence sau khi có quyền phù hợp. Người dùng là người phê duyệt cuối.

## 2. User intent so với đề xuất Researcher
| Nội dung | Nguồn gốc | Mức xác nhận |
|---|---|---|
| Tối ưu đóng carton vào container, coi trọng tính khả thi thực địa | Người dùng | USER-INTENT |
| Carton phồng ~10 mm mỗi bên; sai số cộng dồn | Người dùng | USER-EXPERIENCE |
| 85% tốt; 90% xuất sắc; 98% không thực tế trong trải nghiệm | Người dùng | USER-HEURISTIC, không phải hard gate |
| CVF Workspace và 7 phases; Web Researcher/Local Agent phân vai | Người dùng | USER-CONSTRAINT |
| Các preset 20DC/40DC/40HC/45HC/reefer | Tổng hợp yêu cầu và mở rộng nghiên cứu | PROPOSED SCOPE — kiểm tra loại cont cần ưu tiên |
| Independent Validator, UID integrity, constraint coverage | Researcher đề xuất | PROPOSAL |
| Python official PackingSolver + 3D UI | Researcher đề xuất | PROPOSAL, chưa chọn cuối |
| Local-first Windows offline, một container/lần | Khung MVP nghiên cứu đã thống nhất để xem xét | PROPOSED BASELINE |
| 3-panel UX, CSV/XLSX/JSON | Đề xuất thiết kế từ research | PROPOSAL |

**Lưu ý truy xuất:** Không có bản transcript nguyên văn toàn bộ đoạn mở đầu trong tập tài liệu đang truy cập. Các dòng USER-INTENT ở đây dựa trên ngữ cảnh hội thoại khôi phục được; không gán các lựa chọn kỹ thuật của assistant thành quyết định của user.

## 3. User jobs / acceptance theo ngôn ngữ vận hành
1. Nhập nhanh danh sách SKU: dài/rộng/cao, số lượng, kg, cho phép xoay, đặc tính xếp chồng.
2. Chọn loại container hoặc nhập thông số đo thực tế của thiết bị; nhìn thấy nguồn và mức tin cậy.
3. Chọn **Nominal / Measured / Conservative** và thiết lập bulging/clearance có đơn vị rõ ràng.
4. Tính phương án xếp; xem 3D, danh sách kiện được xếp/không xếp, mức sử dụng thể tích/trọng lượng.
5. Biết chính xác **điều gì đã được kiểm tra**, điều gì chưa, vì sao một số kiện chưa được xếp.
6. Xuất kết quả để phối hợp chuẩn bị đóng hàng; không diễn giải hình ảnh 3D thành chứng nhận khả thi/an toàn.

## 4. MVP boundary / non-goals
**MVP Pilot đề xuất (định hướng đã được người dùng đồng ý 2026-11-18; chưa khóa SPEC):** một **Dry container** có thông số nguồn/override; cartons chữ nhật (ưu tiên mixed SKU); single-container job; measurement profile theo SKU/lot, nominal/measured/conservative; required/optional cargo và 2 mục tiêu `CAN_ALL_FIT` / `BEST_FEASIBLE_PARTIAL`; input manual/CSV/XLSX; solver timeout; independent validator; 3D cơ bản; compare two runs nếu UI/probe xác nhận khả thi; export JSON/CSV/XLSX; local Windows offline.
**MVP+ có điều kiện:** PDF, Play/Step mô phỏng phục vụ đào tạo, thêm Dry presets, nâng cấp UX.
**Post-MVP:** Reefer có vùng cấm/airflow đã kiểm chứng, certified loading path, manual 3D edit, pallet phức tạp, multi-container và tích hợp WMS/TOS/BI.
**Chưa làm:** OCR/camera; multi-container fleet; ML training; cloud accounts; robot loading; physics/deformation simulation; lashing/sea-transport certification; điều phối agent trong app.
**Không giả định:** 98% là giới hạn toán học; có thể xếp được qua cửa chỉ vì nằm vừa trong lòng cont; khả năng xếp 3D đồng nghĩa với phương án đóng hàng có thứ tự khả thi.

## 5. Các câu hỏi cần người dùng xác nhận trước SPEC lock
- Loại container và nhóm hàng nào dùng làm **pilot** đầu tiên?
- Carton có dữ liệu đo kích thước thực tế, hay phải dùng bulging mặc định?
- Có yêu cầu **manual drag/edit** ở MVP hay chỉ xem 3D và thử lại?
- Báo cáo ưu tiên phục vụ Merch/planning hay đội hiện trường đóng hàng?
- Cần phân biệt gross/net cargo weight và tare/payload đến mức nào?

Không tự trả lời các câu hỏi trên bằng suy đoán.

## 6. Mục đích bổ sung từ bản brief ban đầu (historical input, chưa bắt buộc)
- **Giảm thời gian lập kế hoạch:** đo cả thời gian nhập liệu, xử lý cảnh báo, chọn phương án và xuất báo cáo; không nhầm với thời gian solver đơn thuần.
- **3D để giải thích/đào tạo:** người dùng có thể xem một phương án từng bước và hiểu ràng buộc; không coi replay 3D là loading sequence đã kiểm chứng.
- **Tính sẵn sàng trao đổi dữ liệu:** giữ output JSON có schema rõ để có thể kết nối WMS/TOS/BI trong tương lai; chưa cần tích hợp live ở MVP.

**Nguồn và thẩm quyền:** những ý này xuất phát từ **bản mô tả dự án ban đầu do người dùng gửi lại để tham khảo**, không phải yêu cầu mới được người dùng phê duyệt. Xem `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md` để biết các mục được KEEP/ADAPT/DEFER và các chỉ tiêu không sử dụng như hard gates.

## 7. Business problem refinement — 2026-11-18
- **Yêu cầu nghiệp vụ mục tiêu:** không tối ưu fill rate bằng cách tự động bỏ kiện bắt buộc; phân biệt *không tìm thấy trong thời gian cho phép* với *đã chứng minh vô nghiệm*.
- **Giá trị cần chứng minh:** giảm thời gian từ import đến bản kế hoạch có thể review/export, đồng thời tăng tính giải thích được và giảm việc chỉnh sai.
- **Không ngụ ý user đã chốt** loại Dry cụ thể, tập hàng pilot, dữ liệu đo, thresholds hay giao diện. Cần xác minh trước SPEC lock (G0).

## Confirmed additional intent (2026-11-18)

- The user wants **optional, future-ready AI/agent integration designed from the beginning**, not compulsory AI model operation or a new orchestrator. AI agents may eventually perform much of the work after the human enters/adjusts a parameter table.
- The **MVP itself must offer genuine data-driven dynamic demonstration** of cargo moving into the computed layout; a decorative prerecorded animation or unrelated camera motion does not satisfy the product goal.
- Requirement boundaries: agent API/provider are optional; real cargo-linked Play/Step is core MVP. Data-driven motion does not by itself prove safe/physically executable loading.
- Reconciled details and tests: files 16/17. These are user intent for DESIGN, not permission to BUILD.

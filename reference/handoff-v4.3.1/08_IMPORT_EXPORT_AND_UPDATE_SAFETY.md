# 08 — Nhập, xuất và cập nhật dữ liệu

**Phiên bản:** v4.3.1 · **Ngày:** 19-11-2026. Bổ sung F04/F05 của vòng phản biện v4.3. Áp dụng cho GUI, import và lời gọi service; không phụ thuộc việc có AI. Đây là yêu cầu triển khai/nghiệm thu, **chưa phải bằng chứng ứng dụng đã vượt kiểm thử bảo mật**.

Hợp đồng ghi Job nằm ở [04 §2.2](04_AI_AND_3D_CONTRACT.md). Dữ liệu/hashes theo [01](01_TECHNICAL_CONTRACT.md); nghiệm thu theo A20/A21 trong [02](02_ACCEPTANCE_AND_PILOT.md). Các quyết định dưới đây giữ ứng dụng local đơn giản: một đường ghi được bảo vệ và các giới hạn nhập liệu hữu hạn; không yêu cầu DB hoặc hệ thống phân quyền mới.

## 1. Một lần import chỉ đổi Job khi toàn bộ dữ liệu đạt

Luồng đề xuất: đọc với giới hạn tài nguyên → parse vào dữ liệu tạm → chuẩn hóa và kiểm schema/nghiệp vụ → hiển thị lỗi/diff cần thiết → commit qua InputService theo quyền phiên hiện có. Không ghi từng dòng trực tiếp vào active Job rồi mới phát hiện lỗi ở cuối file.

- Lỗi đọc, parse, schema, giới hạn tài nguyên hoặc conflict phải giữ nguyên active Job, revision/hash và các snapshot đã lưu. Dọn dữ liệu tạm trong phạm vi thao tác đó.
- Nhận đúng các định dạng sản phẩm hỗ trợ. Với MVP là JSON, CSV và XLSX; file hỏng, định dạng khác hoặc file có mật khẩu chưa hỗ trợ phải báo lỗi có ý nghĩa, không đổi đuôi rồi thử chạy.
- Với XLSX, đọc giá trị dữ liệu theo policy. Đề xuất MVP: ô có công thức trong vùng nhập nghiệp vụ bị từ chối với sheet/hàng/cột; không thực thi hoặc âm thầm dùng cached result làm số đo/khối lượng. Người dùng có thể cung cấp bản values-only. Chuỗi literal bắt đầu bằng dấu `=` vẫn được nhận ở trường văn bản nếu ô thực sự là text.
- Không chạy macro, mở external link hay tải dữ liệu liên kết trong lúc import. Không nhận XLSM thành XLSX một cách ngầm định. Đây là giới hạn đường nhập của ứng dụng, không phải yêu cầu viết một Excel engine.
- JSON từ file phải từ chối duplicate keys, số không hữu hạn và version chưa hỗ trợ; hash được tính lại từ nội dung đã chuẩn hóa, không tin trường hash do file tự khai. Không tự chuẩn hóa Unicode khác với hợp đồng hash.

## 2. Giới hạn nhập liệu được chốt cùng implementation

Local chọn các giá trị hữu hạn phù hợp máy/pilot rồi ghi vào báo cáo kiểm chứng; không cần hỏi người dùng chọn từng con số kỹ thuật. Các giới hạn này khác budget tìm kiếm của solver.

| Giới hạn phải có | Cách kiểm |
|---|---|
| Kích thước file đầu vào | Kiểm trước đọc toàn bộ; từ chối rõ khi vượt |
| Tổng bytes sau giải nén XLSX và số thành phần archive | Không chỉ dựa vào kích thước file nén; dừng đọc nếu tổng thực vượt budget |
| Số sheet được đọc, hàng/cột dữ liệu, độ dài một ô | Áp dụng trong khi parse; không tin worksheet dimensions để cấp phát vô hạn |
| Thời gian parse và mức tài nguyên được bảo vệ | Có cơ chế dừng/cancel ở implementation phù hợp; log loại giới hạn đã chạm |
| Khối dữ liệu chuẩn sau parse | Kiểm số cargo types/UID và kích thước kết quả trước commit |

Đối với mỗi giới hạn được chọn, kiểm một ca trong mức cho phép và một ca vượt mức. Ca sát giới hạn dùng khi có nguy cơ off-by-one cụ thể. Test dùng fixture nhỏ hoặc budget nhỏ để tái hiện việc từ chối; không cần tạo archive gây cạn bộ nhớ thật.

Nếu chọn openpyxl, rà soát phần Security của đúng bản sử dụng và cấu hình bảo vệ XML phù hợp; tài liệu chính thức cảnh báo mặc định không bảo vệ một số kiểu XML expansion. Chỉ thêm dependency không thay việc thử đường parse và giới hạn tài nguyên. [S10]

Python cũng nêu tài nguyên giải nén là một nguồn lỗi/rủi ro khi xử lý ZIP; vì thế giới hạn bytes nén không thay giới hạn dữ liệu sau giải nén. [S12]

## 3. Văn bản được xuất dưới dạng dữ liệu

SKU, lot, UID, tên hàng, ghi chú và feedback là dữ liệu văn bản. Giá trị của chúng không được dùng như lệnh shell, đoạn code, địa chỉ cần tự mở hoặc đường dẫn cần ghi. Tên file xuất dùng đường dẫn người dùng chọn và tên do ứng dụng kiểm soát; văn bản trong cargo không quyết định thư mục đích. UI escape theo cơ chế text của framework, không render HTML trực tiếp từ ô dữ liệu.

### XLSX

Ghi trường văn bản bằng kiểu ô text rõ ràng; không để writer tự suy ra formula/hyperlink từ chuỗi. Ví dụ XlsxWriter có `write_string()` và các tùy chọn chuyển chuỗi thành formula/URL; local chọn API tương ứng của thư viện thực dùng. Không bắt đổi thư viện chỉ để khớp ví dụ này. [S11]

Các cột số được xác thực theo schema trước khi ghi. Không biến mọi giá trị số âm hợp lệ trong một định dạng báo cáo thành lỗi formula; phải phân biệt trường số và trường text. Công thức tổng do ứng dụng tự tạo, nếu có, chỉ tham chiếu vùng dữ liệu kiểm soát; không ghép text người dùng vào biểu thức.

### CSV

CSV có rủi ro formula injection khi mở bằng phần mềm bảng tính. Bọc dấu nháy kép không tự bảo đảm text luôn là literal; hành vi save/reopen và phần mềm đích ảnh hưởng kết quả. Không có một biện pháp sanitization CSV bảo đảm cho mọi consumer. [S09]

Vì vậy local phải ghi rõ profile CSV được hỗ trợ: encoding, delimiter, quoting, xử lý text nguy cơ và ứng dụng/phiên bản bảng tính đã thử. Dùng XLSX text cells để review khi cần giữ nguyên văn bản và kiểu ô. Job/JSON chuẩn luôn giữ giá trị gốc.

Nếu CSV cần thêm ký tự bảo vệ, ghi rõ đó là **biểu diễn xuất**, không sửa dữ liệu nguồn. Không tự bỏ dấu nháy/tab đầu chuỗi khi nhập một CSV bất kỳ. Muốn hỗ trợ round-trip CSV được bảo vệ, phải có quy tắc encoding/version nhận diện được và thử cả giá trị vốn bắt đầu bằng ký tự bảo vệ; không hứa phục hồi chính xác từ một heuristic mơ hồ. Nếu chỉ hỗ trợ CSV để xem/trao đổi có giới hạn, ghi giới hạn đó và dùng JSON cho round-trip chính xác.

Parity ở A14 so giá trị nghiệp vụ theo encoding đã công bố; UID, số lượng, vị trí, orientation và provenance không được đổi. Biểu diễn text bảo vệ phải có cách đối chiếu về giá trị gốc trong Job/JSON, không được coi phần prefix thêm là SKU/lô mới mà không thông báo.

## 4. Bộ thử tối thiểu cho A20

| Nhóm | Dữ liệu vô hại dùng để thử | Kỳ vọng |
|---|---|---|
| Text giống công thức | `=1+2`, `+1+2`, `-1+2`, `@SUM(1,2)` ở trường text | XLSX là text; CSV đáp ứng profile đã công bố; không tự tính |
| Phân tách và ký tự điều khiển | Dấu phẩy/chấm phẩy, nháy kép, tab/CR/LF, khoảng trắng đầu chuỗi; ký tự full-width nếu thuộc locale hỗ trợ | Không tạo ô ngoài ý muốn; policy nhất quán và không âm thầm mất raw text |
| Giá trị dễ bị tự đổi kiểu | UID có số 0 đầu, số dài, ký tự tiếng Việt, text vốn có dấu nháy/tab đầu | Giữ identity; không mất precision hoặc strip prefix tùy tiện |
| URL/path dạng literal | Một chuỗi URL/đường dẫn giả trong notes | Không tự truy cập mạng hoặc dùng làm đường dẫn xuất |
| Input công thức thật | Ô công thức trong vùng nhập XLSX, kể cả có cached value | Từ chối theo policy values-only, báo đúng ô; active Job không đổi |
| File lỗi/vượt giới hạn | CSV sai cấu trúc, XLSX hỏng, JSON duplicate keys; vượt một budget đã chọn | Lỗi có căn cứ; không treo vô hạn và không commit dữ liệu dở |
| Mở lại file | Mở file bằng ứng dụng đích; nếu workflow cho phép sửa/lưu/mở lại thì thử vòng đó | Ghi app/version và bước đã thử; không suy từ parser Python thành spreadsheet PASS |

Các chuỗi trên dùng để kiểm cách xử lý dữ liệu, không cần payload gọi mạng/chạy lệnh. Kiểm đường exporter/importer thật khi chức năng đã tồn tại; việc đọc bảng yêu cầu này không là test PASS. Các biến thể formula/separator/control character cần chú ý được mô tả trong OWASP/CWE. [S09, S13]

## 5. Ghi dữ liệu và import snapshot không làm mất sửa đổi

Mọi UpdateProposal mang expected Job ID, revision và hash. InputService kiểm tuple đó và áp patch/tăng revision/tính hash/commit trong cùng thao tác được bảo vệ. Một lock hoặc single-writer queue có thể đáp ứng bản local; không cần một dịch vụ phân tán. Kiểm hash ở ngoài lock rồi ghi sau vẫn có race. Quy tắc chuẩn ở [04 §2.2](04_AI_AND_3D_CONTRACT.md).

| Tình huống | Xử lý |
|---|---|
| Proposal dựa trên snapshot cũ | Conflict có current identity; giữ active Job |
| Hai lời gọi cùng expected tuple | Tối đa một commit; lời gọi còn lại conflict, không tự áp lên revision khác |
| Import cùng ID/revision và cùng hash đã kiểm lại | Có thể reuse/no-op với snapshot đang lưu; không giả là một chỉnh sửa mới hoặc ghi đè metadata lịch sử |
| Import cùng ID/revision nhưng khác hash đã kiểm lại | Conflict hoặc tạo Job mới theo thao tác rõ; không ghi đè âm thầm |
| Import lịch sử có revision cũ | Có thể mở như snapshot lưu; không ghi đè bản mới hơn. Muốn dùng làm nền sửa thì branch Job mới hoặc thao tác khôi phục tạo revision mới có nguồn rõ |
| Patch/validation/write lỗi | Không công bố revision thành công; active Job trước đó còn nguyên |

A21 phải chạy trên implementation ghi thực. Không dùng một hàm mock luôn trả conflict làm bằng chứng chống lost update. Hash xác định nội dung nền; tính nguyên tử bảo vệ thứ tự ghi — hai phần bổ sung cho nhau.

`job_hash` không bao gồm một số metadata đã nêu trong `01` như timestamps. Vì vậy cùng tuple không phải khẳng định mọi byte trong hai file giống nhau; duplicate import không được lợi dụng metadata ngoài hash để sửa snapshot đã lưu.

## 6. Nguồn và giới hạn

Các quy tắc MVP cụ thể ở trên là quyết định thiết kế của gói. Nguồn dưới đây giải thích cơ chế/rủi ro; không xác nhận ứng dụng chưa xây đã an toàn. Đối chiếu ngày 19-11-2026; local pin dependency thực dùng.

- **S09:** [OWASP — CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection).
- **S10:** [openpyxl — Security](https://openpyxl.readthedocs.io/en/stable/#security).
- **S11:** [XlsxWriter — Worksheet write / write_string](https://xlsxwriter.readthedocs.io/worksheet.html#worksheet-write-string).
- **S12:** [Python — ZIP decompression pitfalls](https://docs.python.org/3/library/zipfile.html#decompression-pitfalls).
- **S13:** [MITRE CWE-1236 — Formula elements in CSV](https://cwe.mitre.org/data/definitions/1236.html).

Không mở thêm vòng pentest/framework trước M1. Làm các bảo vệ và ca thử tương ứng khi xây đường nhập/xuất/ghi; chỉ tuyên bố đã kiểm những nhánh có bằng chứng thật.

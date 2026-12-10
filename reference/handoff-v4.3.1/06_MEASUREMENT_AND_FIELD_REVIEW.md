# 06 — Đo theo lô, chọn profile và review hiện trường

**Phiên bản:** v4.3.1 — 19-11-2026. **Mục đích:** biến quy tắc kích thước và pilot sẵn có thành thao tác dễ thực hiện, có thể đối chiếu lại. Đây là hướng dẫn và mẫu trống; chưa có số đo hay kết quả đóng hàng thật trong gói.

Đọc cùng [01 — Hợp đồng kỹ thuật](01_TECHNICAL_CONTRACT.md), [02 — Nghiệm thu/pilot](02_ACCEPTANCE_AND_PILOT.md), [04 — AI/3D](04_AI_AND_3D_CONTRACT.md) và [07 — Trình bày kết quả/khoảng dư](07_RESULT_PRESENTATION_AND_MARGIN.md).

## 1. Phạm vi gọn và thời điểm áp dụng

Giai đoạn thử kỹ thuật vẫn dùng fixture synthetic để kiểm solver, validator, transforms và chuyển động. Không đợi đủ carton thật, số liệu đo, sheet review hay ca kiểm chứng hiện trường mới được làm thử.

Khi có lô hàng thật, dùng bốn hồ sơ ngắn: **số đo gốc → lựa chọn profile → pilot case → báo cáo local**. Mẫu ở [templates/README.md](templates/README.md); có thể lưu chúng trong thư mục evidence hiện có. Không cần database, hệ thống quản lý chất lượng mới, ứng dụng nhập số đo riêng hay một gate phê duyệt cho mỗi observation.

Core Job/Run/Plan/Replay giữ `schema_version='0.2.0'`, hash contract giữ `v42-canonical-json-1`. Hồ sơ đo/review là **companion artifacts**, không phải payload Job có thể gửi thẳng cho solver. ID/revision/hash hỗ trợ truy xuất do local/app quản lý; người dùng không phải gõ các giá trị đó để đo carton hoặc review phương án.

## 2. Ghi số đo gốc trước khi chọn profile

### 2.1 Cần ghi gì?

| Nội dung | Cách ghi tối thiểu |
|---|---|
| Nhận diện | SKU, lô, quy cách đóng/gói; `sample_id` nội bộ ổn định cho từng carton vật lý và `sample_label` dễ đọc để tìm lại mẫu |
| Trạng thái carton | Có hàng hay rỗng, đã đóng nắp/niêm kín chưa, đang đứng riêng hay đã chịu chồng; tình trạng bất thường quan sát được |
| Hệ trục | Cách nhận biết L/W/H theo carton gốc; ảnh/phác thảo nhãn hướng nếu dễ nhầm |
| Phương pháp | Đo kích thước ngoài theo trục nào, tại vị trí nào, dụng cụ và độ chia ghi được; có ép/giữ thùng làm đổi hình hay không |
| Quan sát | Từng bộ L/W/H và đơn vị gốc; ngày/giờ, người đo, ghi chú và nguồn ảnh/file nếu có |
| Chọn mẫu | Mẫu nào được lấy, theo cách nào, mẫu nào không đo được; không ghi số mẫu dự định thành số mẫu đã đo |

Đề xuất khởi đầu cho carton phục vụ đóng hàng: đo **sau khi đã chứa đúng hàng, đóng nắp như lúc xuất**, ở trạng thái chưa bị người đo ép nhỏ; đo kích thước ngoài theo ba trục, bao gồm phần phồng nhìn thấy. Đây là cách đo pilot được đề xuất, không tự nhận là tiêu chuẩn chứng nhận. Nếu hiện trường dùng trạng thái khác, ghi rõ và chỉ so sánh những quan sát tương thích.

Không yêu cầu người dùng đo đủ sáu mặt để nhập một bộ L/W/H. Sáu mặt của bulge/reserve là tham số mô hình riêng. Chênh lệch tổng chiều rộng không chứng minh phồng chia đều hai bên; không tự gắn một giả định phân bố thành số đo thực.

`sample_id` do local/app quản lý, giữ nguyên khi đo lại cùng carton; mỗi lần đo có `observation_id` riêng. Nhãn nhìn thấy là `sample_label`, người dùng không phải nhập hash/ID nội bộ. Khi gộp nhiều nguồn, giữ nhận diện mẫu ổn định và tránh va chạm ID; nếu chưa rõ hai quan sát có thuộc cùng carton hay không, phải làm rõ trước khi công bố số mẫu khác nhau.

### 2.2 Giữ quan sát gốc, xử lý lỗi công khai

- Giữ số và đơn vị đã quan sát; chuẩn hóa sang mm bằng quy tắc công khai trước khi tạo profile. Không cắt phần lẻ làm kiện nhỏ đi. Nếu canonical yêu cầu integer mm, ghi cách chuyển/làm tròn đã chọn.
- Không lấp giá trị thiếu bằng 0 hoặc bằng nominal. Dòng thiếu/không hợp lệ phải được đo bổ sung hoặc loại khỏi tập chọn có lý do; không âm thầm biến mất.
- Không tự loại “outlier” chỉ vì nó làm phương án xếp khó hơn. Có thể tách kiện bất thường thành nhóm riêng hoặc ghi lý do loại có bằng chứng.
- Không trộn hai lô, hai quy cách đóng hoặc hai trạng thái đo khác nhau trong một profile mà không khai báo và xem xét tính tương thích.
- Ngày giờ máy đọc dùng ISO-8601 có múi giờ; dữ liệu đưa vào trường canonical `measured_at` chuẩn hóa UTC. Giao diện/báo cáo cho người dùng hiển thị ngày theo **dd-mm-yyyy**, kèm giờ/múi giờ khi cần.

Mẫu: [RAW_MEASUREMENT_OBSERVATIONS.md](templates/RAW_MEASUREMENT_OBSERVATIONS.md) hoặc [raw_measurement_observations.json](templates/raw_measurement_observations.json). Không cần điền hai bản trùng nhau; chọn định dạng local dễ quản lý, giữ nguồn bất biến theo revision khi đã dùng.

## 3. Chọn kích thước đại diện theo quy tắc có thể tính lại

### 3.1 Quy tắc pilot mặc định đề xuất

`PER_AXIS_OBSERVED_MAX`: trên tập observation **hợp lệ đã chọn**, cùng SKU/lô, hệ trục và trạng thái đo tương thích:

```text
selected_L_mm = max(observation.L_mm)
selected_W_mm = max(observation.W_mm)
selected_H_mm = max(observation.H_mm)
sample_count = số sample_id vật lý khác nhau trong tập observation được chọn
selected_observation_count = số observation hợp lệ được chọn
```

Nếu tập chọn rỗng hoặc có dòng chưa giải quyết xong, chưa tạo measured profile sử dụng được. Thứ tự dòng không ảnh hưởng phép tính. Record phải nêu tập observation IDs, liên kết sample IDs, source revision và quy tắc; không chỉ lưu ba số cuối. Đo cùng một carton ba lần vẫn là **một mẫu vật lý và ba observation**. Max có thể dùng mọi observation tương thích đã chọn; số lần đo không làm tăng `sample_count`.

Max của mỗi trục có thể đến từ ba kiện khác nhau. Hộp tổng hợp vì thế có thể không trùng đúng một kiện đã đo; đây là lựa chọn bảo thủ theo mẫu quan sát. **Nó không bảo đảm bao phủ mọi kiện chưa đo trong lô, không tạo xác suất “đóng vừa” và không tự quyết định reserve cần thiết.**

Local/người có dữ liệu có thể chọn quy tắc khác có lý do. Khi đổi quy tắc hoặc tập observation, tạo selection/profile revision mới; lưu cả kết quả cũ. Không đổi quy tắc chỉ để đạt một mức fill mong muốn mà thiếu căn cứ số đo.

### 3.2 Giữ ba chế độ hiện có

| Chế độ | Cách sử dụng số đo/profile |
|---|---|
| Nominal | Dùng kích thước khai báo; số đo có thể được tham khảo nhưng không đổi nhãn thành measured |
| Measured | `measured_outer_mm` lấy từ selection record đã chốt; không cộng physical bulge lần hai |
| Conservative | Dùng nominal cộng physical bulge đã khai báo với nguồn/giả định; quan sát thực có thể giúp hiệu chỉnh ước lượng, nhưng không tự suy ra phân bố sáu mặt chưa đo |

Reserve ảo, gap giữa carton và clearance thành container vẫn theo hợp đồng ở `01`. Không chuyển reserve thành vật liệu chịu lực. Khoảng dư trình bày theo `07` là phần **còn lại sau các reserve/gap/clearance đã khai báo**, trong đúng phạm vi hàng/corridor xác định; không cộng một lớp dung sai nữa, không tạo mode thứ tư và không bắt chạy thêm một sweep kịch bản.

## 4. Lưu dấu nguồn và ánh xạ vào Job hiện có

### 4.1 Hồ sơ lựa chọn profile

Selection record tối thiểu giữ: ID/revision, SKU/lô, raw source/ref/revision, observation IDs được chọn/bị loại và lý do, sample IDs vật lý tương ứng, quy tắc chọn, kích thước cuối, `sample_count`, `selected_observation_count`, ngày giờ các quan sát, giả định/giới hạn và người lập. Có thể dùng filename có revision kèm checksum để tìm lại đúng bản; không cần chữ ký số hoặc dịch vụ quản lý hồ sơ mới.

Mẫu: [MEASUREMENT_PROFILE_SELECTION.md](templates/MEASUREMENT_PROFILE_SELECTION.md) hoặc [measurement_profile_selection.json](templates/measurement_profile_selection.json).

### 4.2 Không thêm trường bắt buộc vào canonical Job

| Dữ liệu từ hồ sơ hỗ trợ | Trường đã có trong cargo type |
|---|---|
| Bộ kích thước ngoài đã chọn cho Measured | `measured_outer_mm` |
| Revision của profile được dùng | `profile_revision` |
| Số carton vật lý khác nhau (`sample_id` phân biệt) trong các observation được chọn | `measurement_source.sample_count` |
| Nguồn quan sát | `measurement_source.kind` |
| Ref bất biến tới selection record và raw source liên quan | `measurement_source.reference` |
| Thời điểm quan sát cuối trong tập được chọn, chuẩn hóa UTC; không phải thời gian bấm import | `measurement_source.measured_at` |

`measurement_source.kind` dùng các giá trị của schema: `MEASURED` cho số đo vật lý đã ghi, `SYNTHETIC` cho fixture nhân tạo, `DECLARED` cho khai báo/ước lượng, `DOCUMENTED` cho nguồn tài liệu. Trường này không tự cấp độ tin cậy thống kê. Số liệu chưa đo không được gắn MEASURED; template còn trống không ánh xạ thành một cargo type có thể dùng.

`selected_observation_count` chỉ ở selection record hỗ trợ; không thêm field vào core Job. `measured_at` vẫn lấy thời điểm observation cuối trong tập chọn, kể cả đó là lần đo lại của một mẫu đã có. Số mẫu và timestamp mô tả cùng tập observation, không dùng số mẫu toàn raw record nhưng thời điểm của một tập con khác.

`reference` có thể trỏ tới file/record ID kèm revision hoặc checksum do local sinh. Selection record chỉ rõ raw source nên không cần nhét toàn bộ observation vào Job. Local/app cần đọc và kiểm được liên kết này; một đường dẫn chung đến “file mới nhất” có thể bị ghi đè không đủ để tái lập.

Khi số đo, tập chọn, quy tắc hoặc nguồn/profile đang được Job tham chiếu thay đổi, áp dụng qua Job revision mới, rồi solve/validate/replay lại. Run cũ giữ snapshot và reference cũ. Feedback nhận xét riêng không tự làm đổi geometry; chỉ khi chuyển feedback thành thay đổi đầu vào mới tạo revision tương ứng.

Không tự dùng profile cũ cho lô mới như thể đã đo lô mới. Có thể tham khảo profile cũ để khai báo ước lượng có nhãn, hoặc đo lô mới rồi tạo profile phù hợp. Không cần bắt user đo toàn bộ số kiện để bắt đầu pilot; ghi đúng quy mô và giới hạn mẫu thực có.

## 5. Hiệu chỉnh và kiểm chứng trên những ca riêng

### 5.1 Vai trò của ca pilot

| Vai trò | Được dùng để làm gì? | Giới hạn kết luận |
|---|---|---|
| `CALIBRATION` | Kiểm phương pháp đo, chọn profile và hiểu sai lệch; sửa quy tắc có căn cứ | Ca đã dùng để chỉnh không phải bằng chứng kiểm chứng giữ riêng |
| `HELD_OUT_VERIFICATION` | Chạy profile/policy đã chốt trên ca chưa được dùng để hiệu chỉnh chúng | Chỉ phản ánh ca và điều kiện đã quan sát; không tự là thử nghiệm mù hay bảo đảm thống kê |
| `EXPLORATORY` | Khảo sát ban đầu khi chưa đủ dữ liệu/phương pháp | Ghi quan sát, không trộn vào kết luận đã kiểm chứng |

Trong 3–5 job đề xuất sẵn có, chọn một ca hiệu chỉnh và ít nhất một ca giữ riêng khi có thể. Không bắt tăng cỡ mẫu chỉ để đủ nhãn. Nếu mới có một ca, tiếp tục dưới vai trò calibration/exploratory và ghi phần kiểm chứng thực tế chưa chạy; công việc synthetic vẫn tiếp tục bình thường.

Trước khi xem kết quả tool trên ca giữ riêng, ghi profile/policy revision và tiêu chí đánh giá. Nếu đã dùng kết quả ca đó để chỉnh, giữ lịch sử và đổi vai trò bằng một revision rõ ràng; cần một ca khác để kiểm chứng lần tiếp theo. Không đổi nhãn lại rồi cộng thành tỷ lệ “đạt độc lập”.

### 5.2 Tiêu chí thực dụng chốt trước, không áp con số giả

Sau khi biết baseline manual/Excel, local và người dùng ghi các chỉ tiêu cần cho quyết định. Tối thiểu chọn từ:

- Thời gian chuẩn bị/đo và nhập dữ liệu, đến bản review được, đến export cuối; ghi riêng để tránh giấu công sức đo thêm.
- Required đặt/tổng, optional đặt/tổng; số lần phải sửa và loại sửa có ý nghĩa.
- Với V01/V02: số kiện dự báo/quan sát, margin của hàng hoặc cụm xác định được, số kiện phải đổi/bỏ lại và lý do có bằng chứng.
- Người review có đọc đúng phương án, tìm được kiện cần chú ý và hiểu giới hạn chưa kiểm tra không.

Trong record, mỗi chỉ tiêu có cách đo, đơn vị, baseline reference, target/rule do người dùng chọn, thời điểm chốt và cách xử lý thiếu dữ liệu. Ô chưa điền là chưa chốt, không tự suy thành 0 hoặc “đạt”. Không ấn định 90% fill, dưới 2 giây, một phần trăm cải thiện tùy ý hoặc xác suất xếp vừa.

Core invariants ở `01`/`02` vẫn bắt buộc: không bỏ required rồi báo đủ, không dùng sai kg, không bỏ check bắt buộc, không gắn claim sai. Các lỗi này không được bù bằng lợi ích thời gian.

Mẫu: [PILOT_CASE_RECORD.md](templates/PILOT_CASE_RECORD.md) hoặc [pilot_case_record.json](templates/pilot_case_record.json). Kết quả manual và tool phải nêu điều kiện khác nhau nếu có; cùng tên SKU nhưng khác lô/container không tự là đối chứng tương đương.

## 6. Sheet XLSX để người đóng hàng review

### 6.1 Tạo từ cùng Plan, dùng được trước khi có bộ kiểm đường đi

Trong luồng export XLSX hiện có, ứng dụng tạo một sheet **`Review_hien_truong`** để người lập kế hoạch/người đóng hàng đọc nhanh. Không cần một workbook khác, một cơ sở dữ liệu feedback hay file PDF mới. Gói bàn giao chỉ nêu hợp đồng sheet; **không có XLSX chứa dữ liệu hiện trường giả**.

Sheet là cách xem và ghi nhận xét về phương án đã chọn. Nó không chuyển `PRESENTATION_ORDER` thành loading order đã chứng minh, không đổi route FAILED thành NOT_CHECKED và không thay kiểm tra trong validator. Người review không phải nhập hash thủ công.

### 6.2 Nội dung sheet

**Đầu sheet:** job/tên lô, container/source revision, mode/profile, required đặt/tổng, số unplaced, goal/validation, route disclosure và ngày export theo dd-mm-yyyy. Job/run/plan IDs và hash có thể nằm trong vùng metadata; phải giữ để truy xuất khi file được chuyển tiếp.

**Bảng đọc nhanh:**

| Cột/nhóm thông tin | Quy tắc |
|---|---|
| Nhóm vị trí/lớp | Chỉ là nhóm đọc bố trí có membership UID rõ; chưa có cách gom đáng tin thì dùng một dòng/kiện hoặc theo SKU kèm danh sách UID |
| SKU/lô, số lượng, hướng đặt | Suy từ frozen Job và Plan; tổng nhóm không được nhân đôi/mất UID |
| Vị trí tham khảo | Dùng nhãn vùng hoặc tọa độ tương ứng viewer; không tính lại tọa độ trong exporter |
| Kiện/check cần chú ý | Ghi đúng trạng thái và bằng chứng; không đoán nguyên nhân chỉ vì kiện nằm trong unplaced |
| Khoảng dư | Chỉ khi xác định được hàng/corridor theo `07`; giữ mode, trục/phạm vi và unit; sau reserve/gap/clearance; ngoài phạm vi ghi N/A |
| Nhận xét người review | Vị trí/kiện phải đổi, vướng thao tác, sai số đo hoặc lý do chưa xác định; để trống đến khi có quan sát |
| Nguồn nhận xét | Người/ngày giờ, ảnh/file ghi chép nếu có; ghi tham chiếu đúng run/UID/group |

Bảng placement chi tiết hiện có vẫn là nguồn tra từng UID. Có thể dùng link/ID nhóm để đi từ sheet xem nhanh về bảng đó; không bắt in nhãn mới cho mọi kiện hoặc mở thêm màn hình quản lý.

### 6.3 Phản hồi và sửa phương án

Phản hồi có thể là “cần review”, “đề nghị đổi” hoặc “chưa quan sát được”; không tự tạo nhãn an toàn/chứng nhận. Việc con người thấy một bước không tiện làm là evidence để xét lại input/policy/sequence, không phải lý do sửa ngầm plan đã lưu.

- Giữ metadata của bản đã gửi review. Khi nhận file có ghi chú, lưu như evidence hỗ trợ gắn với bản đó.
- Nếu phản hồi chỉ là nhận xét, không đổi Job hash/Plan hash.
- Nếu áp dụng đổi kích thước/hướng đặt/required/policy, tạo Job revision mới; nếu sau này có manual placement edit, tạo Plan mới và revalidate theo scope.
- Nếu có hai bản review của hai run, không tự gộp nhận xét của bản này vào layout bản kia. Có thể đối chiếu thủ công qua metadata; chưa cần feedback-sync engine.

**Nghiệm thu A19:** người review tìm đúng kiện/nhóm giữa viewer và sheet, thấy đầy đủ missing/failed checks, hiểu rằng thứ tự trình bày chưa là đường thao tác đã xác nhận, và ghi một nhận xét truy ngược được về đúng run/UID. Chưa có người đóng hàng thực thì có thể kiểm mapping bằng synthetic; không coi đó là đã hoàn thành pilot hiện trường.

## 7. Mẫu trống và đầu ra local

| Mẫu | Khi dùng |
|---|---|
| [Số đo gốc](templates/RAW_MEASUREMENT_OBSERVATIONS.md) | Ghi những gì thực sự đo; giữ trạng thái/phương pháp và từng mẫu |
| [Lựa chọn profile](templates/MEASUREMENT_PROFILE_SELECTION.md) | Chỉ rõ các mẫu được chọn, quy tắc tổng hợp và mapping vào Job |
| [Pilot case](templates/PILOT_CASE_RECORD.md) | Chốt vai trò, revision, chỉ tiêu trước; ghi kết quả sau |
| [Báo cáo local](templates/LOCAL_VERIFICATION_REPORT.md) | Gộp môi trường, probes, evidence, quyết định và việc chưa chạy vào một báo cáo |

Không cần sinh tất cả hồ sơ từ ngày đầu nếu chưa tới giai đoạn sử dụng. Các trường rỗng/null là chỗ cần điền, không phải observation hay kết quả. Hồ sơ hỗ trợ có version riêng và giữ ngoài Job; danh mục đầy đủ và quy tắc sử dụng ở [templates/README.md](templates/README.md).

Sau vòng đo/thử đầu, ưu tiên sửa đúng vấn đề được evidence chỉ ra. Không thêm số liệu giả, sweep dung sai bắt buộc, mô hình biến dạng, AI, cloud hoặc tầng governance để làm hồ sơ trông đầy đủ hơn.

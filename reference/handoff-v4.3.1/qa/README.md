# QA của hồ sơ bàn giao v4.3.1

## 1. Chạy toàn bộ

Python 3.10 trở lên. Từ thư mục gốc ZIP đã giải nén:

```bash
python qa/run_all.py
```

Bộ kiểm JSON Schema và các case tham chiếu có kiểm schema cần `jsonschema` được pin trong [requirements.txt](requirements.txt); chuẩn bị dependency theo môi trường local. Script không tự tải/cài, không gọi mạng, không gọi solver và không sửa file.

Runner lần lượt gọi sáu script, không mở UI. Exit code 0 = PASS; 1 = có kiểm tra thất bại; 2 = INCOMPLETE do thiếu dependency/thiết lập chưa hoàn tất. Nếu một nhóm không chạy được, runner vẫn ghi kết quả những nhóm còn lại, không đổi cả lượt thành PASS.

`--skip-manifest` chỉ dành cho lúc soạn hồ sơ; bản giao cuối phải chạy mặc định. Không chạy runner/check_handoff với `python -O`: phần kiểm fixture kế thừa dùng assert và có guard trả NOT_RUN khi assertions bị tắt. Các script mới dùng kiểm tra tường minh. Runner dùng `-B`/PYTHONDONTWRITEBYTECODE để không tạo bytecode trong gói.

## 2. Phạm vi từng bộ kiểm

| Script | Có kiểm | Không được suy ra từ PASS |
|---|---|---|
| [check_handoff.py](check_handoff.py) | Core fixtures, body/envelope/support/goal, nguồn/hash/replay/CSV; trạng thái check nhiều giá trị; Markdown links/fences, v4.1 archive, manifest hiện hành | Không phải production validator cho mọi input; không chạy solver hoặc render |
| [check_contracts.py](check_contracts.py) | Bốn reference schemas; ca âm version/field/kg/MEASURED/source; ranh giới schema/nghiệp vụ; signed rotations, scene, hashes, Unicode | Chưa có implementation JavaScript hoặc parser/adapter/viewer/export runtime; metadata hợp lệ chưa chứng minh evidence thật |
| [check_v431_strength.py](check_v431_strength.py) | Unknown/known zero, tải dưới/bằng/vượt giới hạn, mixed failure, required/optional, reducer thiếu/error và chống miễn trừ N/A không có quy tắc | Không chứng minh strength vật lý; không tạo policy zero-load N/A; không thay validator sản phẩm |
| [check_v431_reference_cases.py](check_v431_reference_cases.py) | Bộ stacked-positive, schema/hash/source và witness layout đạt BODY support; đủ hàng buộc phải có chồng | Không chạy native solver; witness viết tay không chứng minh engine tìm được bố trí |
| [check_result_examples.py](check_result_examples.py) | Sáu ví dụ margin, sáu chẩn đoán và ca âm; tolerance một lần, n−1 gaps, scope đúng | Chưa triển khai nhận diện hàng trong một Plan tùy ý; không tạo proof solver/field hoặc đường thao tác |
| [check_v43_package.py](check_v43_package.py) | ZIP v4.2/v4.3, nguồn v4.1 và audit gốc giữ nguyên; bốn schema/core fixture bytes, template trống, JSON chuẩn và file tạm | Không chứng minh profile có giá trị cho toàn lô hoặc pilot đã thực hiện |

Có thể chạy riêng từng script để đọc lỗi. `check_contracts.py --verbose` xuất từng case; log tổng đã được tóm tắt ở [QA_REPORT.md](QA_REPORT.md).

## 3. Những ca âm cần hiểu đúng

- `plan_required_missing.json` có thể đạt schema nhưng không đạt GOAL01; test PASS nghĩa phát hiện đúng thất bại nghiệp vụ.
- SHA-256 có đúng hình dạng chưa có nghĩa khớp nội dung. Cùng feasibility hash nhưng revision khác vẫn không tự trở thành kết quả current.
- Sáu vector rotation có reserve Z để thử toán học; profile xếp chồng thực phải từ chối các orientation vi phạm policy.
- Khoảng dư 20 mm sau reserve khác 60 mm không do body chiếm trong usable; không trừ reserve lần nữa. Gap bổ sung cũng không bị cộng lần thứ n ở ngoài hàng.
- Candidate overlap và một run hết thời gian chưa chứng minh toàn Job vô nghiệm; unknown nguyên nhân riêng của UID vẫn giữ unknown.
- Blank template không là Job hợp lệ, không có observation/measurement/profile/field result đã làm.
- `max_weight_above_kg=null` là unknown → NOT_CHECKED, không đổi thành FAIL hay PASS. `"0.000"` là giới hạn biết bằng 0. S02 optional vẫn giữ unknown để trình bày; unsupported required check được báo ngoài phạm vi harness, không tự vượt qua.
- `computed_checks()` trả status strings. Không dùng `all(result.values())`: chuỗi `"FAIL"` vẫn truthy trong Python. Tổng hợp qua reducer theo danh sách required và evidence áp dụng.

## 4. Giới hạn bằng chứng

Các bài kiểm chỉ bảo vệ chất lượng **hồ sơ, reference schemas, ví dụ tổng hợp và toàn vẹn gói**. Chưa kiểm:

- Native solver/copies_min/objective/search/check/repair hoặc chất lượng nghiệm.
- Windows target, bộ cài, vận hành offline trên máy người dùng.
- UI render, Play/Step thật, FPS, normals, thao tác người dùng.
- Nhận diện corridor/hàng từ mọi Plan hoặc đường chuyển động liên tục.
- Carton/container thật, sức chịu nén, vận tải, số liệu pilot và tác vụ ngoài hiện trường.
- SBOM/CVE của sản phẩm cuối.
- Import/export/bảng tính thật, bảo vệ tài nguyên và atomic InputService của ứng dụng (A20/A21).

Local dùng các bài kiểm này làm điểm bắt đầu và ghi evidence runtime riêng theo [02](../02_ACCEPTANCE_AND_PILOT.md) và [03](../03_LOCAL_AGENT_HANDOFF.md). Không chép PASS của gói vào các mục chưa chạy.

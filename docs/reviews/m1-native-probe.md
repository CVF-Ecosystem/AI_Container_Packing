# Kết quả thử bộ giải xếp năm carton trên Windows

## Kết luận

**P01, P02 và P03 đều đạt trong lần chạy đầu tiên.** PackingSolver 0.1.1373 xếp đủ ba kiện lô A và hai kiện lô B vào một container của Job tổng hợp, tổng khối lượng cả bì 54,000 kg trên tải hàng cho phép 150,000 kg. Hai kiện nằm ở độ cao 300 mm. Cả 11 kiểm tra bắt buộc đạt trên phương án cuối, gồm kiểm xếp đủ hàng, đỡ đủ đáy thân kiện và giới hạn tải phía trên. Bản ghi lần chạy là `COMPLETED`.

| Tiêu chí | Kết quả | Bằng chứng |
| --- | --- | --- |
| P01 | PASS | Windows 11 build 26300 AMD64, CPython 3.13.12 trong môi trường riêng của dự án. Xác minh SHA-256 wheel chính thức, so binary cài đặt với binary trong wheel rồi kiểm đường dẫn module đã import. |
| P02 | PASS | Gọi `packingsolver.box.optimize` với `Knapsack` và đúng Job đã pin. Một lần gọi, ngân sách native 15 giây, giới hạn tiến trình con 20 giây. Native báo 0,018474 giây, đồng hồ quanh hàm gọi đo 0,019413 giây, tiến trình ngoài đo 0,624106 giây. Tiến trình thoát 0 và có certificate cuối. |
| P03 | PASS | Đọc certificate CSV cuối trong bộ nhớ, ánh xạ bản sao về UID/lô, rồi kiểm độc lập theo Job. Kiểm tra hình dạng JSON Job/RunRecord/Plan, tham chiếu nguồn, hash và tính lại trực tiếp biên, khe hở, khối lượng và mặt đỡ cho đúng năm kiện. |

## Cấu hình đã xác nhận từ instance

- Một bin tìm kiếm 1.202 × 902 × 1.000 mm, tải hàng 150 kg. Cont trong Job là 1.200 × 900 × 1.000 mm. Kích thước tìm kiếm bù khe ngoài ở X/Y.
- Hai native item type giữ tách hai lô. Lô A 3 bản sao, `copies_min=3`, 10 kg/kiện và giới hạn đỡ 40 kg. Lô B 2 bản sao, `copies_min=2`, 12 kg/kiện và giới hạn đỡ 30 kg.
- Mỗi hộp tìm kiếm 592 × 442 × 300 mm theo hướng `XYZ`. Khi chuẩn hóa, trừ 2 mm khe và 10 mm dự phòng ở mỗi trục X/Y khỏi kích thước hộp tìm kiếm. Cộng offset (5, 5, 0) mm vào gốc để lấy góc thân kiện. Kích thước thân cuối là 580 × 430 × 300 mm.
- Bật static stability và nhập giới hạn tải phía trên của từng lô cho native. Kết quả native gắn nhãn `TS g 4 d X q 1`. Các cờ feasibility, stability và maximum weight above của native đều `true`. Kết luận nghiệp vụ dưới đây dựa trên kiểm tra độc lập.

| UID | Lô | Gốc thân (mm) | Tải từ các UID phía trên (kg) | Giới hạn (kg) |
| --- | --- | --- | ---: | ---: |
| STACK-A-001 | LOT-STACK-A | (5, 5, 0) | 10,000 | 40,000 |
| STACK-A-002 | LOT-STACK-A | (5, 5, 300) | 0,000 | 40,000 |
| STACK-A-003 | LOT-STACK-A | (5, 447, 0) | 12,000 | 40,000 |
| STACK-B-001 | LOT-STACK-B | (5, 447, 300) | 0,000 | 30,000 |
| STACK-B-002 | LOT-STACK-B | (597, 5, 0) | 0,000 | 30,000 |

`I01`, `I02` và `I03` xác nhận nguồn, UID và kích thước. `G01`, `G02`, `G03` và `R01` xác nhận số nguyên mm, biên, khe hở, giao nhau và hướng. `W01` xác nhận tải, `GOAL01` xác nhận đủ mục tiêu. `S01` xác nhận mặt đáy A-002 trùng mặt trên A-001 và mặt đáy B-001 trùng mặt trên A-003. `S02` dùng mỗi UID phía trên một lần và xác nhận cả năm giới hạn. Bản ghi native có trường `NumberOfStacks=0`; bằng chứng về hai kiện xếp trên kiện khác là tọa độ certificate và tiếp xúc BODY đã kiểm.

Trước khi gọi native, thử riêng bộ chuyển đổi trong bộ nhớ. Bộ kiểm chấp nhận witness tổng hợp, phát hiện ca nâng kiện 1 mm ở `S01` và ca bỏ kiện bắt buộc ở `GOAL01`. Sau khi chạy, đọc và chuẩn hóa lại certificate từ file evidence, thu được cùng RunRecord, Plan và chi tiết S02. Bộ kiểm tham chiếu chỉ dùng cho phạm vi fixture này.

## Dấu vết chạy

Run ID `M1-NATIVE-STACK-20261210T150400744392Z`. Plan hash `eb52017efbf3368f472a219d52d87bca3250825877e20e5f8d38655231a960f5`.

Lệnh đã dùng tại thư mục dự án:

```powershell
& '.cvf/runtime/m1-native/venv/Scripts/python.exe' -B probes/m1_native_probe.py --wheel '.cvf/runtime/m1-native/wheelhouse/packingsolver-0.1.1373-cp312-abi3-win_amd64.whl' --objective Knapsack
```

| Tệp | SHA-256 |
| --- | --- |
| [Job đầu vào](../../reference/handoff-v4.3.1/examples/job_stacked_positive.json) | `b63f9bc0a90e30c8c27b4b5364ce8beff509ccad6d6b31a30dc70a5b4f96d338` |
| [Wheel Windows chính thức](https://pypi.org/project/packingsolver/0.1.1373/) | `986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3` |
| Native `_packingsolver.pyd` | `9e3162b29701f5db64cce26d293f3e2b9599d89f9c08f4cff8974ae056f7dc0d` |
| [Script thử](../../probes/m1_native_probe.py) | `21ff6e09c90acddf2fd7fbc62547082914eab39660700dbf7e26ddbfa4d1aa99` |
| [Đầu ra native và certificate nguyên văn](../../evidence/m1-native-probe/native-output.json) | `f7b3b380e305de8a37b656e60f56937d81b756926c79ba5e86fabc1b6a358aae` |
| [RunRecord, Plan và S02 theo UID](../../evidence/m1-native-probe/normalized-candidate.json) | `e82a8c39dab1a4a08eb49c662b914928908c2c1cf41ce36e8fe49b745c1e2b45` |
| [Nhật ký lần chạy](../../evidence/m1-native-probe/probe-log.txt) | `e2bc970e8299e1aafbd705fe13df40c1f21869f837bf2f6683464275b21d7eef` |

PyPI ghi wheel được công bố từ commit `a0669529ef8f07bd46c69084b484a36e9a7642e0`. Các trường certificate và dữ liệu Python được đối chiếu với [tài liệu của commit](https://github.com/fontanf/packingsolver/blob/a0669529ef8f07bd46c69084b484a36e9a7642e0/doc/box.rst) và [mã binding](https://github.com/fontanf/packingsolver/blob/a0669529ef8f07bd46c69084b484a36e9a7642e0/python/src/box.cpp).

## Phần chưa chạy

- Snapshot trước và sau sửa ổn định, tổng số candidate nội bộ, số candidate bị loại, xử lý hết thời gian có phương án giữ lại: `NOT_RUN`. Đường gọi dùng trong phép thử chỉ lưu kết quả sau khi `optimize` trả về.
- Đường đưa kiện qua cửa, giao diện 3D, phát lại, xuất và mở lại từ ứng dụng, bộ cài Windows và đóng hàng thử ngoài hiện trường: `NOT_RUN`. Các kết luận đã đạt giới hạn ở đúng năm carton tổng hợp và đúng artifact trên máy này.

Chuyển các tệp trên cho reviewer kiểm độc lập với [tiêu chí P01–P03](../specs/m1-native-probe-criteria.md).

## Kết luận của reviewer độc lập

**Chấp nhận P01–P03 cho lần thử native duy nhất.** Bằng chứng đã được đối chiếu với đúng Job tổng hợp, wheel đã duyệt và Run `M1-NATIVE-STACK-20261210T150400744392Z`. Mã thoát của solver là 0. Thời gian solver báo là 0,018474 giây trong ngân sách 15 giây. Tiến trình con kết thúc sau 0,624106 giây, dưới giới hạn 20 giây. [Review wheel](m1-wheel-acquisition.md) · [Đầu ra solver](../../evidence/m1-native-probe/native-output.json) · [Nhật ký](../../evidence/m1-native-probe/probe-log.txt)

Tôi đọc lại certificate bằng phép kiểm cục bộ riêng, đối chiếu tọa độ và hướng `XYZ` với Plan, tính lại biên hình bao và khe hở cho từng cặp kiện, rồi kiểm đủ 5 UID, đúng hai lô và tổng 54 kg. Hai mặt đáy được đỡ toàn bộ là A-002 trên A-001 và B-001 trên A-003. Tải tính lại trên hai kiện đỡ lần lượt là 10 kg và 12 kg, đều dưới giới hạn 40 kg. Cả 11 kiểm tra bắt buộc khớp kết quả đạt. Run và Plan hợp lệ theo schema tham chiếu. Hash Plan tính lại là `eb52017efbf3368f472a219d52d87bca3250825877e20e5f8d38655231a960f5`. [Plan và S02 theo UID](../../evidence/m1-native-probe/normalized-candidate.json)

Kết luận áp dụng cho đúng wheel, máy Windows và Job năm kiện này. Chuỗi từ giao diện đến phát lại, xuất và mở lại vẫn cần kiểm chứng riêng, cùng với đường đưa hàng và việc đóng hàng thực địa.

Ký xác nhận bằng văn bản, /s/ Sol, reviewer độc lập, 10/12/2026.

# Review độc lập danh sách carton có thể chỉnh sửa

**Chấp nhận M01–M06 cho phạm vi đã duyệt.** Giao diện cục bộ nhận từ 1 đến 100 kiện trong một container ISO tham chiếu. Kết quả nghiệm thu kỹ thuật dùng dữ liệu thử, kích thước và tải đè do người dùng khai. [Tiêu chí](../../specs/editable-cargo-criteria.md) · [Kết quả Edge](results.json)

| Tiêu chí | Kết quả kiểm tra độc lập |
| --- | --- |
| M01 | Đạt. Kiểm đầu vào chấp nhận 80 ký tự và chặn 81 ký tự, ký tự điều khiển, số lượng 0, 101, số lẻ, giá trị boolean, kích thước không nguyên, khối lượng không hữu hạn và tải đè âm. Hai dòng cùng SKU/lô nhưng khác kích thước giữ riêng. Khi sửa sau khi tính, giao diện ẩn phương án cũ. |
| M02 | Đạt. Bộ thử ba kiện giữ hai lô của cùng SKU và khối lượng 32 kg. Bản thử riêng một kiện 15,625 kg và bản thử giao diện 100 kiện, 100 kg chạy native thành công. Đối chiếu UID, hash Job/Plan, một bin, `XYZ`, nguồn tải nhập và giới hạn thời gian. |
| M03 | Đạt. Tính lại tọa độ, biên và khe hở, BODY contact và tải phía trên từ snapshot đã xuất. Ca 100 kiện khai 0 kg nằm hoàn toàn trên sàn, không có tải đè. Phép thử trong bộ nhớ ép 6 kg lên giới hạn 5 kg cho S01 PASS, S02 FAIL và Plan FAILED. Ép tải dương lên kiện khai 0 kg cho S01/S02 FAIL. |
| M04 | Đạt. Bỏ trống giới hạn cho S02 NOT_CHECKED và INCOMPLETE trước solver. Khi đồng thời vượt payload hoặc kích thước, hệ thống giữ NOT_CHECKED và báo kiểm tra đã biết bị FAIL. Hai kiện vừa giới hạn kích thước nếu xét riêng nhưng không có phương án đủ hàng trả NO_VALIDATED_PLAN với UID chưa xếp và bằng chứng ứng viên. Ca timeout được phân biệt trong mã, chưa có lần chạy timeout với incumbent được xác minh. |
| M05 | Đạt. CSV khớp SKU, lô, UID, kích thước, vị trí, hướng, khối lượng, Run ID và Plan hash trong JSON. Bài thử mở lại sau khi khởi động phiên mới, kiểm bản cũ ISO và bản cũ mô hình mẫu, từ chối bản JSON bị chỉnh tọa độ. CSV thêm dấu nháy đơn trước tiền tố công thức và JSON giữ giá trị nhập. Cảnh báo đường đưa hàng chưa kiểm được giữ ở màn hình kết quả. |
| M06 | Đạt. Đối chiếu hai lần chạy Edge 1.440×960 và viewport điện thoại 390×844, gồm thao tác nhập dòng, hai lô, sửa đầu vào, ca lỗi, giải, xuất và mở lại. Ảnh trước/sau thể hiện cùng ca nhập ba kiện. Viewport điện thoại được mô phỏng trên Windows. |

**Phục hồi tìm kiếm.** Lần thử giao diện đầu tiên không tìm được ứng viên cho ba kiện với `BinPacking`. Ca 100 kiện khai 0 kg cũng từng trả 0 với `BinPacking`, sau đó `Knapsack` trả 12 và bị bộ kiểm từ chối. Bản cuối giữ nguyên dữ liệu và dùng tối đa một lần thử tiếp trong cùng Run nếu lần đầu có 0 vị trí và còn ngân sách. `Knapsack` cho đủ 3/3 ở ca hỗn hợp. `OpenDimensionZ` cho 100/100 ở ca chỉ khai 0 kg. Tôi kiểm lại ranh giới chiều cao cố định theo Job ISO và tất cả 100 vị trí, kể cả phép lặp riêng qua worker. Hai lần thử trong một Run dùng cùng dữ liệu, bin, payload, hướng và giới hạn tải; cả hai có dấu vết. [Quan sát lỗi đầu tiên](initial-e2e-observation.txt) · [Ca ba kiện](manifest-export.json) · [Ca 100 kiện](100-cartons.json)

| Bằng chứng | Nhận dạng |
| --- | --- |
| [Kết quả UI](results.json) | SHA-256 `9f9c8fe90b473b3095fcb0ea632b0293388e2987b5816fb4f7173fad258e4fbb` |
| [JSON ba kiện](manifest-export.json) · [CSV](manifest-export.csv) | SHA-256 lần lượt `fe239bda57af17fa6cb754f728c449da1ccd50009014757326de776581a819eb` và `2ca29e257b8058144199fe3631141be8f90f92bf2cd589f6deb0881ba5495a51` |
| [JSON 100 kiện, giới hạn 0 kg](100-cartons.json) | SHA-256 `aa50b1b43e15422a2fe97caa4739c61fa7d08796d624d8ee90e50e2ec73d3d09` |
| Ảnh desktop và điện thoại | [Desktop trước](desktop-before.png) · [Desktop sau](desktop-after.png) · [Điện thoại trước](phone-before.png) · [Điện thoại sau](phone-after.png) |
| Mã kiểm và cách mở | [Lệnh kiểm](check_flow.py) · [Hướng dẫn](../../../README.md) |

Mở lại yêu cầu snapshot còn lưu ở cùng bản cài đặt. Không có bảo đảm tìm được bố trí đủ với mọi danh sách 100 kiện. Xoay ngoài XYZ, điểm đưa hàng qua cửa, tải đè đã đo, an toàn vận chuyển và pilot thực địa cần bằng chứng riêng.

Ký xác nhận bằng văn bản, /s/ Sol, reviewer độc lập, 10/12/2026.

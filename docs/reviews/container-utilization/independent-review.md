# Review độc lập mức sử dụng một container

**Chấp nhận U01–U05 cho bảng tải trọng, thể tích và số kiện mục tiêu của phương án đang mở.** Tôi kiểm lại số học từ Job và Plan đã lưu, chạy `python -B docs/reviews/container-utilization/check_flow.py` trên Windows Edge ở 1.440 × 960 và viewport điện thoại mô phỏng 390 × 844, rồi chạy `python -B docs/reviews/container-utilization/check_projection.py` với 20 ca hiển thị. Cả hai lệnh đều đạt. [Tiêu chí](../../specs/container-utilization-criteria.md) · [Kết quả đã lưu](final-results.json) · [Kiểm luồng ứng dụng](check_flow.py) · [Kiểm hiển thị](check_projection.py)

| Ca kiểm | Thể tích thân kiện và lòng tham chiếu | Tải trọng | Số kiện mục tiêu |
| --- | --- | --- | --- |
| XLSX đã lưu, 20DC | `144.000.000 / 32.124.758.500 mm³`. Hiện 0,144 / 32,124759 m³, còn 31,980759 m³, 0,45%. | 33 / 1.000 kg, còn 967 kg, 3,3%. | 3/3, còn 0. |
| Lần giải mới, 20DC, một kiện 200 × 200 × 200 mm | `8.000.000 / 32.124.758.500 mm³`. Hiện 0,008 / 32,124759 m³, còn 32,116759 m³, 0,02%. | 2 / 200 kg, còn 198 kg, 1%. | 1/1, còn 0. |
| Phương án mẫu M1 đã lưu | `374.100.000 / 1.080.000.000 mm³`, hiện 34,64%. | 54 / 150 kg, 36%. | 5/5, còn 0. |
| Mẫu tham chiếu xếp một phần | `111.540.500 / 1.080.000.000 mm³`, hiện 10,33%. | 28 / 150 kg, 18,67%. | 3/4, còn 1. |

U01 và U02 đạt. Tôi nhân ba chiều BODY trong các vị trí đã đặt, cộng từng UID đúng một lần, chia cho thể tích lòng tham chiếu, và dùng khối lượng của đúng UID chia cho tải khai báo. Ca tham chiếu xếp một phần qua bộ kiểm độc lập. Khi B-002 thuộc lô hàng nhưng nằm ngoài mục tiêu, số liệu vẫn là 3/3 và không đưa B-002 vào số kiện mục tiêu chưa xếp. Các ca xếp một phần và biên số học được kiểm tại viewer bằng dữ liệu thử. [Nguồn XLSX chính xác](../cargo-xlsx/desktop-export.json) · [Nguồn M1](../m1-integration/export.json)

U03 đạt. Sai Run hoặc phiên bản kiểm tra, Plan hash sai định dạng, UID trùng hoặc thiếu đều không cho kết quả sử dụng hợp lệ. Tải bằng 0, kg của kiện đã đặt bằng 0 và thiếu hoặc sai chiều lòng đều nêu lỗi ở chỉ số liên quan. Sửa tải trên form ẩn kết quả đang mở. Mở lại Run XLSX giữ 1.000 kg từ snapshot. Lượt kiểm xuất lại JSON và CSV và so từng byte với tệp nguồn lịch sử. [JSON lịch sử](../cargo-xlsx/desktop-export.json) · [CSV lịch sử](../cargo-xlsx/desktop-export.csv)

U04 đạt. Các ca chính xác 0% và 100% hiển thị nguyên giá trị. Dương rất nhỏ hiện `< 0,01%`, sát đầy hiện `< 100%`. Phần thể tích dương rất nhỏ hiện `< 0,000001 m³`. Bảng giải thích thể tích còn lại gồm khe hở, khoảng chừa và phần dự phòng phân bố trong container. Giao diện giữ chú thích kích thước tối thiểu ISO và cảnh báo đường đưa hàng chưa kiểm tra. [Viewer](../../../preview/viewer.html)

U05 đạt. Ảnh trước ở baseline `f2e4d59` và ảnh sau ở viewer đã nghiệm thu đều mở Run `PACK-b69083debdf344b7935a75b0877c6523`, SHA-256 JSON `d681bf1610ddbb26a678085e049c43de571ee454c977ebf56447fdb1814b0a47`. Viewer nghiệm thu có SHA-256 `e418699ca3d79ef6973660fa2f151155881c6a0f7c1e1426c94f2a1cf8696866`. [Desktop trước](desktop-before.png) · [Desktop sau](desktop-final-after.png) · [Điện thoại trước](phone-before.png) · [Điện thoại sau](phone-final-after.png)

Mở `app/Mo-ung-dung.cmd` trên máy đã có runtime để chạy giao diện trên địa chỉ `127.0.0.1` ghi trong cửa sổ lệnh. Đóng cửa sổ lệnh để dừng. Số liệu nghiệm thu là phép tính từ hình học và tải khai báo của phương án. Khoảng trống liên tục, khả năng thêm kiện, đường đưa hàng qua cửa và an toàn thực địa cần bằng chứng riêng. [Mở ứng dụng](../../../app/Mo-ung-dung.cmd) · [Hồ sơ admission](../activation/container-utilization/independent-review.md)

Ký xác nhận bằng văn bản, /s/ Sol, reviewer độc lập, 10/12/2026.

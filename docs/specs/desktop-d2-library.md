# D2 · Thư viện lô hàng trên máy

Ngày 11/12/2026. Bản thiết kế cho mốc D2 trong [lộ trình Windows](../roadmaps/LO_TRINH_UNG_DUNG_WINDOWS.md). Chủ dự án cho phép làm bản D2 riêng song song; nghiệm thu D1 vẫn chờ tài khoản thường và máy cách ly mạng. Không thay đổi bản cài hay dữ liệu D1. Đích bàn giao là người lập phương án tìm đúng lô, sửa bản nháp và xem lại đúng lần tính kể cả sau khi nâng cấp từ bản cũ.

## Luồng sử dụng

Mở ứng dụng tại danh sách lô gần đây. Mỗi dòng hiện tên, thời điểm sửa và kết quả lần tính gần nhất. Gõ tên để lọc. Hai lô cùng tên được phân biệt bằng thời điểm và mã lô rút gọn. Khi mở lô, vùng làm việc hiện tên lô, trạng thái bản nháp và lịch sử các lần tính. Người dùng chọn một lần tính để đọc đúng bộ dữ liệu đã dùng lúc đó. Lệnh **Nhân bản** tạo lô có mã mới, sao đầu vào và cho đặt tên. Lịch sử thuộc về lô gốc.

## Lưu và chuyển dữ liệu

- Mỗi lô có mã ổn định, tên hiển thị, thời điểm cập nhật và con trỏ tới phiên bản nháp. Mỗi lần tính có mã riêng, gắn đúng phiên bản đầu vào và giữ kết quả gốc. Sau khi sửa, màn hình báo bản nháp đã thay đổi kể từ lần tính đang xem.
- Đề xuất SQLite trong vùng dữ liệu người dùng. Lưu bản nháp hoặc ghi một lần tính mới trong một giao dịch. Nếu có xung đột phiên bản, giữ dữ liệu đã lưu và cho người dùng nạp lại. Giữ nguyên các tệp nguồn trong suốt quá trình chuyển.
- Khi nâng từ D1, nhập cả lô chưa chạy lẫn lô đã có kết quả. Đối chiếu mã lô, mã lần tính, danh sách mã kiện và tọa độ. Chạy chuyển lần hai phải cho cùng số lô và số lần tính.
- Với bản ZIP cũ, người dùng chọn **bản sao** thư mục hồ sơ. Nhận diện đầu vào đã lưu và các phương án có đủ bản ghi đi kèm. Kiểm quan hệ dữ liệu bằng bộ kiểm hiện có. Báo số hồ sơ đọc được, số bỏ qua và nguyên nhân theo tệp. Xung đột cùng mã nhưng khác nội dung phải giữ cả nguồn gốc và bản trong thư viện để đối chiếu trước khi nhập.

## Desktop D2 acceptance criteria

Nhóm kiểm độc lập kiểm bản cài D2 riêng, kết nối bộ tính thật trên máy và giữ hồ sơ nguồn chỉ đọc. Chỉ công nhận trong phạm vi các quan sát đã thực hiện.

### Bài thử nhóm phát triển phải chạy trên bản đóng gói

| Mã | Thao tác | Kết quả cần quan sát |
|---|---|---|
| L01 | Tạo hai lô trùng tên, tìm bằng tên, mở từng lô rồi khởi động lại | Đúng mã, cấu hình và lịch sử của mỗi lô. |
| L02 | Nhân bản, sửa tên và dữ liệu lô con, lưu nháp rồi mở lại | Lô cha còn nguyên. Lô con có mã khác và bắt đầu với lịch sử rỗng. |
| L03 | Tính hai lần với đầu vào khác nhau rồi chọn lại lần đầu | Hiện đúng đầu vào và kết quả từng lần. Lỗi tính hoặc hủy giữa chừng vẫn giữ lần thành công trước đó. |
| L04 | Ngắt tiến trình giữa giao dịch lưu và mở lại | Bản trước hoặc bản mới nguyên vẹn. Không xuất hiện nửa bản ghi hay lần tính mất đầu vào. |
| L05 | Nhập hai lần cùng bộ dữ liệu D1 và cùng bản sao hồ sơ ZIP, kèm tệp hỏng | Tổng số lô và lần tính ổn định. Bản nhập giữ nguyên mã kiện, vị trí và tải; nguồn không bị sửa. Có thông báo rõ cho từng tệp hỏng. |

## Kiểm tra khả thi đã làm

Nhóm đã đọc hai tệp lô mẫu của bản D1 trên máy, đưa hai bản ghi lần tính vào SQLite trong bộ nhớ rồi đọc lại đúng từng byte. Một giao dịch đổi tên bị hủy đã trả về đúng tên cũ. Các tệp gốc chỉ được đọc. Máy này có thư viện Windows `winsqlite3.dll`; phép thử dùng SQLite của Python. Khi triển khai phải kiểm lại thư viện thực sự đóng gói, đường nâng cấp, mất tiến trình giữa giao dịch và năm bài thử trên cửa sổ Windows.

Đối với bản ZIP, nhóm cũng đã đọc hai hồ sơ cũ, đối chiếu mã lô, phiên bản, mã băm, mã lần tính và toàn bộ mã kiện với phương án đã lưu. Hai bộ có lần lượt 3 và 4 kiện. Dùng chúng làm đầu vào cho L05, cùng một lô D1 chưa tính và một bản sao cố ý làm hỏng. [Hồ sơ 3 kiện](../reviews/m3-datamock-comparison/DATAMOCK-CAL-02-snapshot.json) · [Hồ sơ 4 kiện](../reviews/m3-datamock-comparison/DATAMOCK-HOLD-02-snapshot.json)

Người thực hiện phụ trách luồng thư viện và tích hợp lưu, chuyển dữ liệu; người kiểm độc lập đối chiếu các hồ sơ nguồn. Bằng chứng D2 phải gắn với đúng phiên bản bộ cài được thử.

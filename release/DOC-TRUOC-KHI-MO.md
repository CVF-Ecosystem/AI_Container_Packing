# Container Lab MVP cho Windows x64

1. Giải nén đầy đủ tệp ZIP vào một thư mục bạn có quyền ghi, ví dụ `Documents\Container Lab`. Chạy ứng dụng từ thư mục đã giải nén.
2. Mở `Mo-ung-dung.cmd`. Giữ cửa sổ lệnh mở trong khi sử dụng. Ứng dụng mở trình duyệt mặc định trên địa chỉ `http://127.0.0.1:<cổng>/`. Nếu trình duyệt chưa mở, sao chép địa chỉ in trong cửa sổ lệnh vào trình duyệt.
3. Khi dừng, bấm `Ctrl+C` trong cửa sổ lệnh. Mở lại cùng tệp để chạy tiếp. Cổng được chọn mỗi lần mở và có thể thay đổi.

Ứng dụng tạo môi trường Python riêng trong thư mục đã giải nén khi chạy lần đầu. Bộ ZIP chứa sẵn Python và PackingSolver. Máy cần có trình duyệt và quyền ghi vào thư mục đã giải nén.

Chọn **Lưu Job** để tải tệp JSON của cấu hình và danh sách carton, kể cả khi chưa tính được phương án. Phiên bản Job đang dùng và các bản Job đã đóng băng được lưu tại `app\local-runs\inputs`. Chọn **Mở Job đang lưu** để nạp lại phiên bản đang dùng sau khi khởi động lại.

Các phương án đã lưu nằm trong `app\local-runs`. Tệp JSON của phương án dùng để mở lại đúng kết quả đã tính. CSV và Excel dùng để xem và đối chiếu kết quả. Các tệp tải xuống nằm tại vị trí tải tệp của trình duyệt. Ứng dụng xử lý dữ liệu trên máy và không tải Job hay phương án lên dịch vụ bên ngoài.

Nếu tệp bị thiếu hoặc không qua kiểm tra mã băm, dừng ứng dụng và giải nén lại ZIP vào thư mục mới có quyền ghi. Giữ bản sao `app\local-runs` trước khi thay thư mục. Các tệp giấy phép nằm trong `licenses/` và `runtime/python/LICENSE.txt`; `PACKAGE-MANIFEST.json` ghi mã băm và nguồn của thành phần đi kèm.

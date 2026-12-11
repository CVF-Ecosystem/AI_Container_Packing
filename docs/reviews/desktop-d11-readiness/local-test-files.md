# Tệp cục bộ sau khi kiểm bản Windows

Bản đang mở từ Start là **Container Lab - Kiem tra**. Lối mở nằm tại `%APPDATA%/Microsoft/Windows/Start Menu/Programs/Container Lab - Kiem tra.lnk`. Tệp chương trình đang dùng là `%LOCALAPPDATA%/ContainerLabDesktop-D11/app/d75091e58d853d202b69/ContainerLab.exe`. Thư mục này còn chứa 664 tệp đi kèm, gồm danh sách xác minh `PACKAGE-MANIFEST.json`. [Mã kiểm bản cài](installed-package.json)

Các bản D9, D10 và những phiên bản D11 từng được dùng đối chứng vẫn nằm trong các thư mục `ContainerLabDesktop-D9`, `ContainerLabDesktop-D10` và `ContainerLabDesktop-D11` tương ứng dưới `%LOCALAPPDATA%`. Các lối mở Start **Container Lab - Nhap hang** và **Container Lab - So sanh** cũng còn. Dữ liệu thử được lưu riêng trong `test-libraries`. Mỗi thư viện thử có mã riêng. Các phép kiểm không đưa dữ liệu thử vào thư viện làm việc thông thường.

Thư viện phục vụ số đo 100 kiện của bản D7 là `48de8c8d93f6482f9414d99c40ff4be4`, của bản 1.5 cuối là `baf413a6f4274ce1be768fd4638ad592`. Thư viện 5 kiện dùng kiểm ma trận màn hình cuối là `518b11b1d14b428facf28c1b1cda1076`. Tất cả đều còn để đối chiếu. Danh sách nén ghi từng đường dẫn còn lại trong các bản cài và thư viện thử D9–D11, ba lối mở Start nói trên và thư viện đo D7 riêng của lượt này. [Danh mục tệp còn trên máy](retained-windows-files.zip)

Sau khi kiểm, màn hình đã về 1920×1200 ở 60 Hz, tỷ lệ 125% và chế độ tương phản cao đã tắt. Windows vẫn ghi tên bảng màu dự phòng `High Contrast Black` ở mục hiện không hoạt động, trước lượt thử đầu tiên mục này trả về tên trống. Bản chương trình chẩn đoán biên dịch tạm trong dự án đã được xóa; mã nguồn và kết quả được giữ trong thư mục kiểm tra. [Đọc lại cài đặt Windows](foreground-compositor.json)

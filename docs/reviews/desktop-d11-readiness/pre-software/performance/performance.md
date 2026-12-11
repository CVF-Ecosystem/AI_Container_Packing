# Phương án 100 kiện trên bản Windows 1.5.0-rc.1

Hai bản mở cùng một lần tính đã lưu. Lô gồm 99 kiện cùng loại, một kiện vượt tải và 84 kiện có đáy nằm cao hơn sàn. Cả hai bản đọc đúng mã lần tính `PACK-53256bc9eb30485ab71c8ff9fe96687f`, cùng tọa độ của 100 mã kiện, cùng mã kiểm của phương án và cùng nội dung từng dòng Excel đã đối chiếu với dữ liệu gốc. Mỗi bản cũng chạy phép tính riêng trên đầu vào tương đương để đo thời gian tính. [Hồ sơ D7](d7-100.json) · [Hồ sơ 1.5](d11-100.json)

| Thao tác trên máy phát triển | Bản 1.1 | Bản 1.5 | Ngưỡng đã đặt |
| --- | ---: | ---: | ---: |
| Chạy phép tính qua dịch vụ cục bộ | 2,797 giây | 3,485 giây | ≤ 15 giây |
| Đọc dữ liệu phương án | 1,059 giây | 1,161 giây | ≤ 4 giây |
| Từ bấm mở đến khi bảng kiện sẵn sàng | 2,712 giây | 2,325 giây | ≤ 5 giây |
| Chọn kiện và đọc đúng chi tiết | 229,0 ms | 74,7 ms | ≤ 750 ms |
| Đổi góc và đọc lại điều khiển cùng lựa chọn | 188,3 ms | 41,5 ms | ≤ 750 ms |

Bản 1.5 hiển thị kiện `CT-001-002` ở cao độ 300 mm trên `CT-001-001`. Sau khi chuyển sang hình chiếu bằng, giao diện vẫn nhận diện đúng kiện và lần tính. Thời gian trên là các lần đo đơn qua lối mở Start, gồm cả chi phí tự động hóa Windows. Máy chạy Windows 11 Home Single Language x64 build 26300, Core i5-1240P, 15,7 GiB RAM khả dụng cho hệ điều hành, màn hình 60 Hz qua Intel Iris Xe, có thêm NVIDIA MX570 A. Lần đo dùng DPI 120. [Lần đo 1.1](d7-performance.json) · [Lần đo 1.5](d11-performance.json) · [Hình chiếu bằng](d11-flat-performance.json)

Khi phát ở tốc độ 1×, cửa sổ thông thường báo ba trạng thái khác nhau trong hai giây. Phép chụp cửa sổ tự động ở đoạn có 96 kiện trở lên trả về vùng ảnh trắng, nên không dùng những ảnh đó để tính tốc độ khung hình trên màn hình. Một phép kiểm bổ sung nạp đúng chương trình đã cài trong cửa sổ WPF ẩn, đọc lại dữ liệu qua dịch vụ cục bộ của ứng dụng rồi đếm thay đổi của các điểm ảnh thuộc mặt kiện. Trong khoảng 1,9 giây, hình của bản 1.1 thay đổi 17 lần, bản 1.5 thay đổi 32 lần khi xoay tự do và 42 lần khi nhìn từ trên. Kết quả này đo hình do WPF dựng khi có chi phí lấy mẫu. [Cách lấy mẫu](MeasureScene.cs) · [Bản 1.1](d7-orbit-raster.json) · [Góc xoay bản 1.5](d11-orbit-raster.json) · [Góc trên bản 1.5](d11-flat-raster.json)

Lối mở Start, tệp chương trình và tình trạng thư viện thông thường của D7 trùng khớp trước và sau khi kiểm. Dữ liệu thử dùng thư viện riêng, có mã trong hai hồ sơ trên. [Trước khi chạy](d7-before.json) · [Sau khi chạy](d7-after.json)

# Phương án 100 kiện trên bản Windows 1.5.0-rc.1

Hai bản mở cùng một lần tính đã lưu. Lô gồm 99 kiện cùng loại, một kiện vượt tải và 84 kiện có đáy nằm cao hơn sàn. Cả hai bản đọc đúng mã lần tính `PACK-53256bc9eb30485ab71c8ff9fe96687f`, cùng trạng thái của 100 mã kiện và cùng tọa độ của 99 kiện đã xếp, cùng mã kiểm của phương án và cùng nội dung từng dòng Excel đã đối chiếu với dữ liệu gốc. Mỗi bản cũng chạy phép tính riêng trên đầu vào tương đương để đo thời gian tính. [Hồ sơ D7](d7-100.json) · [Hồ sơ 1.5](d11-100.json)

| Thao tác trên máy phát triển | Bản 1.1 | Bản 1.5 | Ngưỡng đã đặt |
| --- | ---: | ---: | ---: |
| Chạy phép tính qua dịch vụ cục bộ | 2,797 giây | 2,078 giây | ≤ 15 giây |
| Đọc dữ liệu phương án | 1,059 giây | 0,639 giây | ≤ 4 giây |
| Từ bấm mở đến khi bảng kiện sẵn sàng | 2,712 giây | 1,263 giây | ≤ 5 giây |
| Chọn kiện và đọc đúng chi tiết | 229,0 ms | 54,7 ms | ≤ 750 ms |
| Đổi góc và đọc lại điều khiển cùng lựa chọn | 188,3 ms | 29,9 ms | ≤ 750 ms |

Bản 1.5 hiển thị kiện `CT-001-002` ở cao độ 300 mm trên `CT-001-001`. Sau khi chuyển sang hình chiếu bằng, giao diện vẫn nhận diện đúng kiện và lần tính. Thời gian trên là các lần đo đơn qua lối mở Start, gồm cả chi phí tự động hóa Windows. Máy chạy Windows 11 Home Single Language x64 build 26300, Core i5-1240P, 15,7 GiB RAM khả dụng cho hệ điều hành, màn hình 60 Hz qua Intel Iris Xe, có thêm NVIDIA MX570 A. Lần đo dùng DPI 120. [Lần đo 1.1](d7-performance.json) · [Lần đo 1.5](d11-performance.json) · [Hình chiếu bằng](d11-flat-performance.json)

Bản 1.5 đã sửa lỗi cửa sổ trắng trên máy thử bằng cách dùng chế độ vẽ phần mềm riêng trong ứng dụng. Tệp chương trình có SHA-256 `f5f4b3b68917483fade5d700883b4c89e58f1df897841188dc917563a8b6a1cf`. Cùng một thư viện và chương trình trước sửa cho cửa sổ trắng với chế độ mặc định, nhưng đã vẽ được trong thử nghiệm chế độ phần mềm. Sau khi cài bản sửa, ảnh chụp trực tiếp từ cửa sổ Start cho thấy cảnh, bảng, trạng thái và chi tiết. [Bản cài](build.json) · [Ảnh cửa sổ trước sửa](window-default.png) · [Đối chứng phần mềm](window-software.png)

Ở đoạn phát có ít nhất 96 kiện, ảnh cửa sổ bản 1.5 ghi nhận 20 lần hình mặt kiện thay đổi trong 21 ảnh lấy mẫu suốt 1,85 giây ở góc xoay, và 19 lần trong 20 ảnh suốt 1,86 giây ở hình chiếu bằng. Đây là số thay đổi trình lấy mẫu nhìn thấy. Tốc độ khung hình tối đa chưa được đo. Khi kéo bằng chuột, góc thực sự đổi từ 35° tới 54,2°, mã kiện và tọa độ vẫn giữ nguyên sau khi chuyển sang hình chiếu bằng. Bản 1.1 có phản hồi điều khiển và đọc được mã kiện qua Windows, nhưng phép chụp cửa sổ trên máy này cho vùng trắng. Không có số khung hình hiển thị trực tiếp của bản 1.1 để so sánh. [Ảnh góc xoay](D11-dense-0.png) · [Ảnh hình chiếu bằng](D11-dense-1.png) · [Kiểm kéo chuột](d11-camera.json)

Lối mở Start, tệp chương trình và tình trạng thư viện thông thường của D7 trùng khớp trước và sau khi kiểm. Dữ liệu thử dùng thư viện riêng, có mã trong hai hồ sơ trên. [Trước khi chạy](d7-before.json) · [Sau khi chạy](d7-after.json)

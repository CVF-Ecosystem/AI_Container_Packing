# Kiểm dữ liệu ngoại tuyến bằng Docker

Hai lượt chạy dùng image Linux amd64 có sẵn trên máy, Python 3.12.16, ID `sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`. Mỗi container chỉ thấy giao diện mạng nội bộ lo. Các thư viện SQLite và các bộ cài đã giải nén nằm trong /tmp trên RAM. Docker tự xóa container sau mỗi lượt.

| Lượt | Nguồn và đích | Kết quả |
| --- | --- | --- |
| [RC2](docker-offline.json) | Hai thư viện mới, cùng mã RC2 lấy từ bộ cài 1.5.0-rc.2 | Đạt |
| [Chuyển phiên bản](docker-offline-historical.json) | Mã D5 xuất và sao lưu, mã D6 nhập và phục hồi. Cả hai lấy từ gói kiểm thử ngoại tuyến | Đạt |

Từng lượt kiểm mã SHA-256 của bộ cài, gói nhúng, chương trình Windows và từng tệp trong danh mục trước khi chạy phần xử lý dữ liệu bằng Python của Linux. Mỗi ca bắt đầu với hai thư viện trống. Sau khi chuyển lô và khôi phục, bên nhận có ba lô, gồm lô riêng đã tạo trước đó. Nhập lại và khôi phục lại đều bỏ qua dữ liệu trùng. Bản sao lưu hỏng bị từ chối và danh sách lô vẫn như trước. Ba lần tính lịch sử xuất ra Excel khớp dữ liệu mẫu về mã lần tính, phương án, tải trọng và từng dòng kiện (5, 5 và 6 dòng).

Đây là kiểm tra phần xử lý dữ liệu của gói phát hành. Bộ cài Windows, cửa sổ ứng dụng và bộ giải Windows chưa chạy trong Docker. Docker trên máy này báo thiếu thiết bị /dev/kvm khi thử mở nó cho máy ảo. Các phép kiểm giao diện RC2 đã chạy riêng trên Windows.

Để chạy lại từ thư mục dự án trong PowerShell với image đã có trên máy:

```powershell
$root = (Get-Location).Path
$image = 'sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
$script = '/project/docs/reviews/desktop-d11-readiness/compact-rc2/docker-offline.py'
$options = @('--rm','--pull=never','--network','none','--read-only','--user','65534:65534','--cap-drop','ALL','--tmpfs','/tmp:rw,nosuid,nodev,size=768m','--mount',"type=bind,src=$root,dst=/project,readonly")
docker run @options $image python -B $script
docker run @options $image python -B $script --historical
```

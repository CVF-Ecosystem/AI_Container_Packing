# Gói Windows x64 chạy cục bộ

Gói [Container-Lab-MVP-Windows-x64.zip](../../../release/Container-Lab-MVP-Windows-x64.zip) chứa mã ứng dụng, CPython 3.13.12 và PackingSolver 0.1.1373. Cách mở, dừng và giữ dữ liệu nằm trong [hướng dẫn đi kèm](../../../release/DOC-TRUOC-KHI-MO.md). Khi chạy lần đầu, tệp CMD khởi tạo môi trường riêng từ wheel đã kiểm mã băm. Các lần chạy sau dùng cùng môi trường nếu tệp cài đặt đạt kiểm tra. Dữ liệu của người dùng nằm trong `app/local-runs` của thư mục đã giải nén.

## Tái tạo gói

Trong thư mục dự án, dùng đúng bản CPython đã được ghi nhận cho lần đóng gói.

```powershell
$packingPython = 'C:/Users/DELL/AppData/Roaming/uv/python/cpython-3.13.12-windows-x86_64-none/python.exe'
& $packingPython -I -B scripts/package_windows.py
& $packingPython -I -B scripts/package_windows.py --output .cvf/runtime/windows-packaging/rebuild.zip
Get-FileHash -Algorithm SHA256 release/Container-Lab-MVP-Windows-x64.zip,.cvf/runtime/windows-packaging/rebuild.zip
& $packingPython -I -B docs/reviews/windows-offline/check_portable.py
```

Hai lần đóng gói từ đầu vào đã kiểm cho cùng mã SHA-256 `80861800b7f354a7a70528a46c672ef77edad55470a63a860e8709236a41eb3b`, 14.701.641 byte và 657 mục. `PACKAGE-MANIFEST.json` trong ZIP liệt kê từng tệp, kích thước và mã băm, gồm các tệp runtime thực tế được giao. `source_checkout_head` ghi HEAD dùng để truy xuất nguồn tại lúc build. Các mã băm từng tệp nhận diện cả phần mã XLSX đang làm việc ở thời điểm build. Tệp tham chiếu trong gói chỉ gồm fixture và checker mà ứng dụng gọi.

- CPython AMD64 3.13.12, build `20260211`. Mã băm `python.exe` là `54057b04191dfb4a49ad39885adc4deb5963e7df771c011f9f8380ae0fc8484b`, đọc trực tiếp từ runtime local đã được duyệt. Bản phát hành thượng nguồn cho biết nguồn xuất xứ; file archive upstream chưa được đối chiếu với runtime local. [Python Build Standalone 20260211](https://github.com/astral-sh/python-build-standalone/releases/tag/20260211)
- PackingSolver 0.1.1373, wheel `cp312-abi3-win_amd64`, SHA-256 `986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3`. Native `_packingsolver.pyd` SHA-256 `9e3162b29701f5db64cce26d293f3e2b9599d89f9c08f4cff8974ae056f7dc0d`, kiểm trong wheel và sau giải nén vào venv. [PyPI](https://pypi.org/project/packingsolver/0.1.1373/) · [Dependency declarations at publisher commit](https://github.com/fontanf/packingsolver/blob/a0669529ef8f07bd46c69084b484a36e9a7642e0/extern/CMakeLists.txt)
- Giấy phép CPython và Microsoft runtime đi kèm runtime. Thư mục `licenses` chứa MIT của wheel, thông báo của các thư viện truy được từ khai báo build của nhà phát hành và giấy phép tương ứng với thành phần Python đóng gói. [Nguồn và mã băm các thông báo](../../../packaging/licenses/sources.json)

## Bằng chứng chạy trên Windows

[Kết quả smoke](portable-results.json) kiểm toàn bộ tệp giải nén khớp manifest, khởi động từ đường dẫn Unicode với `PATH=C:\WINDOWS\System32`, xác minh Python và module giải trong thư mục giải nén, từ chối Host/Origin khác loopback, dừng cửa sổ lệnh bằng `Ctrl+C` và kiểm tra cổng đã đóng. Một bản giải nén thứ hai dùng hook thử nghiệm để từ chối lời gọi socket Python ngoài loopback. Canary bị chặn trước khi mở kết nối. Run native đã kiểm tra thành công và kết quả lưu mở lại với cùng bytes sau khởi động lại. Bản thứ ba thử wheel sai mã băm và xác nhận không khởi động server.

Thử nghiệm diễn ra trên Windows 11 AMD64, build 26300, với bản giải nén riêng và dữ liệu synthetic. Windows Sandbox và máy Windows thứ hai chưa được thử. Giới hạn egress Python trong smoke không áp dụng cho Winsock được gọi trực tiếp từ mã native; không thay đổi NIC hay firewall của máy đang dùng. Browser loopback và bài thử năm SKU/lô có bằng chứng riêng trong [luồng tích hợp](../xlsx-offline-delivery/).

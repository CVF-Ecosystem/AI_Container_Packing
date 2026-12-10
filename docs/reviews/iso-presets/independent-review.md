# Review độc lập bốn preset container khô

**Chấp nhận C01–C06 trong phạm vi năm carton tổng hợp.** Tôi đối chiếu tiêu chí với mã, bản ghi Edge và tám snapshot native. Kích thước là giá trị tối thiểu của ISO 668:2020. Chiều cao trong lấy chiều cao ngoài danh nghĩa trừ 241 mm. Ứng dụng dùng giả định cửa ở giữa theo chiều ngang và bắt đầu từ mặt sàn. Các nhãn cỡ container không thay mã loại thiết bị hoặc số đo thực tế. [ISO 668:2020, Bảng 2–3](https://cdn.standards.iteh.ai/samples/76912/7354663676144f8ab1a7b57cb573b0a6/ISO-668-2020.pdf#page=10) · [Tiêu chí C01–C06](../../specs/iso-presets-criteria.md)

| Tiêu chí | Kết quả |
| --- | --- |
| C01 | Đạt. Lòng 20DC 5.867 × 2.330 × 2.350 mm, 40DC 11.998 × 2.330 × 2.350 mm, 40HC 11.998 × 2.330 × 2.655 mm và 45HC 13.542 × 2.330 × 2.655 mm. Cửa tham chiếu rộng 2.286 mm, cao 2.261 mm với DC và 2.566 mm với HC. Trường tải ban đầu để trống, và snapshot lưu trạng thái chưa đo container thực tế. |
| C02 | Đạt. Có tám Run ID riêng cho bốn preset trên desktop và viewport điện thoại. Từng certificate có một bin và năm kiện hướng XYZ. Kích thước bin, tải nhập 1.000 kg, hash đầu vào và snapshot khớp. Bố trí xếp chồng khác nhau giữa một số lần chạy. |
| C03 | Đạt. Tính lại độc lập cả tám Plan, gồm hash Job/Plan, UID, khối lượng 54 kg, tư thế, biên, khe hở, tiếp xúc thân và tải phía trên. Kết quả khớp 11 trạng thái PASS. Kiểm tra cục bộ riêng thêm đầu vào rỗng, bằng 0, âm, quá độ chính xác, không hữu hạn và định dạng có số 0 đứng đầu. Ca 50 kg bị chặn trước khi gọi solver trên cả bốn preset. |
| C04 | Đạt. CSV khớp tọa độ, kích thước, hướng, khối lượng, lô, preset và danh tính Run/Plan trong JSON. Đổi preset hoặc payload ẩn kết quả đang mở. Cảnh báo đường đưa hàng chưa được kiểm tra vẫn hiện cạnh nút phát lại. |
| C05 | Đạt. Bài kiểm giao diện mở lại mỗi preset sau khi khởi động máy chủ mới, phục hồi đúng Run ID, preset và payload từ snapshot. Tôi đối chiếu byte snapshot cũ với tệp xuất phiên trước. Bài kiểm vẫn mở được bản cũ và từ chối JSON đã đổi tọa độ. |
| C06 | Đạt. Bản ghi Edge có tám lần giải, các ca payload và thao tác mở lại. Hai ảnh sau tính cho 20DC hiện đầy đủ kích thước, cảnh, chi tiết kiện và cảnh báo. Viewport điện thoại là mô phỏng trên Edge Windows. |

| Bằng chứng | Tệp |
| --- | --- |
| Chạy từ giao diện Windows | [Lệnh kiểm](check_flow.py) · [Tám kết quả](results.json), SHA-256 `b1b13ea863c81b54d4d5f735e94a66e3516622c8464d47e9eeaf9b98fd631c6e` |
| Bản xuất | [20DC](20DC.json) · [40DC](40DC.json) · [40HC](40HC.json) · [45HC](45HC.json) |
| Màn hình Edge | [Desktop trước](desktop-before.png) · [Desktop sau](desktop-after.png) · [Điện thoại trước](phone-before.png) · [Điện thoại sau](phone-after.png) |
| Phiên bản mã | `container_app.py` SHA-256 `f804f07846e349ffdc8a3c7a3dd2e0786e92acb573fa38763fb177d5e55349a5`, `index.html` SHA-256 `809a800738a2dd97f32d1f79d34332dd43e73be8b90ebc53835bba575b2d0ab0`, `viewer.html` SHA-256 `7865aa6da59ffaee425ac4eabebc142caf858f4f89ff5566deb5b47de77ea867` |

Payload thử 1.000 kg là dữ liệu nhập cho phép thử. Mở lại yêu cầu snapshot còn lưu tại cùng bản cài đặt. Kiểm chứng container thực, thao tác đưa hàng qua cửa, hàng ngoài bộ thử và pilot hiện trường cần bằng chứng riêng.

Ký xác nhận bằng văn bản, /s/ Sol, reviewer độc lập, 10/12/2026.

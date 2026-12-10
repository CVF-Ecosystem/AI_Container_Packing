# AI Container Packing MVP

Repo phát triển ứng dụng Windows xếp carton trong một container khô. Bắt đầu từ [kế hoạch MVP](docs/roadmaps/KE_HOACH_MVP.md) và [bàn giao đang hoạt động](CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md).

**Chạy trên Windows.** Mở [Mo-ung-dung.cmd](app/Mo-ung-dung.cmd), chọn **20DC, 40DC, 40HC hoặc 45HC**, nhập tải hàng cho phép bằng kg rồi bấm **Tính phương án**. Ứng dụng dùng kích thước lọt lòng tối thiểu theo ISO 668:2020. Có thể dùng năm carton mẫu hoặc chọn **Tự nhập hàng** để khai từ 1 đến 100 kiện vào một container. Tải cho phép lấy từ thiết bị được cấp. Để thử bằng dữ liệu giả lập, có thể nhập 1000 kg hoặc thử ca vượt tải với 50 kg. [Nguồn kích thước](docs/specs/iso-presets-criteria.md)

Chọn kiện để xem vị trí và hướng xếp. Xuất CSV để lấy tọa độ, xuất JSON để mở lại đúng lần chạy. Mở lại cần bản ghi tương ứng trong `app/local-runs` trên cùng máy. Đóng cửa sổ lệnh để dừng ứng dụng. Máy này dùng môi trường cục bộ tại `.cvf/runtime/m1-native/venv`. [Kết quả kiểm tra trên Edge](docs/reviews/iso-presets/results.json)

Khi tự nhập hàng, khai SKU, lô, số lượng, kích thước phủ bì, khối lượng và tải cho phép đặt lên mỗi kiện. Để trống tải phía trên nghĩa là chưa biết và phương án chưa đủ dữ liệu để xác nhận; nhập 0 để khai không cho đặt hàng lên trên. Chức năng nhập đã được review kỹ thuật trong phạm vi kiểm thử nêu tại [biên bản](docs/reviews/editable-cargo/independent-review.md); hồ sơ đóng việc còn đang hoàn thiện. Hoạt cảnh chỉ minh họa thứ tự hiển thị, đường đưa hàng thực tế và sức bền carton chưa được kiểm chứng. [Bằng chứng giao diện](docs/reviews/editable-cargo/results.json)

**Cách làm việc.** Mở repo này bằng [tệp workspace](../AI_Container_Packing_MVP.code-workspace). Agent đọc [hướng dẫn dự án](AGENTS.md), [trạng thái](CVF_SESSION/ACTIVE_SESSION_STATE.json) và [policy](.cvf/policy.json). Từ gốc repo, chạy `python ../Check-CVF-Project-Activation.py --project .` để đối chiếu chính sách với bản Core đã ghim. Chỉ triển khai hành động có phạm vi và bằng chứng tương ứng.

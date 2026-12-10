# AI Container Packing MVP

Repo phát triển ứng dụng Windows xếp carton trong một container khô. Bắt đầu từ [kế hoạch MVP](docs/roadmaps/KE_HOACH_MVP.md) và [bàn giao đang hoạt động](CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md).

**Chạy trên Windows.** Mở [Mo-ung-dung.cmd](app/Mo-ung-dung.cmd), chọn **20DC, 40DC, 40HC hoặc 45HC**, nhập tải hàng cho phép bằng kg rồi bấm **Tính phương án**. Ứng dụng dùng kích thước lọt lòng tối thiểu theo ISO 668:2020 và xếp năm carton mẫu, tổng 54 kg, vào một container. Tải cho phép lấy từ thiết bị được cấp. Để thử bằng dữ liệu giả lập, có thể nhập 1000 kg hoặc thử ca vượt tải với 50 kg. [Nguồn kích thước](docs/specs/iso-presets-criteria.md)

Chọn kiện để xem vị trí và hướng xếp. Xuất CSV để lấy tọa độ, xuất JSON để mở lại đúng lần chạy. Mở lại cần bản ghi tương ứng trong `app/local-runs` trên cùng máy. Đóng cửa sổ lệnh để dừng ứng dụng. Máy này dùng môi trường cục bộ tại `.cvf/runtime/m1-native/venv`. [Kết quả kiểm tra trên Edge](docs/reviews/iso-presets/results.json)

Các kết quả hiện dùng danh sách năm kiện mẫu. Hoạt cảnh minh họa thứ tự hiển thị, đường đưa hàng thực tế chưa được kiểm chứng.

**Cách làm việc.** Mở repo này bằng [tệp workspace](../AI_Container_Packing_MVP.code-workspace). Agent đọc [hướng dẫn dự án](AGENTS.md), [trạng thái](CVF_SESSION/ACTIVE_SESSION_STATE.json) và [policy](.cvf/policy.json). Từ gốc repo, chạy `python ../Check-CVF-Project-Activation.py --project .` để đối chiếu chính sách với bản Core đã ghim. Chỉ triển khai hành động có phạm vi và bằng chứng tương ứng.

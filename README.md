# AI Container Packing MVP

Repo phát triển ứng dụng Windows xếp carton trong một container khô. Bắt đầu từ [kế hoạch MVP](docs/roadmaps/KE_HOACH_MVP.md) và [bàn giao đang hoạt động](CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md).

**Hiện trạng.** Luồng thử cục bộ đã được review độc lập cho hai ca tổng hợp; hồ sơ công việc còn ở bước review và chưa kết thúc. Trên Windows, người dùng chọn Job mẫu, chạy solver cho một container, xem phương án 3D, phát lại từng kiện, xuất JSON/CSV và mở lại lần chạy đã lưu trên cùng máy. Job mẫu gồm năm kiện tổng 54 kg; trường hợp thử tải 50 kg báo không thể đóng đủ. [Review độc lập](docs/reviews/m1-integration/independent-review.md) · [Kết quả kiểm tra giao diện](docs/reviews/m1-integration/results.json) · [Kết quả solver ban đầu](docs/reviews/m1-native-probe.md).

**Mở bản thử trên máy này.** Chạy [Mo-ung-dung.cmd](app/Mo-ung-dung.cmd); cửa sổ lệnh sẽ mở địa chỉ `127.0.0.1` trên trình duyệt. Chọn ca mẫu, bấm **Tính phương án**, rồi chọn kiện và điều khiển phát lại. Đóng cửa sổ lệnh để dừng ứng dụng. Bản thử dùng môi trường solver đã cài riêng tại `.cvf/runtime/m1-native/venv`; nếu thư mục đó không có, cần chuẩn bị lại môi trường trước khi chạy.

Phạm vi hiện chỉ hỗ trợ Job tổng hợp năm kiện đã xác định và biến thể thử tải thấp; không nhận các Job tùy ý. Mở lại JSON yêu cầu bản ghi lần chạy tương ứng còn lưu trong `app/local-runs` trên cùng máy. Thứ tự phát lại chỉ để trình bày; đường đưa hàng, sức bền carton thật và an toàn vận chuyển chưa được xác nhận. Đây chưa phải bản nghiệm thu sản phẩm hoặc pilot thực địa. Gói bàn giao gốc được giữ trong [reference/handoff-v4.3.1](reference/handoff-v4.3.1/README.md).

**Cách làm việc.** Mở repo này bằng [tệp workspace](../AI_Container_Packing_MVP.code-workspace). Agent đọc [hướng dẫn dự án](AGENTS.md), [trạng thái](CVF_SESSION/ACTIVE_SESSION_STATE.json) và [policy](.cvf/policy.json). Từ gốc repo, chạy `python ../Check-CVF-Project-Activation.py --project .` để đối chiếu chính sách với bản Core đã ghim. Chỉ triển khai hành động có phạm vi và bằng chứng tương ứng.

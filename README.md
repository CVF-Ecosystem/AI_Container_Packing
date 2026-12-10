# AI Container Packing MVP

Repo phát triển ứng dụng Windows xếp carton trong một container khô. Bắt đầu từ [kế hoạch MVP](docs/roadmaps/KE_HOACH_MVP.md) và [bàn giao đang hoạt động](CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md).

**Hiện trạng.** Dự án đang tiếp nhận yêu cầu. Gói v4.3.1 được lưu nguyên bản trong [reference/handoff-v4.3.1](reference/handoff-v4.3.1/README.md). Nghiệp vụ đầu tiên là xếp 5 kiện bắt buộc, 2 lô cùng SKU, tổng 54 kg. Các ca DataMock trong gói là dữ liệu kiểm thử hình học. Solver đã xếp đủ 5/5 kiện trên Windows, gồm ba kiện trên sàn và hai kiện ở tầng trên. Cả 11 phép kiểm bắt buộc đều đạt. Bước tiếp theo là nối cùng phương án vào viewer, xuất và mở lại. [Kết quả chạy thử](docs/reviews/m1-native-probe.md)

**Cách làm việc.** Mở repo này bằng [tệp workspace](../AI_Container_Packing_MVP.code-workspace). Agent đọc [hướng dẫn dự án](AGENTS.md), [trạng thái](CVF_SESSION/ACTIVE_SESSION_STATE.json) và [policy](.cvf/policy.json). Từ gốc repo, chạy `python ../Check-CVF-Project-Activation.py --project .` để đối chiếu chính sách với bản Core đã ghim. Chỉ triển khai hành động có phạm vi và bằng chứng tương ứng.

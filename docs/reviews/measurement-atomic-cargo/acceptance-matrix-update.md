# Bổ sung ma trận A01–A21 sau bước measurement và atomic cargo

Đối chiếu bản [ma trận trước](../xlsx-offline-delivery/acceptance-matrix.md); các kết quả dưới đây chỉ thay đổi phạm vi được kiểm và không viết lại bằng chứng đã ký. Gói được thử SHA-256 `9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85`, trên cùng máy Windows x64, dữ liệu synthetic.

| Tiêu chí | Kết quả bổ sung và giới hạn |
| --- | --- |
| A03 | Dự phòng X/Y tách BODY và nguồn đo, được kiểm theo ca finite. Không hỗ trợ reserve Z trong profile này. Xem review độc lập và `results.json`. |
| A07/A09 | Partial có required/optional, kết quả chỉ hợp lệ nếu đủ required; evidence runtime cụ thể và giới hạn khả năng trong review độc lập. Không hứa tối ưu. |
| A14 | Job JSON lưu trước Plan, result XLSX/CSV/JSON và reopen finite; dữ liệu lịch sử vẫn cần snapshot tương ứng trong bản cài cục bộ. `results.json`, `portable-results.json`. |
| A15/A16 | Gói giải nén cùng host chạy 5 SKU/10 kiện, desktop/phone, thời gian và working set sau kết quả tại `representative/representative-results.json`. Worker peak, người dùng thực, máy thứ hai và ngắt mạng toàn OS chưa thử. Không gán SLA. |
| A17 | Companion chọn từ quan sát synthetic, ghi selection và mapping Job; `measurements.md`, `portable-results.json`. Chưa có đo carton thực hay khẳng định đại diện thống kê. |
| A18 | NOT_RUN cho hiệu chỉnh và ca kiểm chứng thực; là công việc pilot về sau. |
| A19 | Workbook dùng UID/source và feedback riêng; phản hồi/quan sát hiện trường thật chưa chạy. |
| A21 | Shared active Job CAS tuple và conflict theo các ca được kiểm, gồm hai caller và GUI; không tự suy bảo đảm nhiều máy hay distributed storage. `results.json`, `portable-results.json` và review độc lập. |

Các tiêu chí khác giữ trạng thái và giới hạn ở ma trận trước. Chấp nhận nội bộ chỉ theo bằng chứng của nhóm phát triển; pilot M3, thiết bị thật và Windows máy thứ hai là việc riêng.

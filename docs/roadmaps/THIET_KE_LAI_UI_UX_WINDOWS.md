# Kế hoạch thiết kế lại Container Lab Desktop

Ngày 11/12/2026. Phạm vi đề xuất là ứng dụng Windows chạy ngoại tuyến. Mốc xuất phát là bản nội bộ 1.0.0-rc.1. Tài liệu này mô tả công việc sắp làm.

## Vấn đề cần giải quyết

Ảnh hiện tại cho thấy 5/5 kiện đã xếp nhưng hình chiếu bằng chỉ lộ bốn hình chữ nhật. Kiện STACK-B-002 nằm trên STACK-A-001 ở cao độ 300 mm. Người xem phải dò bảng tọa độ mới nhận ra tầng thứ hai. Cửa sổ kết quả nổi trên màn hình nhập liệu, trong khi bộ chọn so sánh, mã lần tính và bảng chi tiết cùng tranh chỗ với hình. Trong mã hiện tại, ResultWindow mở cửa sổ riêng và vẽ các mặt chiếu bằng Canvas.

## Tham khảo trước khi dựng nguyên mẫu

**Nguồn tham khảo về desktop từ CVF gốc.** Đã đọc mục “Desktop UI: MUST” trong `docs/reference/agent_system_skills/packages/cvf-engineering-frontend-ui/SKILL.md`, chỉ mục `docs/reference/agent_system_skills/ui_ux_reference_pack/README.md` v0.1 và phần bảng dữ liệu của `DESIGN.md` tại bản CVF gốc `0d4a897c0`. Bản Core ghim của dự án là `0daaeb87`. Đây là đối chiếu tài liệu. Riêng nhánh evondevKit đã đọc mục “Danh sách rỗng” trong `skills/ui-ux/references/layouts/app.md` tại `a3669b675f1810c2284001f1765501f3f3d16db1`.

- Ở thư viện mới, hiện **Tạo lô**. Khi tìm kiếm không có kết quả, giữ nguyên từ khóa, hiện **Xóa bộ lọc** và đưa con trỏ về ô tìm kiếm. Khi bảng làm mới, giữ dòng đang chọn nếu kiện đó vẫn còn.
- Trước khi dựng cảnh, đặc tả riêng trạng thái đang tính, chưa có phương án đạt, có phương án và lỗi mở kết quả. Mỗi trạng thái có thông báo tiếng Việt và một hành động chính phù hợp. Khi chuyển từ danh sách sang mô hình hoặc quay lại bằng bàn phím, người dùng thấy rõ vị trí đang được chọn.
- Khi kiểm bước 5, mở bản Windows ở kích thước cửa sổ nhỏ nhất được hỗ trợ tại từng mức DPI đã chọn. Kiểm nút bị cắt, thứ tự Tab, vị trí chọn sau khi đóng bảng chi tiết và đối chiếu mã kiện, kích thước, tọa độ trên màn hình với từng ô Excel của cùng lần tính.

Ngày 11/12/2026. Nhóm đối chiếu hình minh họa và hướng dẫn công khai của ba sản phẩm. Các quyết định dưới đây sẽ được thử với hồ sơ năm kiện trên máy Windows.

| Nguồn | Chi tiết quan sát được | Cách áp dụng cho Container Lab |
| --- | --- | --- |
| EasyCargo | Hình chụp đặt các khối hàng có màu cạnh danh sách. Người dùng có thể chọn từ danh sách để tìm kiện, xoay và đổi góc nhìn. | Cho phép tìm đúng mã kiện từ danh sách và đưa nó vào giữa khung nhìn. Dùng thêm đường viền để nhận biết kiện được chọn. [Hình minh họa, trang 2](https://www.easycargo3d.com/wp-content/uploads/2026/02/EasyCargo-Container-and-truck-load-planning-leaflet-A4-2026-EN.pdf#page=2) · [Cách điều khiển](https://help.easycargo3d.com/article/12/4-how-can-i-check-the-3d-load-plan-) |
| Goodloading | Có tùy chọn hiện tên kiện khi trỏ chuột, làm nổi kiện từ danh sách và thêm bóng đổ. | Giữ nhãn cố định cho kiện đang chọn, dùng bóng tiếp xúc nhẹ và các mặt sáng tối để đọc được chỗ hai kiện chồng lên nhau. [Minh họa và tùy chọn hiển thị](https://www.goodloading.com/en/manual/additional-features-in-the-top-panel/load-settings/) |
| SketchUp | Có góc nhìn chuẩn, phép chiếu song song và mặt cắt để xem phần bên trong mô hình. | Mặc định dùng góc chéo, đánh dấu phía cửa. Dùng hình chiếu song song cho nút Từ cửa và Từ trên. Thanh cắt ngang ghi cao độ bằng mm, có nút Khôi phục toàn cảnh. [Góc nhìn](https://help.sketchup.com/en/sketchup/viewing-model) · [Mặt cắt](https://help.sketchup.com/sv/extending-sketchup/analysis-viewer) |

Thử hai cách đóng khung ban đầu trên cùng lô 20DC. Góc toàn container cho biết phần sàn còn trống. Góc tập trung vào cụm hàng giúp nhìn thấy kiện cao 300 mm trong container dài 5.867 mm. Cho người kiểm xác định đầu cửa, chỉ kiện trên cùng và chọn lại nó từ danh sách. Ưu tiên góc thể hiện được cả ba việc ở độ phân giải laptop. Khi cắt để lộ tầng dưới, ghi rõ cao độ cắt và giữ tổng số kiện của lần tính ở thanh trạng thái.

## Chọn ý tưởng và đóng góp lại cho gói CVF

Gói UI/UX của CVF là nguồn tham khảo tùy chọn. Nhóm chọn hoặc kết hợp ý tưởng theo thao tác người dùng cần hoàn thành và kết quả quan sát trên Container Lab. Ví dụ, với hai kiện chồng nhau, thử kết hợp thao tác chọn mã từ danh sách của EasyCargo, đường viền và nhãn theo ngữ cảnh lấy cảm hứng từ Goodloading, cùng góc nhìn hoặc mặt cắt tham khảo từ SketchUp. Ghi lại người xem chỉ đúng kiện trên cùng hay không, có đọc đúng cao độ không và phải đổi góc bao nhiêu lần.

Sau khi kiểm nguyên mẫu, người điều phối đối chiếu phát hiện với nội dung gói hiện có. Nếu có điểm mới dùng được cho ứng dụng khác, ghi tình huống, cách đã thử, kết quả và giới hạn vào [hồ sơ bài học của dự án](../reviews/learnings/README.md), kèm đề xuất cụ thể cho người duy trì gói. Ví dụ có thể đề xuất cách giữ liên kết giữa dòng đang chọn và vật thể bị che trong cảnh 3D. Đây hiện là giả thuyết để thử. Ghi riêng quyết định tiếp nhận và phiên bản gói có thay đổi khi có phản hồi.

## Bố cục đích

Ứng dụng dùng một cửa sổ chính. Từ **Thư viện lô**, người dùng mở lô để vào **Nhập hàng**. Sau khi tính, ứng dụng chuyển đến **Phương án xếp** của đúng lần tính. Quay lại nhập liệu giữ nguyên lô và bản nháp. Khi dữ liệu thay đổi, kết quả cũ hiện nhãn “Phương án của bản đã lưu trước”.

| Vùng của màn hình Phương án xếp | Nội dung và tương tác |
| --- | --- |
| Thanh trên | Tên lô, loại container, số kiện đã xếp/tổng, kiện bắt buộc còn ngoài, tải đã dùng/giới hạn và nút Xuất Excel. Hiển thị ngày giờ và phiên bản đầu vào. Mã lần tính đầy đủ nằm trong chi tiết. |
| Trung tâm | Mô hình chiếm khoảng 60–70% chiều rộng khi đủ chỗ. Góc nhìn ban đầu từ phía cửa, mái mở, vách gần ẩn, sàn và đầu cửa có dấu nhận biết. Dựng từng kiện từ tọa độ và kích thước sau xoay của lần tính đã lưu. |
| Bên trái | Danh sách kiện, tìm theo mã/SKU, lọc Đã xếp, Còn ngoài hoặc Bắt buộc. Chọn kiện làm nổi nó trong mô hình. Kiện còn ngoài xuất hiện trong danh sách cùng lý do đã biết. |
| Bên phải | Chi tiết kiện đang chọn gồm mã, SKU, kích thước, khối lượng, trạng thái bắt buộc và cao độ đáy. Chọn trên hình cập nhật cùng một mục trong danh sách. Trạng thái có cả chữ hoặc ký hiệu để đọc được khi thiếu màu. |
| Dưới mô hình | Xoay bằng kéo, thu phóng, góc Từ cửa, Từ trên, Về góc ban đầu và mặt cắt theo độ cao. Có nút thao tác bằng bàn phím. Bảng tọa độ chỉ mở khi cần. |

Ở cửa sổ hẹp, chi tiết kiện chuyển xuống ngăn dưới, danh sách có thể thu gọn. Khi so sánh hai lần tính, hiển thị ngày giờ và phiên bản của mỗi bên. Cửa sổ rộng dùng hai góc nhìn đồng bộ, cửa sổ hẹp chuyển A/B ở cùng góc nhìn. Mỗi lệnh xuất gắn với lần tính đang chọn.

## Thứ tự thực hiện

Ước lượng dưới đây tính theo ngày công phát triển và kiểm tra, cần cập nhật sau nguyên mẫu. Nhóm phát triển dùng dữ liệu mẫu tới hết bước 5.

| Bước | Đầu ra, người phụ trách | Điều kiện chuyển bước |
| --- | --- | --- |
| 1 · Nguyên mẫu kết quả (2–3 ngày công) | Người thiết kế giao diện dựng bố cục và người phát triển 3D tạo cảnh tương tác bằng WPF Viewport3D, dùng đúng hồ sơ 5 kiện trong ảnh. | Mở mặc định thấy bốn kiện ở sàn và một kiện ở tầng trên. Bấm kiện trên cùng đọc được STACK-B-002, đáy 300 mm. Xoay, lọc độ cao và đặt lại góc nhìn dùng được trên máy chạy offline. |
| 2 · Thư viện và điều hướng (2–3 ngày công) | Người phát triển giao diện tách danh sách lô khỏi vùng làm việc, làm rõ tên lô, trạng thái bản nháp và thao tác chính. Đưa sao lưu, phục hồi và trợ giúp vào các vị trí có nhãn. | Mở lại lô cũ, qua lại giữa nhập hàng và kết quả, tìm lại đúng lô và lần tính. Khi rời bản nháp đang sửa, ứng dụng cho phép lưu hoặc quay lại. |
| 3 · Nhập và sửa kiện (2–3 ngày công) | Người phát triển giao diện gom thông số container thành một nhóm, bảng hàng có đơn vị ở đầu cột. Đặt lỗi ngay tại dòng, ô và trường cần sửa. | Tạo lô, nhập CSV hoặc dán bảng, tìm và sửa dòng sai, đánh dấu kiện bắt buộc, lưu rồi tính được bằng bàn phím. Dữ liệu đã nhập còn nguyên sau một lần nhập lỗi. |
| 4 · Tích hợp kết quả, lịch sử và xuất (3–5 ngày công) | Người phát triển 3D nối cảnh với kết quả đã lưu, đồng bộ danh sách và bảng chi tiết, bổ sung so sánh và xuất Excel. | Kiểm dữ liệu cũ, kiện chồng, kiện có kích thước sau xoay, xếp một phần, kiện bắt buộc còn ngoài và lần tính chưa có phương án đạt. Đối chiếu mã, tọa độ và kích thước với Excel. Kết quả không đạt hiển thị rõ trạng thái và khóa xuất. |
| 5 · Kiểm bản cài (2–3 ngày công) | Người kiểm độc lập dùng bản đóng gói, mở thư viện D6 có sẵn, phục hồi bản sao và chạy lại các ca trên. | Ở 1366×768 và 1920×1080, thử tỷ lệ hiển thị 100% và 125%, đọc được trạng thái và dùng được nút chính. Với 100 kiện, đo thời gian mở, chọn và xoay trên máy kiểm, ghi cấu hình và lỗi hình. Thử chuyển sang hình chiếu 2D nếu máy không dựng được 3D. Lưu ảnh và kết quả đối chiếu. |

Người điều phối rà kết quả sau từng bước. Ưu tiên sửa ngay nếu mô hình vẽ sai kiện, chọn nhầm lần tính hoặc che trạng thái kiện bắt buộc. Tổng dự kiến **11–17 ngày công**. Phần ứng dụng tái sử dụng bộ tính, thư viện lô và bộ xuất Excel hiện có. Việc thay đổi thuật toán xếp hoặc mô phỏng đường đưa hàng qua cửa cần quyết định phạm vi riêng.

## Ý kiến đánh giá độc lập trước khi triển khai

Kế hoạch đủ để thử nguyên mẫu. Người đánh giá đề nghị kiểm một luồng hoàn chỉnh trên màn hình kết quả trước khi mở rộng sang thư viện và nhập hàng.

1. Dựng cảnh từ một lần tính D6 đã lưu. Chọn kiện tầng trên, đóng và mở lại kết quả, rồi xuất Excel. Đối chiếu mã lần tính, mã kiện, tọa độ và kích thước sau xoay.
2. Kiểm ba ca gồm xếp đủ 5/5 có kiện chồng, xếp 2/3 có kiện còn ngoài và chưa có phương án đạt. Khi cắt theo cao độ, hiện riêng tổng đã xếp và số kiện đang hiển thị. Cho đưa kiện đang bị che vào tầm nhìn từ danh sách. [Ca kiểm trên bản D6](../reviews/desktop-d6/ui-flow.json)
3. So góc toàn container với góc gần cụm hàng ở 1366×768 và tỷ lệ Windows 125%. Người kiểm thử cùng thao tác trên D6 và nguyên mẫu. Ghi độ chính xác, thời gian và số lần đổi góc khi tìm kiện STACK-B-002, đọc cao độ đáy 300 mm và xuất đúng lần tính. Chốt bố cục và cập nhật ước lượng sau bài thử này.

## Đánh giá sau khi giao bản nội bộ

Mời 5 người mới tự mở lô, sửa một dòng lỗi, chỉ ra kiện ở tầng trên, giải thích một kiện còn ngoài và xuất đúng phương án. Mục tiêu đề xuất là ít nhất 4/5 người hoàn tất không cần hướng dẫn miệng. Ghi thời gian, bước mắc và trường hợp hiểu sai. Nhóm tự kiểm bản cài trước khi mời người dùng.

Việc kiểm trên máy Windows sạch thứ hai theo [lộ trình Windows](LO_TRINH_UNG_DUNG_WINDOWS.md) vẫn cần thực hiện. [Biên bản D6](../reviews/desktop-d6/independent-review.md) là mốc đối chiếu chức năng trước khi thay giao diện.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/roadmap-coverage-criteria.md",
    "heading": "## UX redesign milestones",
    "sha256": "672352b12ea9db7c59e38784f4dbad4be2a0e8d44d3f636d957e40fab43dbaa9"
  },
  "milestone": {
    "id": "ROADMAP_UX",
    "consumer": "Windows container planning team",
    "outcome": "Readable interactive offline Windows container planning workspace",
    "checkpoint": {
      "trigger": "Evidence for each outcome is independently reviewed",
      "owner": "Local project owner",
      "decision": "Evaluate outcome and preserve remaining work"
    }
  },
  "phase": "PLAN",
  "action": {
    "kind": "PLAN",
    "selected": [],
    "owner": "Local orchestrator",
    "output": "Project roadmap and bounded work orders",
    "budgetMinutes": 120,
    "stop": "Stop at an unapproved external or scope boundary",
    "next": "Select and admit the next bounded action"
  },
  "rows": [
    {
      "id": "U1",
      "state": "NOT_STARTED",
      "gap": "Interactive five-carton scene and inspection of the upper carton.",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "U2",
      "state": "NOT_STARTED",
      "gap": "Library and navigation across draft and saved result.",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "U3",
      "state": "NOT_STARTED",
      "gap": "Keyboard cargo entry with local validation and error recovery.",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "U4",
      "state": "NOT_STARTED",
      "gap": "Saved-result visualization, comparison and matching Excel export.",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "U5",
      "state": "NOT_STARTED",
      "gap": "Installed regression, readability and performance verification.",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Roadmap planning and evidence reconciliation remain open",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Broader product and field work remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

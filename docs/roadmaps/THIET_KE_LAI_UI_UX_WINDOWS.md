# Kế hoạch thiết kế lại Container Lab Desktop

Ngày 11/12/2026. Lộ trình đi từ bản Windows nội bộ 1.0.0-rc.1 đến bản 1.5.0-rc.2. Các đề xuất ban đầu và cách kiểm được giữ bên dưới để đối chiếu.

**Đã nghiệm thu 5/5 mục UI/UX Windows.** Chủ dự án đã duyệt phép thử cửa sổ ở 150% cho mục kiểm bản cài. [Quyết định nghiệm thu](../reviews/desktop-d11-readiness/compact-rc2/nghiem-thu-ui-ux.md)

**Bản bàn giao trên máy phát triển:** [Bộ cài RC2, hướng dẫn và hai lô mẫu](../../release/desktop-d11/Container-Lab-1.5.0-rc.2-Windows-x64.zip). Hai mẫu đã nhập được từ gói giải nén vào thư viện trống. RC2 đạt 5/6 cấu hình vật lý, cùng cửa sổ hẹp và tương phản cao. Tại 1366 × 768 Windows trả về 120 DPI. Cửa sổ tương đương ở đúng 144 DPI đã đạt; tiêu chí vật lý gốc còn mở. [Số đo RC2](../reviews/desktop-d11-readiness/compact-rc2/independent-display-matrix.json) · [Biên bản bàn giao](../reviews/desktop-d11-readiness/compact-rc2/local-handover-review.md)

## Kết quả trên bản Windows

| Phần việc | Kết quả đã quan sát |
| --- | --- |
| Xem phương án | Chọn được kiện tầng trên bằng hình hoặc bảng, đọc đúng cao độ đáy 300 mm và kiện đỡ. Có thể phát lại, xoay bằng chuột, chuyển sang hình chiếu từ cửa hoặc từ trên. [Kiểm phương án](../reviews/desktop-d7-result/independent-review.md) · [Kiểm camera](../reviews/desktop-d10-comparison/installed-camera.json) |
| Thư viện | Tìm và mở lô bằng bàn phím, quay về đúng bản nháp và lần tính. Khi đổi lô, ứng dụng cho lưu, bỏ thay đổi hoặc quay lại. [Kiểm thư viện](../reviews/desktop-d8-library/independent-review.md) |
| Nhập hàng | Nhập CSV, Excel hoặc dán bảng. Trong ca sai số lượng ở C3, dữ liệu cũ được giữ nguyên. Sau khi sửa, bản đã lưu tính được 100/100 kiện. [Kiểm nhập hàng](../reviews/desktop-d9-cargo/independent-review.md) |
| So sánh | Hai lần tính cùng lô dùng chung hướng nhìn. Có thể thấy kiện chỉ xuất hiện ở một bên, kiện còn ngoài và lần tính chưa có phương án. Từng tệp Excel khớp mã kiện và vị trí của đúng lần tính. [Kiểm so sánh](../reviews/desktop-d10-comparison/independent-review.md) |
| Bản cài 1.5 | Ở ca 100 kiện, trong đó 99 kiện xếp được, cửa sổ sẵn sàng cho chọn kiện sau 1,263 giây. Bản sửa đã hiện hình và bảng trong cửa sổ Windows thông thường. [Ảnh thực tế](../reviews/desktop-d11-readiness/D11-dense-0.png) · [Số đo](../reviews/desktop-d11-readiness/performance.md) |

**Bản sửa 1.5.0-rc.2.** Ở cửa sổ thấp, hình kiện nằm ngay dưới nút phát và dòng lưu ý. Nhóm đặt kích thước cửa sổ trước khi mở phương án rồi chụp ảnh trước thao tác cuộn. Cả hai mức phóng Windows 125% và 150% đều hiện cụm kiện ngay khi mở. [Ảnh cửa sổ ở 150%](../reviews/desktop-d11-readiness/compact-rc2/compact-144dpi-first-open.png) · [Số đo từ bản đã cài](../reviews/desktop-d11-readiness/compact-rc2/installed-native.json)

Bản RC2 mở phương án 100 kiện đến khi chọn được kiện trong 0,943 giây ở góc nhìn 3D và 0,965 giây ở hình chiếu bằng trên máy phát triển. Hai tệp Excel xuất từ màn hình so sánh khớp hai lần tính đã lưu. Khi dừng bộ giải, bản nháp và lịch sử vẫn nguyên vẹn. [Kiểm tra bổ sung trên RC2](../reviews/desktop-d11-readiness/compact-rc2/supplemental-review.md)

**Phạm vi kiểm bản 1.5.0-rc.1.** Cửa sổ thực đã qua kiểm ở 1366×768 với tỷ lệ 100% và 125%, và 1920×1080 với tỷ lệ 100%, 125% và 150%. Ca tương phản cao và cửa sổ hẹp 890,4×447,2 đơn vị bố cục cũng đã chạy được. Riêng ở 1366×768 khi yêu cầu 150%, Windows của máy thử trả về 120 DPI, tương ứng 125%. Nhóm giữ ca 144 DPI mở cho một màn hình Windows hỗ trợ tổ hợp này. Việc kiểm bộ cài trên máy Windows sạch, ngắt mạng vẫn thuộc lộ trình Windows trước đó. [Kết quả từng cấu hình](../reviews/desktop-d11-readiness/independent-display-matrix.json) · [Biên bản bản cài](../reviews/desktop-d11-readiness/independent-review.md)

## Vấn đề cần giải quyết

Ảnh lúc bắt đầu lộ trình cho thấy 5/5 kiện đã xếp nhưng hình chiếu bằng chỉ lộ bốn hình chữ nhật. Kiện STACK-B-002 nằm trên STACK-A-001 ở cao độ 300 mm. Người xem phải dò bảng tọa độ mới nhận ra tầng thứ hai. Cửa sổ kết quả nổi trên màn hình nhập liệu, trong khi bộ chọn so sánh, mã lần tính và bảng chi tiết cùng tranh chỗ với hình. Trong mã hiện tại, ResultWindow mở cửa sổ riêng và vẽ các mặt chiếu bằng Canvas.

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

Trong lần kiểm bản 1.5, dữ liệu và điều khiển của cửa sổ vẫn phản hồi khi phần hình lên trắng. Sau khi so sánh cùng bản cài ở hai chế độ vẽ, nhóm đã sửa lỗi trong ứng dụng và lưu bài học về cách kiểm ảnh cửa sổ thật. Đề xuất đã được ghi trong dự án để người duy trì gói xem xét. [Bài học và ảnh đối chứng](../reviews/learnings/windows-visible-output.md)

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

Theo quyết định ngày 11/12/2026, nhóm thực hiện theo thứ tự dưới đây. Dữ liệu và bản cài của các lần kiểm trước là mốc đối chiếu. [Đánh giá đã được chủ dự án đồng ý](../reviews/DANH_GIA_GOP_Y_CLAUDE_UI_UX_WINDOWS.md)

| Thứ tự | Việc người dùng làm được | Nhóm phát triển kiểm bằng cách nào |
| --- | --- | --- |
| 1 · Xem phương án đã lưu (U1 và phần đầu U4) | Mở kết quả trong cửa sổ chính, chọn kiện trên hình hoặc trong danh sách, đọc cao độ và kiện đỡ, xem lại từng bước, xuất đúng lần tính. | Dùng hồ sơ 20DC có STACK-B-002 ở cao độ 300 mm. Mở riêng hồ sơ D6 có năm kiện ở sàn để kiểm lịch sử và Excel. Kiểm xếp một phần, hết giờ, đã dừng và chưa có phương án đạt. Giữ cảnh báo đường đưa hàng cạnh nút phát. |
| 2 · Thư viện và điều hướng (U2) | Tìm lô, mở bản nháp, quay lại phương án đã lưu; truy cập sao lưu, phục hồi và trợ giúp. | Thử thư viện rỗng, tìm không ra, đổi trang khi còn sửa dở và mở lại lô cũ. |
| 3 · Nhập hàng (U3) | Tạo lô, nhập CSV/XLSX hoặc dán bảng, sửa đúng ô lỗi, lưu và tính chỉ bằng bàn phím. | Dùng tệp có lỗi ở giữa, đối chiếu dữ liệu trước và sau, rồi sửa và tính lại. |
| 4 · So sánh (phần còn lại U4) | Chọn hai lần tính, thấy khác biệt theo mã kiện và xuất riêng từng bên. | Đối chiếu nguồn, mã kiện, trạng thái, kích thước và tọa độ với Excel từng lần. |
| 5 · Kiểm bản cài (U5) | Dùng được màn hình kết quả trên laptop và thư viện cũ. | Kiểm bố cục, bàn phím, chế độ hiển thị dự phòng, phục hồi thư viện và thao tác với 100 kiện. Ghi cấu hình máy, mức phóng Windows, thời gian mở đến khi chọn được kiện và độ trễ khi đổi góc. |

Đội phát triển so sánh hai góc nhìn ngay ở bước 1. Ước lượng lại sau phép thử trên bản Windows. Dự toán sơ bộ 20–30 ngày công cho lộ trình chính; nếu làm thêm gói sửa nhanh riêng thì 21–32 ngày công. Bản D6 vẫn cần được kiểm trên máy Windows sạch ngoại tuyến thứ hai.

Hồ sơ [cách kiểm](../specs/desktop-d7-result-criteria.md) và [phạm vi thực hiện đầu tiên](../work_orders/desktop-d7-result.md) theo dõi riêng bước 1. Nhóm giữ phần so sánh và các bước còn lại trong lộ trình này.

Bản 1.2.0-rc.1 đã qua kiểm tra độc lập phần Thư viện lô và điều hướng trên máy Windows phát triển. Người kiểm đã mở lô bằng bàn phím, thử ba lựa chọn khi có thay đổi chưa lưu và phục hồi một thư viện có sẵn dữ liệu. [Biên bản kiểm tra](../reviews/desktop-d8-library/independent-review.md)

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
    "sha256": "04bc9250afb24dea453ea10b3980c0ec67a1d929daf26dd93bb34d6af34ea58e"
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
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "U5"
    ],
    "owner": "Local orchestrator",
    "output": "docs/reviews/desktop-d11-readiness/compact-rc2/nghiem-thu-ui-ux.md",
    "budgetMinutes": 120,
    "stop": "Stop at an unapproved external or scope boundary",
    "next": "Retain physical display compatibility and separate clean Windows and field actions."
  },
  "rows": [
    {
      "id": "U1",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d7-result/independent-review.md",
          "sha256": "9807b7aa651c77d57b260a68188440c80b49ac01c81f7b24ff65f6f0acb714a3"
        }
      ]
    },
    {
      "id": "U2",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d8-library/independent-review.md",
          "sha256": "acd89298e9af7f6d8897cf230cf065eec94385dad8b65490c56ca567eb816a35"
        }
      ]
    },
    {
      "id": "U3",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d9-cargo/independent-review.md",
          "sha256": "6d6f29586d89646399ee640c825e0596606a37c5cf2f6d96ea3f4101da20dd5f"
        }
      ]
    },
    {
      "id": "U4",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local development team",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d7-result/independent-review.md",
          "sha256": "9807b7aa651c77d57b260a68188440c80b49ac01c81f7b24ff65f6f0acb714a3"
        },
        {
          "path": "docs/reviews/desktop-d10-comparison/independent-review.md",
          "sha256": "28d484359cec580fb9ad5f6cce9293390c6e20cd1b772dc247258ecc6ae58873"
        }
      ]
    },
    {
      "id": "U5",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Project orchestrator and independent Windows reviewer",
      "destination": "docs/reviews/desktop-d11-readiness/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d11-readiness/independent-review.md",
          "sha256": "1c5c70be1d5d05ac18b1e571335cc5383df56b0c0afeb32c5e6a70cb756fbff6"
        },
        {
          "path": "docs/reviews/desktop-d11-readiness/compact-rc2/independent-review.md",
          "sha256": "17b4c2a26c6cfb40fbba679c08bef12d3effb9a0186e29bf03fbba91d1543a1c"
        },
        {
          "path": "docs/reviews/desktop-d11-readiness/compact-rc2/supplemental-review.md",
          "sha256": "458d325ba93f53be72ccd3f0d3e5ce81b30d8b6d5bfe7298ffe48837577e6a77"
        },
        {
          "path": "docs/reviews/desktop-d11-readiness/compact-rc2/nghiem-thu-ui-ux.md",
          "sha256": "0bf7ae3ddbbd7a048414046a1bad8065c7fc9c2407cc102927d7cbb6685f37d1"
        },
        {
          "path": "docs/reviews/desktop-d11-readiness/compact-rc2/installed-native.json",
          "sha256": "7dab3b64f07db119871c4bacde8db9da3e3396e60d3503aeccc84c573fb5ce07"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Local UX handover accepted; no repository closure commit authorized.",
    "trancheEvidence": [],
    "product": "COMPLETE",
    "productSummary": "Local Windows UX roadmap U1-U5 accepted against the owner-approved 150% window criterion. Physical compatibility, clean/offline Windows and field validation remain separately tracked.",
    "acceptance": [
      {
        "path": "docs/reviews/desktop-d11-readiness/compact-rc2/nghiem-thu-ui-ux.md",
        "sha256": "0bf7ae3ddbbd7a048414046a1bad8065c7fc9c2407cc102927d7cbb6685f37d1"
      },
      {
        "path": "docs/reviews/desktop-d11-readiness/compact-rc2/local-handover-review.md",
        "sha256": "aa3f778ca10ce6ba72d05f15bc32257daf0b6957c3dbbcbfab741eff3465ed3a"
      }
    ],
    "owner": "Local project owner"
  }
}
```

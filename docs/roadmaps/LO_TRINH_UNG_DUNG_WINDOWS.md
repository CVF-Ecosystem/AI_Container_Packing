# Container Lab Desktop 1.0 — lộ trình ứng dụng Windows

Ngày 11/12/2026 · Đề xuất để lập kế hoạch triển khai · D1 đang chờ kiểm tra môi trường; D2, D3 và D4 đã được kiểm độc lập trên bản Windows đã cài. D5 đã kiểm trên máy hiện tại, còn chờ chuyển sang máy Windows sạch ngắt mạng. D6 còn mở.

**Đích bàn giao.** Nhân viên lập phương án mở Container Lab từ Start, tìm lô hàng theo tên, nhập Excel, tính cách xếp, xử lý kiện còn ngoài và gửi một hồ sơ cho đồng nghiệp. Người nhận mở được đúng kết quả trên máy Windows khác khi cả hai máy đều ngắt mạng.

**Điểm xuất phát.** Bản nội bộ dùng trình duyệt và cửa sổ lệnh. Đã có bộ giải cục bộ, kiểm tra độc lập, mã định danh từng kiện, nhập và xuất Excel, lưu phiên bản và mở lại trên cùng bản cài. Gói đối chứng có SHA-256 `98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf`. Bản Desktop kế thừa phạm vi một container khô, bốn loại container, 1–100 kiện và các hướng xếp hiện hỗ trợ. Kế hoạch M3 cũ tiếp tục phụ trách thử ngoài kho. [Kế hoạch và phạm vi gốc](KE_HOACH_MVP.md) · [Biên bản bản đối chứng](../reviews/required-candidate-repair/independent-review.md)

## Sáu mốc bàn giao

Ước lượng theo ngày làm việc của nhóm, tính tuần tự kể từ khi bắt đầu triển khai. Giả định một người phát triển chính, một người hỗ trợ trải nghiệm và một người kiểm độc lập ở từng mốc. Sau D1 nhóm cập nhật ước lượng bằng số đo thực tế.

| Mốc và thời lượng | Người chịu trách nhiệm | Người dùng nhận được gì | Bài thử để nhóm xác nhận hoàn thành |
|---|---|---|---|
| D1 · Cửa sổ ứng dụng và lô hàng đầu tiên · 4–6 ngày | Kiến trúc sư và kỹ sư Windows | Bản cài nội bộ, biểu tượng Start, cửa sổ riêng có màn hình **Lô hàng**, lệnh tạo, đặt tên, lưu và mở lại. Có thể tính một lô mẫu bằng bộ giải thật. | Dùng tài khoản Windows thông thường, tắt mạng, cài và mở qua Start. Tạo “Lô sáng”, chạy ca 5 kiện, đọc đúng 5/5 và 54 kg, đóng cửa sổ rồi mở lại đúng lô. Kiểm thanh tác vụ, tiến trình con sau khi thoát và việc khởi động không mở trình duyệt hay cửa sổ lệnh. |
| D2 · Không gian làm việc và dữ liệu bền vững · 4–6 ngày, bản riêng song song D1 | Kỹ sư dữ liệu cục bộ | Danh sách lô gần đây, tìm theo tên, nhân bản lô, lưu nháp, lịch sử các lần tính. Dữ liệu nằm trong vùng riêng của tài khoản Windows. | Tạo hai lô trùng tên với dữ liệu khác nhau. Sửa một lô, dừng ứng dụng giữa lúc lưu, mở lại và đối chiếu với phiên bản nguyên vẹn gần nhất. Nhập một bộ hồ sơ cũ từ bản ZIP bằng bản sao, kiểm số kiện, số đo, mã và phương án cũ. |
| D3 · Bàn nhập danh sách hàng · 4–6 ngày sau D2 | Người thiết kế trải nghiệm và kỹ sư giao diện | Một bảng có thể dán nhiều dòng từ Excel, nhập tệp Excel/CSV, sửa bằng bàn phím, đánh dấu kiện bắt buộc. Container, tải cho phép và nút **Tính phương án** luôn dễ tìm. Phần độ phồng và khoảng chừa mở khi cần. | Nhập ca mẫu, một ca 100 kiện và một tệp có lỗi ở giữa. Chỉ đúng dòng, cột và cách sửa. Nhập lỗi giữ nguyên lô trước đó. Dùng bàn phím sửa rồi tính lại ở cửa sổ 1366 × 768, tỷ lệ hiển thị 125%. |
| D4 · Bàn xem và đối chiếu phương án · 5–7 ngày sau D3 | Kỹ sư hiển thị và kỹ sư bộ giải | Ngay sau khi tính, hiện số kiện đã xếp, kiện bắt buộc còn ngoài, tải còn lại và lý do đã xác định. Sơ đồ có góc nhìn từ cửa và từ trên, phóng to, chọn kiện từ bảng hoặc sơ đồ. So được hai lần tính của một lô. | Chạy đủ các ca xếp đủ, xếp một phần, hết tải dù còn thể tích, hủy, hết thời gian có kết quả và chưa tìm được phương án đạt kiểm tra. Sửa một số đo, đối chiếu hai lần tính, chọn cùng mã kiện trong sơ đồ, bảng và Excel. Kiểm lời hiển thị khi nguyên nhân chưa xác định. |
| D5 · Bàn giao và phục hồi · 3–5 ngày sau D4 | Kỹ sư dữ liệu và đóng gói | Một tệp mang đủ lô, phiên bản, lần tính và kết quả. Người nhận mở tệp trong ứng dụng để xem. Có sao lưu và phục hồi thư viện. Excel tiếp tục phục vụ trao đổi với kho. | Chuyển tệp từ máy A sang tài khoản sạch trên máy B ngắt mạng. Mở và xuất lại đúng mã kiện, tọa độ, tải và phiên bản mà không tính lại. Thử tệp hỏng, trùng mã và sao lưu bị ngắt, kiểm dữ liệu đang có còn nguyên. |
| D6 · Bản 1.0 dùng thử nội bộ · 3–5 ngày sau D5 | Người phụ trách phát hành và người kiểm độc lập | Bộ cài mang số phiên bản, nâng cấp giữ dữ liệu, hướng dẫn một trang, thông tin phiên bản và cách lấy nhật ký lỗi. | Trên hai máy Windows x64, trong đó có một máy sạch chưa cài công cụ phát triển, nhóm tự kiểm cài mới, nâng cấp từ bản trước, khôi phục sao lưu và quy trình đầu cuối khi ngắt mạng. Lưu mã băm bộ cài, cấu hình máy, kết quả và các lỗi còn mở. Treo phát hành nếu mất dữ liệu, mở nhầm phiên bản hoặc hiển thị sai kiện bắt buộc. |

## Quyết định kiến trúc cho D1

- **Đề xuất WPF/.NET cho cửa sổ Windows.** Dùng điều khiển desktop cho danh sách lô, bảng nhập, phím tắt và hộp thoại mở/lưu tệp. Màn hình kết quả là một phần của lô đang mở. Kiểm chi phí đóng gói, hiển thị DPI cao và vòng đời tiến trình ngay bằng gói cài D1. [Tài liệu WPF](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/overview/)
- **Giữ bộ tính hiện có.** Tiến trình cục bộ nhận dữ liệu lô và trả kết quả có phiên bản. Ứng dụng quản lý hủy tính và thoát tiến trình. Tách những phần đang được mã chạy chính nhập từ thư mục thử nghiệm và thư mục kiểm tra bàn giao thành mô-đun chạy chính thức. Đối chiếu trên ca xếp đủ, ca thiếu tải và ca hồi quy kiện bắt buộc trước khi chuyển luồng. [Điểm tích hợp hiện tại](../../app/container_app.py)
- **Kho lô hàng.** Đề xuất SQLite cho danh mục và giao dịch lưu, giữ bản ghi từng lần tính cùng đầu vào để tái hiện kết quả. Thư mục dữ liệu độc lập với thư mục bộ cài. D2 phải chứng minh nhập được hồ sơ cũ trước khi coi chuyển dữ liệu là hoàn tất.
- **Ràng buộc nghiệp vụ.** Bộ kiểm tra hiện có tiếp tục quyết định phương án nào đạt. Cảnh báo đường đưa kiện và chằng buộc chưa được kiểm phải hiện tại chỗ xem sơ đồ. Nếu chưa đủ dữ kiện giải thích một kiện còn ngoài, giao diện nói rõ kết quả của lần tìm kiếm.

## Kiểm tra trải nghiệm và điều kiện ra thị trường

**Nhóm phát triển chịu trách nhiệm D1–D6**, dùng dữ liệu mẫu và phiên bản đóng gói. Mỗi lần bàn giao phải lưu đầu vào, bản chạy, kết quả thực tế, sai lệch và người kiểm độc lập. Khi thiếu máy thứ hai, nhóm vẫn làm các bài thử độc lập; mục thử trên hai máy giữ trạng thái chờ. D1 vẫn cần các kiểm tra môi trường để kết thúc; việc làm bản D2 riêng không thay thế các kiểm tra đó.

**Sau khi giao bản nội bộ**, người phụ trách sản phẩm tổ chức thử với 5 người lần đầu sử dụng, mỗi người tự mở lô, sửa một dòng lỗi, giải thích kết quả và gửi phương án. Mục tiêu đề xuất là ít nhất 4/5 hoàn tất quy trình không cần hướng dẫn miệng. Ghi bước mắc, thời gian và lỗi hiểu sai, ưu tiên sửa các điểm khiến người dùng ra quyết định sai.

**Trước khi chào bán**, người phụ trách sản phẩm và đơn vị kho thực hiện một lô hiệu chỉnh và một lô kiểm chứng độc lập. Chốt tiêu chí với quy trình hiện tại trước khi chạy, đo thời gian lập phương án, số lần phải sửa, kiện bắt buộc còn ngoài và chênh lệch khoảng dư. Ghi đúng phiên bản Desktop đã dùng. Người phụ trách phát hành kiểm quyền phân phối thành phần, phương án ký bộ cài, kênh cập nhật và đầu mối hỗ trợ. Quyết định bán dựa trên kết quả dùng thử, lợi ích quan sát được và khả năng hỗ trợ. [Phiếu chuẩn bị thử tại kho](CHUAN_BI_PILOT_M3.md)

## Bước triển khai đầu tiên

Người điều phối chuẩn bị đặc tả và giao việc giới hạn ở D1. Terra 6.1 High phụ trách luồng cửa sổ và thao tác lô. Sol 6.2 Medium phụ trách phần tích hợp khó giữa cửa sổ, bộ giải và đóng gói. Sol 6.2 High kiểm độc lập trên bộ cài. Bằng chứng D1 gồm bộ cài, bản ghi chạy ca 5 kiện, kết quả mở lại và kiểm tiến trình sau khi thoát. D2 được phép triển khai song song theo quyết định của chủ dự án; các mốc sau vẫn theo kết quả kiểm tương ứng.

Nguồn quy tắc lập kế hoạch là chuẩn phát triển dự án của Core ngày 01/11/2026, phiên bản ghim `0daaeb87f48f6599177a0a0b7b35ae61cf378623`. Trước khi triển khai D1, nhóm đăng ký phạm vi và bằng chứng cần giao trong hồ sơ dự án. Bản lộ trình này ghi công việc dự kiến.


```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/roadmap-coverage-criteria.md",
    "heading": "## Desktop roadmap coverage",
    "sha256": "0a6a11b4e50af0fe223fb57b439ee22f8c66ef4ce2761f7990731be5f38c2dee"
  },
  "milestone": {
    "id": "ROADMAP_DESKTOP",
    "consumer": "Windows container planning team",
    "outcome": "Offline Windows desktop product",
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
      "id": "D1",
      "state": "BLOCKED",
      "gap": "Standard account and isolated Windows environment unobserved",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d1/independent-review.md",
          "sha256": "4661adcac213b1fd53809ea81b61dcfb2388dd734c8d4f767f3fe9263b1fcd5f"
        },
        {
          "path": "docs/reviews/desktop-d1/taskbar-check.json",
          "sha256": "d040ebae0f805f1ddb4af290ed19d7d991e46b1d350a137b25cf5bc5dbc51ad8"
        }
      ]
    },
    {
      "id": "D2",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        }
      ]
    },
    {
      "id": "D3",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        }
      ]
    },
    {
      "id": "D4",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        }
      ]
    },
    {
      "id": "D5",
      "state": "BLOCKED",
      "gap": "Local transfer and recovery verified. Separate clean offline Windows receiver B07 remains unobserved.",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        }
      ]
    },
    {
      "id": "D6",
      "state": "BLOCKED",
      "gap": "Local Windows x64 release candidate verified. Separate clean offline Windows installation R06 pending.",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        }
      ]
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

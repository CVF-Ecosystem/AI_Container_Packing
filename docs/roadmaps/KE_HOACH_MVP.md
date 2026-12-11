# Kế hoạch MVP cho AI Container Packing

Ngày lập 10/12/2026. Mục tiêu là để người lập phương án ngồi tại một máy Windows, nhập danh sách carton cho một container khô, biết kiện nào xếp được, xem lần lượt từng kiện ở vị trí tính toán, xuất kết quả và mở lại để trao đổi. Một Job gồm nhiều SKU và lô. Ứng dụng chạy offline sau khi cài. [Phạm vi v4.3.1](../../reference/handoff-v4.3.1/00_CURRENT_MVP_BASELINE.md)

## Use case xuyên suốt

Người dùng mở Job mẫu gồm **5 kiện bắt buộc, 2 lô cùng SKU, tổng 54 kg**. Container DataMock có lòng trong 1.200 × 900 × 1.000 mm. Ở hướng được phép, tổng diện tích đáy 5 kiện là 1.247.000 mm², lớn hơn diện tích sàn 1.080.000 mm². Bài này buộc bộ giải phải tìm ít nhất một vị trí xếp chồng. Plan mẫu viết tay cho thấy có một cách thỏa ràng buộc. Mọi cách xếp đáp ứng cùng điều kiện đều có thể đạt. [Job 5 kiện](../../reference/handoff-v4.3.1/examples/job_stacked_positive.json) · [Plan mẫu](../../reference/handoff-v4.3.1/examples/plan_stacked_positive.json) · [Kiểm thử hình học và tải](../../reference/handoff-v4.3.1/qa/check_v431_reference_cases.py)

**Kịch bản demo đầu tiên.** Người dùng chọn Job → bấm **Tính phương án** → thấy 5/5 kiện và 54 kg → chọn một kiện ở tầng trên để xem UID, lô, kích thước, vị trí và kiện đỡ → phát từng bước → xuất → đóng và mở lại. Khi sửa một kích thước, kết quả cũ vẫn đọc được cùng phiên bản Job của nó và màn hình báo cần tính lại. Bên cạnh replay hiển thị trạng thái kiểm đường đưa hàng vào. [Hợp đồng 3D](../../reference/handoff-v4.3.1/04_AI_AND_3D_CONTRACT.md)

## Trình tự giao việc

Ước lượng sơ bộ cho một luồng phát triển chính và một reviewer, tính từ khi có thư mục phát triển hợp lệ. Xem lại ước lượng ngay khi có lần chạy solver đầu tiên trên Windows. M3 bám lịch có lô hàng thực.

| Mốc | Công việc và người phụ trách đề xuất | Sản phẩm và điều kiện hoàn thành |
| --- | --- | --- |
| Tiếp nhận CVF | Orchestrator mở repo Git cục bộ, bảo toàn gói tham chiếu và kiểm tra quy tắc đã cài bằng nguồn Core được dự án ghim. | Kiểm chứng đầu tiên có phạm vi xác minh hồ sơ bàn giao. Xem [bàn giao dự án](../../CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md). BUILD của M1 cần hành động và bằng chứng riêng. |
| M1 đầu kỳ · ngày 1–2 | Sol 6.2 Medium thử adapter chính thức `fontanf/packingsolver` trên Windows x64. Ghi Python, phiên bản/hash artifact, cấu hình chạy, ngân sách thời gian và output cuối. Song song, Terra 6.1 High mở Plan viết tay có nhãn DataMock trong viewer và đối chiếu tọa độ. | Một phép chạy native tái hiện được hoặc một lỗi cụ thể có log. Viewer đặt đúng thân, tâm và hướng từng UID, cho phép đi từng bước. Dùng replay 4 bước đã có để kiểm bộ điều khiển, sau đó dựng các bước cho chính Plan 5 kiện. |
| M1 hội tụ · ngày 3–5 | Sol nối Job → chuẩn hóa → solver → kiểm độc lập sau toàn bộ xử lý của solver. Terra đưa cùng Plan đã kiểm vào viewer và xuất JSON + CSV. Orchestrator đối chiếu luồng mở lại từ giao diện. | Demo trọn kịch bản trên. Output do solver tạo đạt đủ kiện (GOAL01), đỡ toàn đáy thân (S01), giới hạn tải đã khai (S02) và các kiểm tra bắt buộc khác. Lưu input, Run, Plan, log và clip; từng UID, tọa độ, hướng, revision và hash khớp khi mở lại. |
| M2 · tuần 2 | Terra hoàn thiện bảng nhập/sửa, nhập CSV/XLSX, lưu/mở JSON và màn hình kết quả tiếng Việt. Sol bổ sung mục tiêu xếp đủ/xếp một phần, timeout/cancel, ba chế độ kích thước, kiểm dữ liệu và ghi Job nguyên tử. | Người dùng nhận biết kiện thiếu, lý do có bằng chứng, tải và thể tích sử dụng. Một hàng đủ dữ liệu hiển thị thân, dự phòng, khe hở, khoảng chừa vách và phần dư. Thiếu dữ liệu thì giải thích vì sao chưa tính được. JSON/CSV/XLSX cùng nguồn. Sheet XLSX cho phép ghi phản hồi theo UID. |
| M2 nghiệm thu · tuần 3 | Orchestrator đóng gói bản Windows, tài nguyên 3D và phụ thuộc chạy cục bộ. Sol 6.2 High review độc lập từ điểm vào người dùng. | Trên máy đích cài sạch, ngắt mạng, người lập phương án tự nhập 5 SKU, chạy, sửa, phát lại và xuất báo cáo qua giao diện. Lưu ít nhất hai lần chạy để đối chiếu. Thử workload đại diện đã chốt và ghi thời gian nhập → phương án đọc được → xuất, phản hồi Play/Step/cancel và bộ nhớ. Bàn giao bản cài, cách mở/dừng, dữ liệu mẫu và báo cáo có thể tái chạy. |
| M3 · đợt pilot | Người lập phương án cung cấp lô đại diện và cách làm hiện tại. Orchestrator ghi số đo gốc, nguồn cấu hình Dry, lượt hiệu chỉnh và kết quả trên ca giữ riêng. | So với Excel/cách làm hiện tại trên cùng đầu vào. Ghi dự báo và thực tế về số kiện, khoảng dư ở hàng đã đo, số kiện phải đổi/bỏ và thời gian cả tác vụ. Chốt revision, cách đo và ngưỡng chấp nhận với nghiệp vụ trước khi xem kết quả ca kiểm chứng. |

**Nếu solver chưa vượt ca 5 kiện.** Giữ Job và log, xác định vấn đề thuộc cài đặt/API, đổi đơn vị/hướng, mục tiêu hay bước xử lý làm rơi kiện. Chạy lại ca nhỏ nhất tái hiện được. Chỉ thử một solver dự phòng khi đã xác định giới hạn của ứng viên đầu tiên. Reviewer ghi rõ profile xếp chồng nào đã chạy đạt. [Trình tự thử solver và quyết định sau M1](../../reference/handoff-v4.3.1/03_LOCAL_AGENT_HANDOFF.md)

Hồ sơ M3 đã có quy trình so sánh và kết quả diễn tập DataMock trên bản bàn giao. [Chuẩn bị pilot M3](CHUAN_BI_PILOT_M3.md)

## Cách dùng kết quả CodeGraph khi triển khai

- **Bộ kiểm.** Dùng luồng `validate_plan → computed_check_report → oriented → body_local` để tìm quy tắc nguồn và chuyển các ca DataMock sang kiểm thử qua đường nhập thật. Bộ kiểm của ứng dụng nhận Job và Plan cuối, tính lại từng kết quả độc lập với solver. [Luồng gọi và kết quả QA](../../../knowledge/container-port/AI_Container_Packing.json)
- **Viewer.** Tham khảo cách Cargo tách phép đổi tọa độ khỏi bộ điều khiển phát lại. Kiểm góc thân → tâm mesh → tọa độ cảnh bằng vector riêng của carton. Viewer và chức năng xuất cùng đọc danh sách vị trí trong Plan. [Vector carton](../../reference/handoff-v4.3.1/examples/contract_vectors.json) · [Replay 4 bước](../../reference/handoff-v4.3.1/examples/replay_measured.json) · [Mã phát lại Cargo](../../../Cargo_Stowage_Tool/apps/frontend/src/viewer-3d/SequencePlayback.tsx)
- **Hướng kỹ thuật đề xuất.** Python xử lý Job/Run/Plan/Replay, gọi solver và xuất tệp. Viewer Three.js dùng tài nguyên đóng gói sẵn, chạy qua loopback trên máy người dùng. Lưu Job/Run/Plan bằng tệp trong MVP. Chốt cách đóng gói sau phép thử Windows ở M1. AI là phần mở rộng tùy chọn.

## Các ca quyết định bàn giao

| Mốc | Thao tác kiểm | Kết quả mong đợi |
| --- | --- | --- |
| M1 | Nhấc kiện trên 1 mm, giảm tải cho phép của kiện đỡ xuống 11,999 kg khi đang chịu 12 kg, rồi thử riêng việc bỏ một kiện required. | Lần lượt thất bại S01, S02, GOAL01. Màn hình chỉ đúng kiện và nguyên nhân. |
| M1 | Nhập Job thiếu số đo cửa hoặc để `null` khi chưa yêu cầu kiểm đường đi. Đổi giới hạn chịu tải thành chưa biết, rồi thử S02 ở cả chế độ bắt buộc và tùy chọn. | Vẫn kiểm bố trí được khi thiếu số đo cửa. Tải chưa biết hiện `NOT_CHECKED`; nếu S02 bắt buộc và chưa có lỗi khác, Plan là `INCOMPLETE`. Báo cáo luôn giữ S02 và bằng chứng theo UID, kể cả S02 tùy chọn đã đạt. |
| M1–M2 | Buộc timeout/hủy, thử có và thiếu phương án của chính lần chạy; mở lại một Plan cũ sau khi sửa Job. | Trạng thái Run, mức kiểm của Plan và mục tiêu xếp được hiển thị riêng. Kết quả cũ gắn đúng nguồn. Hết thời gian tìm được báo đúng nghĩa. |
| M2 | So sánh Nominal, Measured và Conservative trên mẫu khoảng dư. Mở một phương án chưa xác định được hàng. | Measured dùng số ngoài đo được. Ca chuẩn cho 60 mm ngoài thân, gồm 40 mm dự phòng và 20 mm còn dư. Hàng chưa xác định hiển thị N/A kèm lý do. |
| M2 | Nhập tệp lỗi giữa chừng, nhập lại cùng ID/revision có hash khác, xuất và mở lại tệp trong ứng dụng bảng tính đích. | Job hiện hành nguyên vẹn khi lỗi hoặc xung đột; báo đúng hàng/trường. Dữ liệu văn bản giữ dạng văn bản. UID và vị trí trong các tệp xuất khớp Plan. |
| M3 | Một ca hiệu chỉnh và ít nhất một ca kiểm chứng chưa dùng để chỉnh. Ưu tiên một hàng sát bề ngang và một trường hợp có chồng kiện. | Có số liệu trước/sau và giải thích phần phải sửa bằng tay. Khi mới có DataMock, nghiệm thu kỹ thuật M1/M2 vẫn tiến hành được; kết quả thực địa ghi chưa chạy. |

Reviewer dùng các bài A01–A21 hiện có, ghi kết quả vào một bản của mẫu báo cáo. Mỗi mục ghi phiên bản, lệnh hoặc thao tác, dữ liệu, kết quả và bằng chứng. Khi chốt bản giao, cập nhật Index bằng commit sản phẩm cùng đường dẫn mã và kiểm thử thực tế. [Bài nghiệm thu và pilot](../../reference/handoff-v4.3.1/02_ACCEPTANCE_AND_PILOT.md) · [Mẫu báo cáo](../../reference/handoff-v4.3.1/templates/LOCAL_VERIFICATION_REPORT.md)

Gói v4.3.1 có SHA-256 manifest `f5ed2adcba0779a486637168b37c6f19f41f291a42e673f1900d58f8d360c87d`. Dự án dùng `CORE_ONLY`, thực thi từ `PINNED_CORE` tại commit `0daaeb87f48f6599177a0a0b7b35ae61cf378623`. Chuẩn project-development-application của Core có SHA-256 `391619dd9877acd57baa95d60ee4c8b2a4bfe9dcc79211cefb522e273a18338d`. Mỗi mốc trên gắn trách nhiệm, kiểm tra theo rủi ro và kết quả cần chứng minh. [Chuẩn trong Core](../../../.Controlled-Vibe-Framework-CVF/docs/reference/downstream_gate_profile/CVF_PROJECT_DEVELOPMENT_APPLICATION_STANDARD.md) · [Manifest nguồn](../../reference/handoff-v4.3.1/PACKAGE_MANIFEST.json)

## Kế hoạch tiếp nối trên Windows

[Lộ trình Container Lab Desktop 1.0](LO_TRINH_UNG_DUNG_WINDOWS.md) xác định sáu mốc từ ứng dụng mở qua Start đến bản cài nội bộ đã thử trên hai máy.


```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/roadmap-coverage-criteria.md",
    "heading": "## Original MVP roadmap coverage",
    "sha256": "db8247cb29e3c20ca091b36d72ac9d3597a23c7f900001111ddc004e53001e16"
  },
  "milestone": {
    "id": "ROADMAP_MVP",
    "consumer": "Windows container planning team",
    "outcome": "Original MVP and separate field pilot",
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
      "id": "M1",
      "state": "NOT_STARTED",
      "gap": "Aggregate roadmap outcome is not fully independently accepted in this coverage record; prior evidence remains in continuity",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "M2",
      "state": "NOT_STARTED",
      "gap": "Aggregate roadmap outcome is not fully independently accepted in this coverage record; prior evidence remains in continuity",
      "owner": "Local project owner",
      "destination": "docs/reviews/",
      "evidence": []
    },
    {
      "id": "M3",
      "state": "NOT_STARTED",
      "gap": "Aggregate roadmap outcome is not fully independently accepted in this coverage record; prior evidence remains in continuity",
      "owner": "Local project owner",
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

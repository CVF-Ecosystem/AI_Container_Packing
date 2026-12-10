# Quan sát nguyên nhân — ca 100 kiện không cho tải phía trên

Ghi nhận lúc 16:04 UTC ngày 10/12/2026; các quan sát dưới đây thuộc cùng ca 100 kiện 100 × 100 × 100 mm, 1 kg/kiện, tải đặt trên khai báo 0 kg, một container 20DC và payload 1.000 kg. Chúng mô tả tìm kiếm trong ngân sách đã thử, không chứng minh không có nghiệm hoặc khả năng tổng quát của bộ giải.

- Trước điều chỉnh, UI không hiện phương án ở ca 100 kiện trong phép thử gốc. [Lịch sử thử](initial-e2e-observation.txt).
- Sol kiểm tra độc lập Run `PACK-5c61066250a94422b6b03c78ed2e4c88`, bắt đầu 16:02:45.925 UTC, kết thúc 16:02:51.359 UTC: BinPacking trả 0 sau 1,3330507 giây, Knapsack trả 12 sau 4,0960617 giây; còn 88 kiện, trạng thái NO_VALIDATED_PLAN.
- Orchestrator báo so sánh tách biệt trên cùng Job, ngân sách 2 giây mỗi objective: OpenDimensionZ trả 100 và qua kiểm trong 0,0388981 giây; OpenDimensionY trả 0 trong 1,597124 giây; OpenDimensionX trả 0 trong 1,635585 giây; VariableSizedBinPacking trả 0 trong 1,001086 giây. Các số này được báo trong phiên làm việc, thời điểm chạy chính xác và tệp thô chưa được cung cấp; thời điểm ghi phía trên không phải timestamp phép đo.
- Sau điều chỉnh, Sol kiểm lại độc lập cùng payload Run `PACK-fcd60725f8a24e1888e1a202aa52e8cb`: BinPacking 0 sau 1,0919409 giây, tiếp theo OpenDimensionZ 100 sau 0,0350481 giây; phép kiểm BODY/support cho thấy không kiện nào xếp chồng và các giới hạn 0 đạt. Thời điểm chạy chính xác chưa được cung cấp.
- Edge E2E sau sửa đã chạy lại đúng ca 0 kg, lưu [kết quả](results.json) và [bundle 100 kiện](100-cartons.json). Đây là bằng chứng riêng với phép so sánh tách biệt. Một ca 100 kiện giới hạn dương được thử riêng và giữ tại `results-100-positive-limit.json` / `100-cartons-positive-limit.json`, không dùng thay ca 0 kg.

Lựa chọn objective chiều cao là một giả thuyết tìm kiếm phù hợp cho trường hợp khai báo tất cả giới hạn bằng 0, không chứng minh nó tối ưu hoặc luôn tìm được phương án. Mọi candidate cuối vẫn phải được kiểm độc lập trên container và Job gốc. Lịch sử các lần chưa đạt không bị thay thế bởi lần chạy sau.

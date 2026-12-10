# Chuẩn bị pilot M3 cho một container khô

Bản dùng thử là commit `907071d`, ZIP Windows x64 có SHA-256 `9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85`. Hồ sơ này ghi cách so sánh và diễn tập với DataMock. Pilot thực tế đang chờ lô hàng và người thực hiện. [Bản Windows](../../release/Container-Lab-MVP-Windows-x64.zip) · [Nghiệm thu MVP](../reviews/measurement-atomic-cargo/mvp-readiness.md)

## Cách tổ chức hai ca thực tế

1. Dùng **ca hiệu chỉnh** để ghi số đo gốc, cách làm hiện tại và những chỗ cần điều chỉnh quy cách hoặc dữ liệu. Ghi phiên bản Job và lý do mỗi lần thay đổi.
2. Chọn **ca giữ riêng** từ lô hoặc điều kiện có thể quan sát độc lập. Trước khi chạy app trên ca này, ghi kết quả theo cách làm hiện tại, tiêu chí chấp nhận, cấu hình container, phạm vi so sánh và phiên bản quy cách đã chốt. Nếu dùng kết quả của ca giữ riêng để điều chỉnh tiếp, ghi ca đó đã tham gia hiệu chỉnh và chọn ca khác để kiểm chứng.
3. Với mỗi ca, lưu Job, kết quả JSON, tệp Excel do app xuất và bằng chứng quan sát. Ghi phản hồi theo UID trong `Review_hien_truong` và ghi mã lần chạy. Ghi **N/A kèm lý do** nếu chưa xác định được một hàng tương ứng để đo khoảng dư.

| So sánh | Cách ghi trong ca thực tế |
|---|---|
| Kiện xếp được, kiện bắt buộc | Ghi số kiện và mã kiện theo cách làm hiện tại, theo app và theo quan sát. Ghi riêng kiện đổi chỗ hoặc để lại. |
| Khoảng dư theo hàng | So cùng hướng, cùng hàng, cùng tập UID và cùng bề rộng hữu dụng. Ghi số dự báo, số đo mm và vị trí đo. |
| Thời gian và số lần sửa | Bấm giờ từ lúc đã có cùng bộ đầu vào đến khi có phương án đọc và đối chiếu được. Ghi riêng thời gian xử lý số đo/chuẩn bị nếu hai cách khác nhau. Ghi số lần và nguyên nhân sửa bằng tay. |
| Cấu hình và giới hạn | Ghi loại container, nguồn kích thước, tải hàng cho phép, SKU/lô, số lượng, hướng, quy cách kích thước và tải đặt lên từng loại kiện. Tổ vận hành ghi lại vướng mắc thao tác ở cửa hoặc trong container nếu quan sát được. |

Mẫu gốc đã có các trường cho bằng chứng, người nhận xét, thời điểm và ngưỡng đánh giá. Giữ trống ngưỡng thời gian, sai số mm và mức sửa chấp nhận được đến khi đo cách làm hiện tại. [Phiếu ca pilot](../../reference/handoff-v4.3.1/templates/PILOT_CASE_RECORD.md) · [Phiếu số đo carton](../../reference/handoff-v4.3.1/templates/RAW_MEASUREMENT_OBSERVATIONS.md) · [Tiêu chí nghiệm thu và pilot](../../reference/handoff-v4.3.1/02_ACCEPTANCE_AND_PILOT.md)

## Hai ca diễn tập DataMock

Điều kiện và kỳ vọng dưới đây được ghi trước khi gửi hai yêu cầu vào bản ZIP. Kiểm tra bằng ISO 20DC với lòng chuẩn nội bộ của bản đã bàn giao. Các ngưỡng này chỉ dùng để kiểm quy trình DataMock.

| Mã ca | Đầu vào | Điều kiện đạt |
|---|---|---|
| MOCK-CAL | Hàng mẫu 5 kiện, giới hạn tải 1.000 kg, tính xếp đủ | Xếp 5/5, tải 54 kg, các phép kiểm bắt buộc đạt. Lưu đúng Job, Run và Plan. |
| MOCK-ROW | Một dòng SKU, 4 kiện 5.800 × 570 × 1.200 mm, mỗi kiện 20 kg, cấm chồng, tải container 200 kg. Dự phòng hai mặt Y lần lượt 2 và 3 mm, các mặt còn lại 0 mm. | Xếp 4/4, tải 80 kg. Nếu hàng được nhận diện, bề rộng thân 2.280 mm, dự phòng 20 mm, ba khe tối thiểu tổng 6 mm. Với lòng 2.330 mm, khoảng dư dự báo 24 mm. JSON mở lại sau khi dừng và chạy lại phải trùng byte. |

Kết quả diễn tập đạt 5/5 và 4/4. Cả hai phương án đạt 11/11 phép kiểm và dữ liệu tải lại trùng byte sau khi khởi động lại. Ca MOCK-ROW có dư 24 mm ở cuối hàng theo tọa độ của phương án. Lượt chạy dùng đường tính chuẩn trên bản giải nén riêng, với cổng loopback đóng sau khi dừng. [Biên bản chạy gói](../reviews/m3-pilot-preflight/results.json)

Mốc dự án dùng Core ghim `0daaeb87f48f6599177a0a0b7b35ae61cf378623` và chuẩn áp dụng dự án SHA-256 `391619dd9877acd57baa95d60ee4c8b2a4bfe9dcc79211cefb522e273a18338d`.

## Đối chiếu phương án thủ công và bộ giải

Hai hàng DataMock mới dùng chung một 20DC, bố trí XYZ, cấm chồng, giới hạn tải 100 kg và dự phòng Y 2/3 mm cho mỗi kiện. Tọa độ thủ công, ca hiệu chỉnh, ca giữ riêng và kỳ vọng được ghi vào tệp ca trước khi chạy bộ giải. Cả hai bố trí trong mỗi ca đều qua 11 phép kiểm. [Đầu vào và bố trí thủ công](../reviews/m3-datamock-comparison/cases.json) · [Kết quả và tọa độ từng UID](../reviews/m3-datamock-comparison/results.json)

| Ca | Số kiện và tải | Dư ngang thủ công / bộ giải | Chênh vị trí |
|---|---|---|---|
| Hiệu chỉnh | 3/3 kiện, 75 kg | 31 / 31 mm | Ba kiện giữ nguyên tọa độ. |
| Giữ riêng | 4/4 kiện, 87 kg | 9 / 9 mm | Cả bốn tọa độ Y đổi. Thứ tự theo Y của bộ giải là HOLD-B, HOLD-C, HOLD-D, HOLD-A. |

Tổng khoảng dư ngang khớp ở cả hai ca. Trong phương án bộ giải, phần dư nằm ở cuối hàng. Số vị trí chênh phản ánh bố trí giữa hai bản tính. Số lần người đóng hàng phải đổi kiện và thời gian làm việc theo quy trình hiện tại chưa có quan sát. Cả hai bản JSON được tải lại trùng byte sau khi khởi động lại cùng bản cài thử. [Phương án hiệu chỉnh](../reviews/m3-datamock-comparison/DATAMOCK-CAL-02-snapshot.json) · [Phương án giữ riêng](../reviews/m3-datamock-comparison/DATAMOCK-HOLD-02-snapshot.json)

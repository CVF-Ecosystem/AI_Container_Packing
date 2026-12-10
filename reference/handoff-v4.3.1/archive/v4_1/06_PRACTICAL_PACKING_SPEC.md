# 06 — Practical Packing & Operational Constraints
**PROPOSAL — đặc tả kiểm chứng thực tế, không phải chứng nhận an toàn**

## 1. Ba chế độ
- **Nominal:** dùng kích thước carton được khai báo, phù hợp so sánh lý thuyết.
- **Measured:** dùng kích thước đo thực tế theo lô; cần ghi nguồn, ngày đo, mẫu và độ tin cậy.
- **Conservative:** dùng kích thước danh nghĩa cộng allowance theo từng phía; cho phép người dùng chỉnh.

Định nghĩa chính xác: `effective_L = nominal_L + L_minus + L_plus`; tương tự W,H. Allowance **mỗi bên** khác allowance **mỗi trục**. Không gộp carton bulging với clearance giữa các carton hoặc clearance thành cont. Không mặc định carton luôn phồng đồng đều.

## 2. Ví dụ cốt lõi từ trải nghiệm người dùng
Bề rộng lòng cont giả định **2350 mm** (chỉ là fixture, không phải số đo áp dụng mọi cont). 5 carton, mỗi carton rộng danh nghĩa **450 mm**:
| Kịch bản | Bề rộng hiệu dụng/carton | Tổng 5 carton | Kết luận chỉ xét 1 hàng ngang |
|---|---:|---:|---|
| Nominal | 450 mm | 2250 mm | còn 100 mm |
| Bulging +10 mm **mỗi bên** | 470 mm | 2350 mm | vừa sát, **không còn khoảng hở** |
| +10 mm mỗi bên, gap 1 mm giữa carton | 470 mm | 2354 mm | không thể xếp 5 carton theo hàng này |
| +15 mm mỗi bên | 480 mm | 2400 mm | không thể xếp 5 carton theo hàng này |

Đây là **điều kiện cần cho một hàng ngang**, không phải bằng chứng cả bài toán packing vô nghiệm. Solver có thể chọn orientation hoặc bố trí khác nếu được phép. Không ghi “infeasible toàn bộ” nếu chưa chứng minh.

## 3. Hai KPI không được đánh tráo
- `nominal_fill = sum(nominal_L*nominal_W*nominal_H của kiện đã xếp) / declared_interior_volume`
- `envelope_occupancy = sum(effective_L*effective_W*effective_H) / usable_volume` (chỉ dùng khi vùng usable được định nghĩa rõ; không coi là CBM thương mại).
- Báo cáo thêm `payload_utilization`, `placed/required`, `unplaced`, `warnings`.
- Mức **85/90/98%** là heuristic của người dùng để giải thích thực tế; không phải acceptance gate và không được tối ưu 98% bằng cách bỏ qua dung sai.

## 4. Constraint coverage
| Nhóm | Kiểm tra được | Giới hạn |
|---|---|---|
| Geometry | bounds, overlap, allowed rotations, forbidden zones | Không chứng minh insertion path |
| Inventory | UID, SKU, quantity, missing/duplicate, stale job hash | Không xác minh hàng vật lý tại kho |
| Weight | tổng payload; CoG ước lượng nếu có dữ liệu | Không tự chứng minh tải sàn/axle |
| Stacking | contact/support, max weight above nếu có dữ liệu | Carton biến dạng, độ cứng, độ ẩm chưa mô phỏng |
| Door | kiểm tra mặt cắt kiện so với cửa nếu triển khai | Kiện vừa cửa không chứng minh có đường đưa vào |
| Reefer | cấm đặt vào zones được khai báo | Airflow/temperature performance không được chứng nhận |
| Sequence | xuất thứ tự solver hoặc gợi ý có nhãn | Không gọi là loading sequence khả thi nếu chưa kiểm tra đường đi |
| Transport | cảnh báo cần securing/lashing theo quy định | Không mô phỏng gia tốc, va đập, vận tải biển |

## 5. Policy result
Mỗi check: `PASS | FAIL | NOT_CHECKED | NOT_APPLICABLE | ERROR`, kèm `method`, `evidence`, `assumptions`, `policy_version`.
- `GEOMETRY_VALID` không đồng nghĩa `OPERATIONALLY_LOADABLE`.
- Một check **required** có `NOT_CHECKED` thì không được xuất `POLICY_VALID`.
- Không tự chuyển unsupported constraint thành PASS.
- Mọi manual edit phải invalidate và revalidate kết quả liên quan.
- Báo cáo luôn hiện **“Phương án hỗ trợ lập kế hoạch; cần xác nhận tại hiện trường và tuân thủ CTU Code/thiết bị thực tế.”**

## 6. Container preset data governance
Các mẫu 20DC/40DC/40HC/45HC/reefer là **template khởi đầu**, không phải thông số bảo đảm của từng container. Mỗi preset: type, manufacturer/carrier, source URL/document, revision, measured date, internal L/W/H, door width/height, max gross, tare, payload, restricted zones, confidence, `verified_for_unit`.
- Nếu chưa có nguồn cụ thể, gắn `UNVERIFIED_PRESET` và cho override.
- Reefer: airflow/no-load và cargo height cần dữ liệu riêng theo thiết bị; không chỉ trừ một con số cố định.
- Payload không thay thế kiểm tra tổng khối lượng/điều kiện vận tải.

## 7. Measurement Profile — accepted direction, pending pilot data
Không mặc định `+10 mm mỗi phía` cho toàn bộ carton. Mỗi profile liên kết `(SKU, lot)` cùng declared dimensions, measured dimensions/sample count (nếu có), measurement date/method, nguồn, allowance 6 mặt trong local axes và chính sách uncertainty; thiếu dữ liệu phải WARN/BLOCK theo chính sách pilot. Sau rotation, allowance đi theo **mặt của carton**, còn gap/wall clearance áp dụng riêng (không double-count). Thay profile phải đổi job hash, đánh dấu plan cũ `STALE`. Ví dụ/schema tại `15_CANONICAL_CONTRACT_EXAMPLES_DRAFT.md`.

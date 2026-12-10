# 09 — Conversation-to-Spec Traceability
**Mục tiêu:** không để nghiên cứu repository làm mất vấn đề và ý định ban đầu của người dùng.

## Provenance labels
- `USER-DIRECT`: người dùng nói trực tiếp trong đoạn hội thoại hiện còn hoặc khôi phục được từ ngữ cảnh.
- `RESEARCH`: phát hiện từ source/public reference, không phải quyết định của user.
- `PROPOSAL`: ý tưởng/đặc tả của researcher.
- `OPEN`: thiếu nguồn nguyên văn hoặc chưa xác nhận.

| ID | Nội dung/động cơ | Loại | Nơi đặc tả | Acceptance |
|---|---|---|---|---|
| U01 | Sai lệch Excel/CBM và thực địa; carton phồng/lún/xê dịch | USER-DIRECT | 05 §1, 06 §1–2 | F03–F06 |
| U02 | Phồng khoảng 1 cm mỗi bên có thể khiến bỏ hàng/chuyển LCL | USER-DIRECT | 05 §1, 06 §2 | F04–F06 |
| U03 | 85% tốt, 90% xuất sắc, 98% không thực tế trong trải nghiệm | USER-DIRECT | 05 §1, 06 §3 | KPI labels; không hard gate |
| U04 | Khả thi/an toàn hơn fill rate | USER-DIRECT | 05 §1, 06 §4–5 | policy-valid gate |
| U05 | CVF Workspace 7 phases | USER-DIRECT | 08 | phase permissions |
| U06 | Web nghiên cứu, local triển khai/test theo CVF | USER-DIRECT | 08 | handoff review-only |
| P01 | Single-container local-first Windows MVP | PROPOSAL | 05 §4, 02 | Windows smoke |
| P02 | 20/40/45 dry + reefer presets | PROPOSAL/BASELINE | 06 §6 | provenance + RF |
| P03 | 3D viewer / 3-panel / exports | PROPOSAL | 07 | UI fixtures |
| P04 | Independent validator / UID integrity | PROPOSAL | 02, 03 | F08–F15 |
| R01 | Official PackingSolver Python API exposes stability & max-weight-above | RESEARCH | 01, 02 | pin/install smoke |
| R02 | Unofficial binding omits upstream box stacking options | RESEARCH | 01 | adapter comparison |
| O01 | Pilot container/SKU, actual measurement, manual edit, report audience | OPEN | 05 §5 | user decision |

## Không được đánh đồng
1. **User intent ≠ Researcher proposal ≠ Local Agent approval.**
2. **Solver feasibility ≠ operational loadability ≠ certified safety.**
3. **Source-level inspection ≠ benchmark executed.**
4. **Original discussion recovered in part ≠ verbatim full transcript.**

## Kiểm tra trước khi SPEC lock
- Đọc lần lượt `05 → 06 → 07 → 02 → 03 → 08`.
- Với mỗi USER-DIRECT, xác nhận không bị đổi thành điều kiện kỹ thuật khác ý.
- Với mỗi PROPOSAL, yêu cầu phê duyệt/điều chỉnh; không mặc định user đã chọn.
- Với OPEN, ghi rõ thiếu thông tin; không tự suy diễn từ external repos.

## Original diagrams received subsequently
Original 8-step GUI/engine/renderer workflow, block diagram, core/data/engine/ui/storage tree, greedy EmptySpaces loop, and 3D model layer were supplied verbatim in a later user message. See `10_ORIGINAL_WORKFLOW_RECONCILIATION.md` for detailed preservation and decisions. Do not treat old technology choices as approved.

## Second historical source — initial 12-section project brief, provided subsequently
**Source context:** User later pasted “AI CONTAINER PACKING MVP — CÔNG CỤ MÔ PHỎNG & TỐI ƯU HÓA XẾP HÀNG VÀO CONTAINER BẰNG THUẬT TOÁN AI” (sections I–XII) and explicitly clarified this was **initial reference material, not mandatory requirements**. Its value and selective incorporation are documented in `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md`.

| Ref | Historical content | Classification | Status |
|---|---|---|---|
| B01 | Reduce loading-plan preparation time | USER-SUPPLIED INITIAL CONCEPT | KEEP product objective; measure end-to-end |
| B02 | 3D for visualization, explanation and training | USER-SUPPLIED INITIAL CONCEPT | KEEP/ADAPT demo, no operational sequence guarantee |
| B03 | Future WMS/TOS/BI interoperability | USER-SUPPLIED INITIAL CONCEPT | DEFER connectors; retain versioned neutral JSON |
| B04 | 90% fill, <2s solve, ΔCz ≤5% H | USER-SUPPLIED INITIAL CONCEPT | Historical aspirations, **NOT approved DoD** |
| B05 | GA/SA/OR-Tools, ML/GPU/RL | USER-SUPPLIED INITIAL CONCEPT | DEFER unless benchmark validates need |
| B06 | Dry/Reefer shared data model | USER-SUPPLIED INITIAL CONCEPT | ADAPT shared schema; distinct verified geometry and zones |
| B07 | Pallet, tank, open-top, flat-rack extensions | USER-SUPPLIED INITIAL CONCEPT | DEFER; outside rectangular-carton MVP |

**Priority rule:** more recent explicit clarification that the historical brief is *non-mandatory* controls how this source is interpreted. Do not relabel B-items as approved USER-CONSTRAINT. Their origin differs from independently verified technical facts and researcher proposals.

## 2026-11-18 decision event — user accepted independent review recommendations
**User message:** “Đồng ý với đề xuất của bạn”, following `Independent Critical Review — AI Container Packing MVP v3` delivered in this conversation.

| ID | Decision direction accepted | Still NOT approved |
|---|---|---|
| A01 | Two operator-facing goals: `CAN_ALL_FIT` and `BEST_FEASIBLE_PARTIAL`; required-first | exact solver pass/priority algorithm |
| A02 | Constraint enforcement matrix; Dry pilot first as default suggestion | actual Dry model/pilot, full Reefer support |
| A03 | SKU/lot measurement profile, per-side orientation mapping | concrete measurement tolerance / confidence values |
| A04 | Validation scope and no certification claims; separate run/status/error contracts | loading-path safety certification |
| A05 | Thin adapter, independent validator, documented JSON/unit contract | approved final schema or solver selection |
| A06 | Operator baseline pilot and measured value | KPI thresholds or evidence of results |
| A07 | MVP Pilot / MVP+ / Post-MVP slices, no default GA/GPU/LLM | SPEC gate, WORK ORDER, BUILD |

**Authority interpretation:** acceptance of proposal *direction*, not confirmation that all Open questions in file 05 §5 are answered. `12` is source of the recommendations; `13–15` are corresponding researcher drafts after the acceptance.

## 2026-11-18 — new explicit user intent

| ID | User clarification | Authority | Consequence |
|---|---|---|---|
| U40 | AI/agent is optional **from initial design**; human may only input data and agent helps as needed | USER-INTENT | Define optional advisor and agent-accessible service contracts, no mandatory model login; file 16 |
| U41 | Data input table / parameters can be changed | USER-INTENT | Versioned editable input, validation, stale-plan/replay, diff/approval for agent changes; file 16 |
| U42 | MVP must have **actual dynamic demonstration** tied to cargo data, not unrelated animation | USER-INTENT | Data-driven moving carton replay is mandatory MVP; file 17 |
| R40 | Provider routing, MCP API, auto-AI loop, insertion path verification and handler physics | PROPOSAL / OPEN | Probe or defer, do not imply user required all |

**Supersedes** earlier file-07 wording putting Play/Step in conditional MVP+: user explicitly requires it in MVP. This is not a mandate to certify operational loading paths or include AI model execution in pilot.

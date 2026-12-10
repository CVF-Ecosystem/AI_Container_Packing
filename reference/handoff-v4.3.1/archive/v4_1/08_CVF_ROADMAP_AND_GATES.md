# 08 — CVF Implementation Roadmap & Permission Gates
**PROPOSAL / REVIEW ONLY — KHÔNG ỦY QUYỀN BUILD**

CVF là governance framework ngoài ứng dụng; không điều khiển thuật toán solver hay workflow nội bộ của agent. Local Agent phải đọc Charter, Register, Source Index, `03_CVF_HANDOFF_CONTRACT.md` và bootstrap canonical CVF ở phiên bản hiện hành trước khi tạo workspace.

| CVF Phase | Mục tiêu | Deliverable tối thiểu | Gate |
|---|---|---|---|
| INTAKE | Ghi đúng lý do thực địa và user jobs | Product Intent, baseline, assumptions, exclusions | Người dùng xác nhận vấn đề |
| DESIGN | So sánh native/external/build, lựa chọn ranh giới | Audit, ADR đề xuất, UX concept, risk | Review kiến trúc |
| SPEC | Đóng băng interface, policy, fixture | schema, coordinate, constraints, acceptance, sample data | Người dùng chấp thuận SPEC |
| WORK ORDER | Phân quyền thực thi có giới hạn | phạm vi, outputs, owner, resources, stop rules | Cấp quyền BUILD cụ thể |
| BUILD | Local Agent triển khai theo WO | source, tests, package, logs | Không mở rộng scope âm thầm |
| REVIEW | Độc lập đối chiếu SPEC và evidence | test report, failures, constraint coverage, UX pilot | User quyết định sửa/chấp thuận |
| FREEZE | Chốt bản được kiểm chứng | release artifact, manifest, known limitations, rollback | User/authorized agent phê duyệt |

## Milestones kỹ thuật (không thay thế CVF phases)
- **M0:** Scope lock; pilot container/cargo; equipment data provenance.
- **M1:** Canonical schema + practical envelope + 22 fixtures.
- **M2:** Solver adapter + independent validator + provenance.
- **M3:** UX input/3D/report + stale-result handling.
- **M4:** Windows offline install + performance/security/dependency verification.
- **M5:** Operational pilot with measured cartons + review/freeze.

## Handoff scope đúng vai trò
**Web Researcher:** nghiên cứu source ngoài, đánh giá alternatives, mô hình nghiệp vụ và bằng chứng, đề xuất; không tự nhận đã benchmark.
**Local Agent:** đối chiếu canonical CVF, lập kế hoạch chi tiết, kiểm tra API/build/test trên máy, triển khai **chỉ sau gate WORK ORDER**.
**User:** duyệt scope, dữ liệu mẫu thực tế, lựa chọn trade-off và quyền build.

## Rollback / stop
- Unsupported required constraint, invalid geometry accepted, mismatch UID, stale result, thiếu nguồn container, license/security blocker: STOP/REVIEW.
- Đổi solver qua adapter mà không thay đổi canonical job/result; giữ bản release và evidence cũ.
- Không thay đổi Project Sources/CVF repo khi chưa có quyền.

## Note on initial product brief
The initial 5-stage technical plan mentioning GA/OR-Tools is **not** a mandated build sequence. Preserve only useful product outcomes (planning time, understandable 3D, portable output schema) and keep CVF INTAKE/DESIGN/SPEC/WORK ORDER/BUILD/REVIEW/FREEZE as the actual authority gates. See `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md`.

## 2026-11-18 User-accepted DESIGN direction — authorization boundary
Người dùng **đồng ý đề xuất phản biện độc lập** để cải thiện product/architecture, bao gồm P0/P1 priorities, Dry-first pilot mặc định, all-fit/partial intent, đo thực tế theo lot, độc lập kiểm tra và đo business value. **Đây không phải SPEC APPROVED hay WORK ORDER**.

- **G0 – Product:** user/local review of actual container pilot, cargo sets, mandatory vs optional, equipment data.
- **G1 – Solver:** install + actual-weight/options/objective/constraint capability probes.
- **G2 – Practical:** measurement data/allowance/rotation + provenance.
- **G3 – Integrity:** validator cannot pass invalid/stale plans; coverage and error statuses.
- **G4 – Usefulness:** paired manual baseline and operator task completion.
- **G5 – Packaging:** Windows offline/security/license/rollback.

These are **acceptance gates inside existing CVF phases**, not replacements for CVF's seven phases. Local Agent may use bounded REVIEW/VERIFY under agreed authority. BUILD requires separately accepted SPEC and scoped WORK ORDER.

## User-confirmed scope revision (2026-11-18)

- Add **agent-ready extension port** to DESIGN/SPEC, without mandatory AI integration in BUILD.
- **Move data-driven moving cargo Play/Step to MVP DoD** (no longer default MVP+). This is visualization of actual canonical placements with explicit route-verification disclosure; not a transport safety certificate.
- M1 SPEC must define ReplayManifest, editable input revision/hash/agent proposal boundary and exact mm→3D coordinate transform.
- M3 BUILD (only after WORK ORDER) must produce data-driven replay/Play-Pause-Step tied to UID+run+validated placements. Operational path checking remains separately scoped.
- DESIGN approval is not permission to build.

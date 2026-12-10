# 13 — DESIGN Direction & SPEC Delta — user accepted 2026-11-18

> **Status:** `DESIGN_DIRECTION_ACCEPTED` — **NOT `SPEC_APPROVED` / `BUILD_AUTHORIZED`**. This file is a traceable amendment to package v3, not a rewrite of the historical briefs and not a claim of implementation.
> Source: User agreement to `12_INDEPENDENT_CRITICAL_REVIEW.md` (P0-01…P2-10). The v3 source-level audit remains historical evidence, and verification gates remain open.

## 1. Decision register (Keep / Change / Defer)

| ID | Decision / treatment | Rationale | Gate / evidence |
|---|---|---|---|
| D01 | **Change:** objective becomes required-first, not generic volume knapsack | Filling empty space can exclude essential units | G0/G1, R34/R35 |
| D02 | **Change:** capability check ahead of solver; validator alone is not a repair solver | Native box restrictions may not cover 3D obstacles/door/path | G1, R37/R44 |
| D03 | **Change:** measurement per `(SKU,lot)` and 6 local faces | One global 10-mm allowance is neither generally safe nor efficient | G2, R36/R41 |
| D04 | **Change:** 3 independent status axes and explicit scope disclosure | Geometrically correct ≠ physically loadable; timeout ≠ invalid plan | G3, R38/R42 |
| D05 | **Keep/adapt:** official PackingSolver only **candidate for probe** | Python API exists, performance and package still untested | G1/G5 |
| D06 | **Keep:** independent validator with UID, AABB, kg, stale plan, coverage | Prevent silent or inconsistent invalid exports | G3, F08–F22 |
| D07 | **Change:** operational benefit evaluated against manual baseline | Solver latency and fill rate alone are not useful business KPIs | G4, R43/R46 |
| D08 | **Rescope:** one Dry carton pilot by default | Controls variables and scope, permits high-quality evidence | G0; Reefer separate gate |
| D09 | **Defer:** unsupported Reefer zones, field-verified sequence, complex pallets | Not credible without actual equipment and path constraints | Post-MVP or change G0 |
| D10 | **Defer:** GA/SA/RL/GPU, multi-solver orchestration, DB/TOS integration | No current evidence of better total value than native tools | New evidence required |

## 2. Goals / priority semantics (candidate contract)

### `CAN_ALL_FIT`
- Default **all declared cargo units** are targets of the all-fit question. If the operator explicitly defines a narrower target set, record that target and job revision; never hide excluded units. `required=true` remains non-droppable in partial mode. Final semantics need G0 user/local review.
- Result status: `ALL_TARGET_UNITS_PLACED`, `TARGET_UNITS_NOT_FOUND_IN_BUDGET`, or `TARGET_UNITS_PROVEN_INFEASIBLE` **only with solver proof accepted under declared constraints**.
- Never reinterpret timeouts or no candidate as proof of infeasibility. Feasible result must still independently validate; otherwise not accepted.

### `BEST_FEASIBLE_PARTIAL`
- Required units remain mandatory by policy unless user changes job requirements explicitly, causing new job revision.
- Optional unit selection lexicographic recommendation: (i) satisfy required + declared priorities/order preservation, (ii) maximize weighted optional units by policy, (iii) compare fill/load quality. Tie-breakers must be deterministic or logged.
- If no plan contains all required units, report that fact as a **failure of current goal**, not silently publish a policy-valid partial plan. Alternatives may be explored but need explicit user decision/new policy.
- UI must not expose GA vs heuristic as a mandatory choice; use capability-supported solver mode.

## 3. Constraint Enforcement Matrix — initial **unverified mapping**

Definitions: `NATIVE` = solver directly enforces; `CONSERVATIVE_ENCODING` = provably safe transformation documented; `POST_ONLY` = validator checks a candidate, no search guarantee; `UNSUPPORTED` = no accepted implementation. **Probe is required before stating a supported feature.**

| Constraint | Candidate behavior in official `box` | Validation | Policy for MVP Pilot | Verification |
|---|---|---|---|---|
| AABB containment/rotation | Likely NATIVE in pinned source | independent required | required | G1/F07/F16 |
| Unit counts/required-first objective | Objective semantics **UNVERIFIED** | UID accounting PASS/FAIL | required | G0/G1/R34/R35 |
| Total payload | Native max bin weight with explicitly supplied masses | independent total kg | required | G1/F12/R39 |
| Static rigid-body equilibrium | Native option exposed, **off by default** | upstream declared, not independent physics proof | optional/required only if policy says | G1/F13 |
| Max weight above | Native option exists in upstream; real carton strength unknown | independent conservative policy if required | only with input strength data | G1/F14 |
| Non-rectangular/3D forbidden zones | `box` direct `add_defect` not found in examined header; capability **UNVERIFIED** | POST_ONLY for geometry | exclude pilot if required | G1/R37/R44 |
| Door opening | solver does not demonstrate insertion path | geometric door precheck if implemented | disclose NOT_CHECKED if not done | G3/F17 |
| Valid loading route / forklift handling | UNSUPPORTED in current proof | NOT_CHECKED | not claimed | R38/F19 |
| Floor loading / carton deformation / securing | UNSUPPORTED without measured equipment/mechanics | warn or NOT_CHECKED | no certified claim | G2/R45 |
| Reefer airflow & zones | UNVERIFIED; not solved by simple interior dims | zone POST_ONLY / airflow NOT_CHECKED | Post-MVP | G0/G1/F18 |

**Unsupported handling:** required constraint `UNSUPPORTED` or `POST_ONLY` with no reliable way to find compliant candidates → no `validated operational mode`. Do not retry forever or call a rejected plan feasible. Differentiate **validated placement candidate** from **supported optimization feature**.

## 4. Measurement profile design

`CargoMeasurementProfile {sku, lot, nominal_mm, measured_mm?, sample_count?, measurement_method?, measured_at?, source, local_face_allowances_mm, uncertainty_policy, mode}`.
- Canonical dimensions are integer mm. `local_face_allowances` = `[x_negative,x_positive,y_negative,y_positive,z_negative,z_positive]` aligned to item local coordinate; when rotating a carton, map the face allowances by the same axis permutation (verify handedness/face sign for any end flips).
- `gap_mm` is spacing between cartons; `wall_clearance_mm` is spacing from cargo to boundary; **no double-addition**.
- Missing/unknown physical mass → reject/hold when payload validation is required. Missing measured dimensions → warning/hold per pilot policy, **never silently treat as measured zero bulging**.
- Source profile revision and selected mode are part of `job_hash`; revising either makes dependent plan `STALE`.

## 5. Release Claim Contract / safety wording

- UI/JSON/CSV/XLSX/PDF (if added) must retain `job_hash`, `preset_revision`, `run_id`, `plan_validation`, `required_check_coverage`, solver provenance and disclosure.
- Allowed claim: **“Đề xuất phương án xếp hàng đã qua những kiểm tra được liệt kê”**. Never claim physical loading feasibility, sea transport securing, reefer airflow or all door paths unless separately evidenced.
- UI copy: **“Mô hình 3D mô tả vị trí dự kiến; chưa kiểm chứng toàn bộ thao tác đưa hàng qua cửa và xếp thực tế.”**
- Persistent string `OPERATIONAL_SAFETY_NOT_CERTIFIED`. Playback: `UNVERIFIED_LOADING_PATH`. Do not write `SAFE_TO_LOAD` / `CERTIFIED` anywhere as positive status.

## 6. Solver Run vs Plan Validation — separate finite-state meanings

| Dimension | Allowed values | Interpretation |
|---|---|---|
| `run_state` | `DRAFT`, `RUNNING`, `COMPLETED`, `TIMEOUT`, `CANCELED`, `ERROR` | runtime lifecycle only |
| `plan_validation` | `VALIDATED_DECLARED_CHECKS`, `FAILED`, `INCOMPLETE`, `STALE` | independent checks of a candidate plan only |
| `constraint.status` | `PASS`, `FAIL`, `NOT_CHECKED`, `NOT_APPLICABLE`, `ERROR` | check-level evidence and coverage |
| `goal_result` | `ALL_TARGET_UNITS_PLACED`, `TARGET_UNITS_NOT_FOUND_IN_BUDGET`, `TARGET_UNITS_PROVEN_INFEASIBLE`, `REQUIRED_PLACED_PARTIAL` | scope-conditional business outcome |
| `disclosure` | `OPERATIONAL_SAFETY_NOT_CERTIFIED` | always visible, not a validation boolean |

`ERROR` and `TIMEOUT` may retain the last **independently validated** candidate with clear run attribution, but must never fabricate success for a new run or hide a stale result. `VALIDATED_DECLARED_CHECKS` requires all declared **required** checks PASS or true N/A (not required checks omitted); `NOT_CHECKED`/`ERROR` for required checks → `INCOMPLETE`.

## 7. Release scope slices and gate discipline

**MVP Pilot (target):** one **verified Dry** container profile, mixed rectangular cartons, required/optional intent, measurement profiles, nominal/measured/conservative mode, one solver adapter candidate, independent validator, 3D basic, import manual/CSV/XLSX, export JSON/CSV/XLSX, 2-run comparison if usability warrants, local Windows offline. **No transport safety certification.**

**MVP+ (conditional):** Play/Step education demo (with unverified sequence warning), PDF, extra Dry presets, richer 3D/explanations.

**Post-MVP:** actual Reefer restricted/airflow optimization, executable loading route, manual 3D drag/edit, complex pallet handling, multi-container fleet, WMS/TOS/BI adapters, RL/GPU.

**GO/NO-GO:** G0 user/local agreement on actual pilot; G1 installed solver+constraint objective; G2 measured cartons; G3 identity/geometry/status; G4 paired operator trial; G5 packaging and security. No “auto GO” on source-level review; CVF phases stay canonical.

## 8. SPEC lock checklist — pending, not answered by acceptance of this document

- [ ] Pilot Dry type, particular equipment interior/door/payload provenance and date
- [ ] Real cargo set(s), required/optional classes, priorities and handling policy
- [ ] Measurement collection strategy, declared vs measured tolerance and unknown handling
- [ ] What door fit checks can be represented, and what remains clearly NOT_CHECKED
- [ ] Canonical schema tested on actual job + two output runs
- [ ] Solver Windows wheel, API, objective, stability, required-constraint probes
- [ ] Manual baseline and user acceptance task design
- [ ] Pin dependencies/license/security; rollback and offline installer approach
- [ ] Explicit user SPEC approval and scoped WORK ORDER before product BUILD

## 9. Decision provenance

FACT: User said **“Đồng ý với đề xuất của bạn”** in this conversation after reviewing independent audit. This supports accepting improvement *direction*. It does **not** supply missing pilot details, approve implementation, or certify any algorithm/preset.

## Supplement — AI-ready interface + genuine dynamic demo (2026-11-18)

- Add input-versioned services and an optional `OptimizationAdvisor` / agent client boundary to **DESIGN**; built-in integration is **not** automatically in MVP.
- Add `ReplayBuilder` / `ReplayManifest` / playback UI to the **MVP core**. Carton motions must resolve to actual canonical UID, effective dimensions, validated placement, orientation, selected run/hash. This is not cosmetic animation.
- Sequence status and limitations must remain explicit; do not present presentation order as verified physical loading.
- Scope/testing/detail in docs 16 and 17. Older Play/Step MVP+ prioritization is superseded.

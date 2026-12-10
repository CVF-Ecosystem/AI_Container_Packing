# Technical Blueprint — AI Container Packing MVP (proposed SPEC)

**Status:** PROPOSAL / NOT APPROVED FOR BUILD. Applies to one container and rectangular cartons, Windows local-first.

## Architecture

```
Cargo CSV/XLSX/manual ─┐
Container preset/override ├─> Canonical Job (versioned JSON + hash)
Constraints & tolerance ┘               │
                                       ├─> Envelope normalization ─> Solver adapter
                                       │                              │
                                       │                     official packingsolver.box
                                       │                              │
                                       └────────> independent validator <─ placements
                                                              │
                                                    ValidationReport + PackingResult
                                                              │
                                              3D viewer / CSV / XLSX / JSON
```

No CVF agent orchestration inside app. CVF Workspace handles external authority, work order, review, freeze.

## Suggested Python domain contracts

- `ContainerSpec(id, version, interior_mm, door_opening_mm, payload_kg, prohibited_zones, source, verified_for_unit)`
- `CargoType(sku, nominal_mm, mass_kg, allowed_rotations, max_weight_above_kg?, support_policy?, measurement_profile_ref?)`
- `CargoUnit(uid, sku, batch?, stop?)`
- `PackingConstraints(goal: CAN_ALL_FIT|BEST_FEASIBLE_PARTIAL, unit_requirements, priorities?, required_checks, wall_clearance_mm, gap_clearance_mm, time_limit_s, safety_policy_version)`
- `Placement(uid, x_mm, y_mm, z_mm, dx_mm, dy_mm, dz_mm, orientation)`
- `Unplaced(uid, reason_code, detail, proven_infeasible: bool)`
- `ConstraintResult(check_id, status, method, evidence, assumptions)`
- `RunRecord(run_id, job_hash, run_state, objective_policy_id, solver_name, solver_version, time_budget_s, started_at, ended_at, error_code?)`
- `PackingResult(schema_version, job_hash, run_id, plan_validation, placements, unplaced, metrics, checks, solve_time_ms, disclosure)`
- `CargoMeasurementProfile(sku, lot?, nominal_mm, measured_mm?, sample_count?, measured_at?, source, local_face_allowances_mm, uncertainty_method?, selected_mode)`

**Canonical coordinate:** door-left-floor origin, +X to rear, +Y to right, +Z up. Half-open AABB. Conversion at solver boundary and documented tests. `orientation` is a permutation token not an Euler angle.

## Solver adapter v1

1. Convert effective carton envelopes into `packingsolver.box.InstanceBuilder` with explicit allowed rotations, weights, copies, objective, max payload.
2. Enable `set_static_stability(True)` if accepted by pinned official version. Pass `maximum_weight_above` for SKU when specified. Record option map; never silently drop.
3. **Goal contract before solver objective:** `CAN_ALL_FIT` targets every declared cargo unit by default (or an explicitly versioned operator-selected target set); `required=true` units are never silently dropped. `BEST_FEASIBLE_PARTIAL` permits missing only explicitly optional units according to priority/order rules, then optimizes secondary volume. `knapsack` with volume-based profit is not the universal default; choose one or more native solver passes only after verifying objective/constraint behavior. `NOT_FOUND_IN_BUDGET` is distinct from proven infeasibility. Record policy and version in each run.
4. Run solver in child process, enforce wall-clock timeout and memory/resource limits where OS supports them; capture exit/error; retain last valid result only when API permits.
5. Normalize solver placements into canonical coordinates, map every placement to unique UID, and call independent validator.
6. Before solve, evaluate the *Constraint Enforcement Matrix* (`NATIVE`, `CONSERVATIVE_ENCODING`, `POST_ONLY`, `UNSUPPORTED`). Required constraints unsupported by the solver or only post-checked without a demonstrated recovery strategy must block the corresponding **supported-mode claim**; do not silently drop them. The validator independently rejects invalid plans but is **not** an optimizer and cannot repair arbitrary failed candidates. See `13_SPEC_DELTA_DESIGN_DIRECTION.md`.
7. Supply real per-unit cargo mass explicitly. Official upstream may default omitted item weight to volume; never treat that default as physical kilograms.

## Validator checks (all independent of solver placement internals)

| ID | Check | Policy |
|---|---|---|
| I01 | job_hash/preset revision matches | hard |
| I02 | UID unique and complete accounting (placed XOR unplaced) | hard |
| I03 | SKU, dimensions, mass, orientation metadata match authoritative job | hard |
| G01 | nonnegative integer mm, positive extents | hard |
| G02 | within effective container geometry | hard |
| G03 | no AABB overlaps / forbidden zones | hard |
| W01 | payload and weight accounting | hard |
| R01 | allowed orientations | hard |
| S01 | minimum support ratio (if configured) | required when policy says |
| S02 | conservative max-weight-above (if configured) | required when policy says |
| E01 | rigid-body equilibrium result from solver | separate declared upstream check, not independent proof |
| D01 | door opening fit | NOT_CHECKED until implemented |
| D02 | full insertion path / executable loading sequence | NOT_CHECKED until implemented |
| F01 | floor point/area load | NOT_CHECKED unless supported with verified limits |
| RF01 | reefer airflow | NOT_CHECKED (zones only can be checked geometrically) |
| T01 | transit securing/dynamic loads | OUT OF SCOPE |

**Separate states:** `run_state = DRAFT|RUNNING|COMPLETED|TIMEOUT|CANCELED|ERROR`; `plan_validation = VALIDATED_DECLARED_CHECKS|FAILED|INCOMPLETE|STALE`; individual check `PASS|FAIL|NOT_CHECKED|NOT_APPLICABLE|ERROR`. `VALIDATED_DECLARED_CHECKS` means only the declared checks, never certification of operational safety. Required `NOT_CHECKED` or `ERROR` prevents this state; never display `SAFE_TO_LOAD`. Always show `OPERATIONAL_SAFETY_NOT_CERTIFIED`. `UNVERIFIED_LOADING_PATH` on exported operational drawings / playback unless evidence verifies the actual sequence.

## Practical envelope contract

`effective_axis = nominal_axis + allowance_negative_side + allowance_positive_side`. Define gap and wall clearance separately. Nominal volume for commercial fill rate, effective envelopes for collision. If envelope extends around nominal center, viewer should optionally render both nominal box and translucent effective envelope; never show inflated dimensions as actual carton dimensions.

## UI comparison and default

- **Fast functional pilot:** Python + local UI (Streamlit/Plotly) if speed and packaging acceptable.
- **Operational UX:** Python local API + React/Three.js if selection, clipping, camera, color, large-item rendering, interaction justify it.
- Avoid Electron until a bounded Windows packaging test establishes the value of native installer; browser-open localhost can be sufficient initially.

## Export contract

JSON bundle: `job.json`, `result.json`, `validation.json`, `container_source.json`, `manifest.json` with schema/version/hash. CSV/XLSX columns `UID,SKU,QtyIndex,X_mm,Y_mm,Z_mm,L_mm,W_mm,H_mm,Rotation,Weight_kg,Status,Reason`. 3D coordinates and exports must be from **same normalized placements**.

## Milestones subordinate to CVF seven-stage governance

- M0 research acceptance and scope lock (INTAKE/DESIGN).
- M1 canonical schema, presets, synthetic fixtures (SPEC).
- M2 solver adapter + independent validator (BUILD only after WORK ORDER approval).
- M3 viewer, input and export.
- M4 hardening, offline Windows package, reproducible tests.
- M5 review evidence, user acceptance, freeze.

These are engineering milestones, not new CVF phases. No automatic permission to BUILD.

## Future data interoperability (non-goal for MVP)
Canonical JSON contracts already proposed for input/result/validation are the **lowest-cost future interface** for WMS/TOS/BI consumers. Preserve schema version, UID, integer-mm units, mass unit, coordinate convention, container preset provenance, job hash and validation status. Avoid vendor-specific fields in domain core; if real integration is later requested, add a scoped adapter with authorization, audit/idempotency, reliability and rollback. **No live TOS/WMS/BI integration or orchestration is part of this MVP proposal.**

An initial concept brief also proposes GA/SA/OR-Tools, GPU/ML and extra container categories. They are **alternatives/long-term ideas, not mandatory modules**. See `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md`.

## Design update — accepted direction 2026-11-18 (not locked SPEC)
- A pilot profile must explicitly declare container type, cargo patterns, required-vs-optional units and constraints. Default proposal: **one verified Dry container, rectangular mixed cartons**; Reefer needs a separate capability gate.
- Measurement profiles are **by SKU/lot**, not fixed universal bulging. Per-side allowances rotate with local carton axes, clearances are separate. Missing mass or material dimension measurement must not silently become zero.
- All normalized plans, 3D views, exports and comparison runs share one immutable canonical `job_hash` and placement representation; changing preset/profile invalidates the old plan.
- JSON sketches, error semantics and status examples: `15_CANONICAL_CONTRACT_EXAMPLES_DRAFT.md` (draft, **not** approved JSON Schema). Constraint enforcement matrix: `13_SPEC_DELTA_DESIGN_DIRECTION.md`.

## DESIGN ADDENDUM 2026-11-18 — Optional agent surface + real data-driven playback

**User-confirmed direction:** the application is **agent-ready** by design (without mandatory AI runtime) and the **MVP has actual cargo-linked motion**, not only a 3D static viewer or generic animation. See `16_OPTIONAL_AI_AGENT_EXTENSION_CONTRACT.md` and `17_DATA_DRIVEN_3D_SIMULATION_CONTRACT.md`.

- InputService and OptimizationService must be callable via a shared internal interface from GUI and optional agent adapter; all modifications remain validated/versioned.
- Optional `OptimizationAdvisor` proposes bounded changes and rerun requests; it never bypasses the solver, validator, approval, costs or privacy rules. No custom orchestrator or built-in model router.
- Add `ReplayBuilder(ValidatedPlan, SequencePolicy) -> ReplayManifest` and `PlaybackViewer(ReplayManifest)` to architecture. Every replay step binds **UID, actual dimensions, final xyz, orientation, job_hash/run_id/plan_hash**; inputs changed means stale plan/replay.
- The demo must animate **actual cargo movement**; cosmetic camera orbit/fade-in alone cannot satisfy DoD. Motion not checked against insertion/handling constraints is explicitly `UNVERIFIED_LOADING_PATH`.
- Keep 3D procedural carton meshes as default; **no Blender dependency** required. A simple door-path geometry check is a separate capability probe, not a claim of operational loading safety.

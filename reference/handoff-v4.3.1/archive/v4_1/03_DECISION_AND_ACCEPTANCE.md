# Decision Matrix, Acceptance & Test Datasets

**Status:** Proposed evidence-based selection and tests. No benchmarks are claimed to have run.

## Decision rubric

Weights are **proposal**, not empirical performance scores. Each candidate must be scored only after comparable tests; do not invent rankings.

| Criterion | Weight | How measured |
|---|---:|---|
| Correctness + required constraint coverage | 30 | negative tests, validator disagreements, unsupported behavior |
| Practical carton fit + constraint enforceability | 20 | per-lot tolerance, obstacles, provenance, support cases; Reefer separately gated |
| Business-goal packing quality | 15 | required units placed first; then priority/optional and nominal volume under identical constraints/time |
| Latency + reproducibility | 10 | p50/p95, same fixture/seed/settings |
| Windows offline install | 10 | clean VM smoke, no network |
| Maintenance/security/licenses | 10 | release pin, SBOM, CVE, build provenance |
| UX and export | 5 | operator tasks, visual consistency |

**Decision rule:** correctness and required-business-objective hard gates. Any engine silently ignoring a required constraint or dropping required cargo to improve fill is disqualified regardless of fill rate. Compare official `box`, unofficial `box` + validator, LoadZa EP. `boxstacks` only on compatible homogeneous fixtures. If official `box` fails packaging, test fallback without expanding scope.

## Golden fixtures (expected properties, not solver-optimal layout)

| ID | Fixture | Expected |
|---|---|---|
| F01 | 1000×1000×1000 bin; eight 500³ boxes | 8 geometrically fit; no overlap |
| F02 | 1000×1000×1000 bin; nine 500³ boxes | at most 8; one unplaced if knapsack |
| F03 | 2350 mm width, five 450 mm cartons, 0 bulge | 2250 mm across possible |
| F04 | same, +10 mm each side, zero gap/wall | 2350 mm exact, no spare width |
| F05 | same, +10 mm each side, 1 mm gap | 5-across impossible |
| F06 | same, +15 mm each side | 5-across impossible |
| F07 | 600×400×300 item, only upright rotations | tip orientation rejected |
| F08 | overlapping two placed AABBs | G03 FAIL |
| F09 | duplicate placement UID with distinct positions | I02 FAIL |
| F10 | missing UID from placed and unplaced | I02 FAIL |
| F11 | unknown UID or wrong SKU/stop | I03 FAIL |
| F12 | 11,000 kg total vs 10,000 kg payload | W01 FAIL |
| F13 | top carton unsupported | S01 FAIL if support required |
| F14 | excessive load above fragile base carton | S02 FAIL |
| F15 | changed cargo after solve | I01 FAIL (stale result) |
| F16 | valid box with endpoint exactly at wall | G02 PASS (half-open) |
| F17 | carton exceeds door opening but fits interior | geometry may pass, D01 must FAIL or NOT_CHECKED |
| F18 | reefer preset with cooling-zone obstacle | obstacle overlap FAIL; airflow NOT_CHECKED |
| F19 | output order cannot be validated as loading path | label `solver order`, D02 NOT_CHECKED |
| F20 | manual placement edit | all affected checks invalidated/revalidated |
| F21 | forced timeout/solver crash | no false PASS, error with trace |
| F22 | JSON round-trip, export vs viewer | identical UID/placement/orientation |

## Benchmark protocol

- Same effective dimensions, SKU set, payload, rotations, support policy, hardware and time budgets (e.g. 2s/10s/30s), each 3–5 runs. Separate startup/import/solve/render times.
- Sets: 20DC/40HC mixed cartons, homogeneous cartons, fragile non-stackable, high-mass/low-volume, tight clearance, partial-fit, reefer obstacles, 100/500/1000 items.
- Report for each: `feasible`, `constraints_checked`, `not_checked`, placed/total, nominal fill, runtime, memory peak, result hash, warnings, stability status. No average fill across incompatible constraints.
- Quality comparisons only among fully policy-valid results. Keep failure reasons; `no placement found` is not mathematical infeasibility proof.
- UI tests: first-time operator enters 5 SKUs, selects preset, runs solve, locates unplaced items, exports; record completion, errors and correction time.

## Go / no-go gates

1. **Go official solver candidate** only after clean Windows installation, API/options verification, actual mass propagation, all-fit/partial objective tests, constraint enforcement coverage (post-validation alone may not suffice), no invalid plan accepted, and acceptable pilot runtime.
2. **Fallback unofficial** only if official blocked; explicitly downgrade upstream stability feature and implement conservative validation; record tradeoff.
3. **Fallback LoadZa** if compiled solvers impractical and independent tests establish acceptable quality/latency.
4. **Defer build** if equipment data or safety policy required by user cannot be sourced; do not pretend operational certification.

## Historical brief metrics and additional candidate checks
The user-supplied initial project concept contains **aspirational figures**, not approved measurable DoD: `fill ≥90%`, `solve <2s`, `ΔCz ≤5% container height`, and `unpacked=0 if possible`. Do not use them as hard gates; actual requirements depend on validated cargo/equipment, packing policies and benchmarking. The field-informed 85/90/98% discussion in file 05/06 remains contextual, not an acceptance threshold.

**Candidate additions U30–U33 (proposed, not automatically mandatory):** 3D playback as explanatory demo with unverified loading-path label; KPI/report gate integrity; schema-only future handoff without building live connector; Dry/Reefer preset differentiation and provenance. See full expected behavior and evidence in `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md` §6. These follow U23–U29 recorded in file 10 and are subject to SPEC scope decisions.

## Approved design direction / new test candidates (not yet signed-off SPEC)
User agreed to the independent review recommendations on **2026-11-18**. This is **direction acceptance**, not approval of solver choice, final test thresholds or BUILD.

New regression scenarios **R34–R46** are specified in `12_INDEPENDENT_CRITICAL_REVIEW.md` §6 and mapped to decisions in `13_SPEC_DELTA_DESIGN_DIRECTION.md`. At minimum G0–G3 must be addressed before SPEC lock. They complement—not replace—F01–F22 and U23–U33.

**Business-value evidence:** paired manual-vs-tool pilot per `14_PILOT_EVALUATION_PROTOCOL.md` (time to reviewable plan/export; required units; correction effort; validator rejection; user comprehension). Performance thresholds are measured then agreed, not inferred from the historical 2-second aspiration.

**No-build criterion:** if a tested existing workflow/tool meets the pilot better with less lifecycle cost, or required operational constraints cannot be enforced, recommend Use Native/Defer rather than BUILD.

## Revised MVP acceptance scope — user intent 2026-11-18

**MVP-required:** data-driven **cargo motion playback** bound to real `job_hash/run_id/plan_hash`, exact per-unit dimensions/UID/orientation/XYZ, controls and offline 3D operation. This supersedes the earlier classification of Play/Step as conditional MVP+ in file 07. Use test cases **SIM-01 through SIM-12** in file 17.

**Design-ready but optional implementation:** agent-accessible application operations and bounded `OptimizationAdvisor` contracts. Do not require model account, online access or model router for MVP. Before enabling any agent integration, test **AI-01 through AI-08** in file 16 and do comparative trials of incremental value.

**Specific non-goal:** data-driven motion is not automatically verified forklift/manual loading, safe transit, or an insertion path. Explicitly report checked vs unchecked route semantics.

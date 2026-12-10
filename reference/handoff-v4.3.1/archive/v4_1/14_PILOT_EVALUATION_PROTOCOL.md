# 14 — Pilot Evaluation Protocol (draft for SPEC)

**Status:** Direction accepted; methodology **proposed**, no results asserted. Actual operator pilot only after appropriate CVF execution/review permission, not implied by this file.

## Research questions
1. Does the tool produce a correct, reviewable proposal **faster or with fewer corrections** than the current planning method?
2. Does it keep every required cargo unit unless the operator **explicitly** changes constraints/requirements?
3. Can an operator identify unplaced items, constraints not checked, stale runs, and the distinction between geometric fit and field loading?
4. Does the chosen native solver satisfy pilot requirements on offline Windows with bounded runtime?

## Sample / fairness
- 3–5 historical real jobs scrubbed of personal/commercial secrets (with actual container and carton measurements where possible); at least one dense case, one mixed-SKU, one case **not all required fit**, and one near-width bulging case. If real jobs unavailable, use synthetic fixtures but label simulated evidence.
- For each job, use same allowed rotations, effective dimensions, cargo mass, priorities, equipment geometry and operator skill level in comparison; record differences explicitly.
- Current manual workflow may include Excel or existing software. Compare **end-to-end** not only solver time. Rotate task order/operators if feasible to reduce practice effects; report limitations in small samples.

## Outcome sheet per job (fill in only with actual evidence)
| Field | Method | Unit |
|---|---|---|
| `time_to_first_reviewable_plan` | from import start to validated inspectable proposal | sec/min |
| `time_to_final_export` | total operator effort until export | sec/min |
| `manual_adjustments` | number of required planning edits | count |
| `required_placed/required_total` | inventory check | count |
| `optional_priority_achieved` | policy-weighted declared optional selections | explicit policy value |
| `nominal_fill` | placed nominal CBM / verified nominal interior CBM | % |
| `effective_envelope_occupancy` | only when usable volume provenance defined | % or N/A |
| `validator_rejects` | independently rejected candidates | count |
| `required_checks_not_checked` | independent coverage audit | count |
| `first_time_user_success` | complete input → review warnings → export without assistance | yes/no + notes |
| `operator_warnings_understood` | brief teach-back, especially path/reefer safety | yes/no + notes |
| `solver_time_p50_p95` | repeated same hardware/budget; include cold start | sec |
| `Windows_offline_install_result` | clean target Windows VM/network off | PASS/FAIL/NOT_RUN |

## Target sign-off rule
**No fixed numbers in research phase.** User/local reviewer establishes meaningful thresholds only after observing baseline and sample variability; historical “90% fill” and “2s” are **not** acceptance requirements. A tool that improves fill but drops required units, fails required checks, or misrepresents operational safety is a **NO-GO** regardless of latency.

## Pilot gates
- G0: qualified input & known operator tasks.
- G1: selected solver can honor business goals/required constraints.
- G2: measured/declared data policy and provenance.
- G3: independent validation and coherent status/export.
- G4: measured usefulness, compared with baseline.
- G5: reproducible Windows offline package/security.

## Evidence deliverables (no fabricated data)
1. `PILOT_DATA_MANIFEST.csv` (sanitized ID, container source/revision, cargo measurement source, policy version).
2. `MANUAL_BASELINE.csv` and `TOOL_RESULTS.csv` comparable rows with input hashes/time runs.
3. `PROBE_FAILURES.md` with attempted invalid cases, reproducible logs and operator notes.
4. `PILOT_DECISION.md` (GO/REVISE/DEFER/USE_NATIVE) with limitations, owner and approval signature/date.

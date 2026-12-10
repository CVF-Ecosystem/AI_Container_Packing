# Single-container partial packing criteria

Finite, opt-in extension of the previously reviewed editable manifest and utilization display. Source: [technical contract § goal](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md), [baseline](../../reference/handoff-v4.3.1/00_CURRENT_MVP_BASELINE.md) and [utilization review](../reviews/container-utilization/independent-review.md). Scope excludes mixed required/optional priority, multiple containers, manual cancel, proof of global optimality and loading safety. Local independent review and admission precede BUILD.

## Single-container partial acceptance criteria

The existing all-fit goal remains the default. Partial is explicit opt-in for editable manifests only: all units in this tranche are optional/eligible, one selected ISO container and explicit declared payload are used. `BEST_FEASIBLE_PARTIAL` and `optional-count-then-nominal-volume-v1` are part of the frozen Job/goal and hash, distinct from all-fit. The declared ranking is optional placed count followed by optional nominal volume among validated candidates actually found; no claim of mathematical optimum or infeasibility follows from finite search. The inherited full-base support and unknown S02 semantics are unchanged.

| ID | Required result |
| --- | --- |
| P01 | Keep all-fit selected by default; explicit partial opt-in changes the frozen Job goal and identity and makes the scope/all-optional policy visible without silently changing previous snapshots. |
| P02 | Execute bounded one-bin native search and independently recheck accounting, geometry, payload, support, strength and goal. Nonempty partial candidate may succeed only with all applicable required checks passing; unknown S02, failed checks or zero placed produce no accepted partial Plan. |
| P03 | Show exact placed and unplaced target UID/lot/count from the selected snapshot, honest known or unknown reason and actual utilization based on placed BODY only, without a global optimality, fit or operational safety claim. |
| P04 | Export/reopen the validated nonempty partial snapshot with all target UIDs retained in JSON and CSV rows for placed and unplaced units; unplaced coordinates are blank and state explicit. Preserve legacy full-plan CSV and historical snapshots. |
| P05 | Test actual full/partial/zero-fit and payload-limited or oversized cases, missing strength and invalid candidates, option/stale behavior, fixed-time disclosure, JSON/CSV and legacy reopen on desktop/phone, including same-input before/after screenshots and exact evidence. |


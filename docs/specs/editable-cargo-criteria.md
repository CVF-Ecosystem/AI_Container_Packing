# Editable carton manifest — bounded integration criteria

This action extends the reviewed one-container ISO preset workflow to operator-entered carton manifests. Sources: the [ISO preset integration](iso-presets-criteria.md), [technical contract](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md) and [current finite review](../reviews/iso-presets/independent-review.md). It does not establish measured accuracy, real equipment capability, insertion-path safety, physical stability or field acceptance. Unknown strength semantics are inherited, including the required S02 rule; do not substitute a nominal zero limit or silently downgrade a required check.

## Editable cargo acceptance criteria

Supported data is a bounded manifest of one to 100 total required units, all in one selected ISO minimum-geometry container with a separately entered positive payload. Each row has SKU, lot, positive integer quantity, positive integer measured outer length/width/height in mm, positive unit gross mass in kg, and optional nonnegative maximum weight above in kg. Dimensions and limits are operator-entered claims, not independently verified observations; XYZ upright is the only supported rotation. Distinct lots and differing physical properties retain distinct identities. Missing maximum load is unknown, not zero. Before solver invocation, report INCOMPLETE and explain that an explicit 0 kg operational allowance prohibits loading above, while a positive declared allowance enables the corresponding check. Required S02 cannot be represented as PASS for unknown strength.

| ID | Required result |
| --- | --- |
| M01 | A local editable manifest adds and removes rows, exposes all declared fields, validates finite ranges and total quantity before solve, requires explicit selected preset and payload, and presents input failures without retaining a stale success. |
| M02 | Normalize accepted input into a frozen, versioned Job with unique deterministic per-unit identities and correct SKU/lot/property mapping, preserve entered source and explicit unknowns, and invoke one fresh native solver run under a finite budget. |
| M03 | Independently validate final candidate accounting, rotation, body dimensions, bounds, gap, payload, full-base support and weight above against the frozen Job. Missing load data is never invented; required failure and unknown remain accurately reported. |
| M04 | Report all-fit success only when every required unit is placed and every required applicable check passes. Incomplete placement, capacity or timeout is disclosed without a false infeasibility, verified-strength or partial-optimization claim. |
| M05 | Show correct selected-run cartons, identities, dimensions, count, unplaced units and limitations; preserve presentation-only unverified-path notice. Export JSON/CSV from the same frozen run and reopen on the same installation without mixing historical and current input. |
| M06 | Verify editable multi-row and differing-lot cases, known and missing/zero/exceeded strength, input bounds and malformed data, oversize or overweight outcomes, stale behavior, restart/reopen, CSV parity and historic ISO/fixture snapshots through actual local interface; record desktop/phone screenshots and bounded evidence. |


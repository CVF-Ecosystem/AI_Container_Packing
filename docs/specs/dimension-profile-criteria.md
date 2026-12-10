# Per-line dimension profiles

Finite extension of the reviewed editable manifest. Source: [technical contract §3](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md), [measurement guidance](../../reference/handoff-v4.3.1/06_MEASUREMENT_AND_FIELD_REVIEW.md) and [identified row margin review](../reviews/identified-row-margin/independent-review.md). Source is operator-declared; this action does not prove physical measurement, material strength or field safety. Independent review and action-specific admission precede BUILD.

## Per-line dimension profile criteria

Each editable row has a selected dimension mode. MEASURED uses its existing outer L/W/H triple; for legacy compatibility the existing schema stores the same triple in nominal and measured fields and the source is operator-declared, not independent measurement evidence. NOMINAL uses the entered L/W/H as nominal BODY. CONSERVATIVE uses entered nominal L/W/H plus physical bulge of each local minus/plus face exactly once. Face order is X−, X+, Y−, Y+, Z−, Z+. Physical bulge values are explicit integers from 0 to 100000 mm, each derived BODY axis at most 100000 mm. The six inputs start blank and all must be explicitly supplied, including zeros. Nonzero bulge on other modes is rejected. Virtual reserve remains exactly zero on all six faces in this tranche, including world Z; no reserve editing or automatic tolerance is introduced. XYZ is the only supported orientation. Existing eight-column CSV/XLSX rows remain the exact legacy measured default.

| ID | Required result |
| --- | --- |
| D01 | Show per-line mode and contextual dimensions with six nonnegative physical-face values for CONSERVATIVE, a correct derived BODY preview and clear operator-declared source; invalid/missing/unsupported inputs fail closed. |
| D02 | Build source-bound frozen Job, preserving the existing eight-key default identity and historical snapshots. The mode and physical faces change revision/hash when changed; equivalent explicit legacy measured default must not rewrite existing identity. |
| D03 | Derive BODY consistently from each selected mode for one-bin solver, prechecks, post-validation, partial goal, volume, row-margin display and exports; never double-add bulge or substitute virtual reserve. |
| D04 | Preserve CSV/XLSX eight-column import semantics and old JSON/CSV exports/reopen; selecting or editing a mode/face invalidates current result and never mutates saved snapshots. |
| D05 | Verify all three modes, asymmetric faces including Z, mixed rows, zero/negative/fractional/missing/oversized cases, changed-mode source/identity, all-fit/partial, input imports, historic reopen and no double-counting on real desktop/phone UI with same-snapshot before/after evidence. |


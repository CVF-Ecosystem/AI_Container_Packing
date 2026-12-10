# One-container utilization criteria

Finite presentation extension of the reviewed one-container workflow. Source: [result presentation and margins](../../reference/handoff-v4.3.1/07_RESULT_PRESENTATION_AND_MARGIN.md), [technical contract](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md), and [XLSX review](../reviews/cargo-xlsx/independent-review.md). This does not add a new optimization objective, export format, equipment measurement or physical loading claim. Action-specific admission and independent review precede BUILD.

## Container utilization acceptance criteria

The exact source is the selected validated snapshot's Job and Plan, not the current form or a later revision. Volume used is the sum of world-oriented BODY placement lengths × widths × heights in mm³, excluding reserve envelopes, clearances and gaps. Reference volume is the declared container interior L × W × H in mm³. Geometric unused volume is reference minus BODY volume, converted using 1 m³ = 1,000,000,000 mm³. Used gross kg is the sum of placed unit masses as resolved from that snapshot; remaining kg is declared payload minus used gross kg. Percentages use those same numerators and denominators. These are arithmetic model quantities, not a single empty region, real equipment measurement, load path, floor pressure, or proof that another item can fit.

| ID | Required result |
| --- | --- |
| U01 | Derive displayed volume used, reference volume, unused volume and percentage from actual BODY placements and declared container interior of the selected snapshot, with accurate units and transparent rounding. |
| U02 | Derive displayed used gross kg, declared payload, remaining kg and mass percentage from the same Job/Plan using exact decimal arithmetic or equivalent; resolve each placed UID once, retaining unplaced counts. |
| U03 | Preserve selected snapshot source and revision when switching or reopening old plans; inputs changed in the form must not silently alter a historical view, and missing, invalid or inconsistent data must not be rendered as a valid zero or success. |
| U04 | Distinguish unused geometric volume from contiguous clearance or fit guarantee and reference ISO minimum dimensions from a measured container; avoid false 0 or 100 percent from rounding and retain existing unverified-loading-path disclosure. |
| U05 | Verify exact hand-computed examples, at least one changed dimension/mass, rounding boundaries, source mismatch and invalid payload, both legacy and fresh snapshots, actual local UI, and desktop/phone before-and-after screenshots of the same Job. |


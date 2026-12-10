# Identified row width margin criteria

Finite explanation of an already placed row only, derived from [presentation contract §3–5](../../reference/handoff-v4.3.1/07_RESULT_PRESENTATION_AND_MARGIN.md), [geometry contract](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md), and reviewed [utilization](../reviews/container-utilization/independent-review.md). No new measurement mode, placement, hypothetical simulator or safety claim is introduced. Review the exact criteria and action before BUILD.

## Identified row margin acceptance criteria

For the selected placed UID only, in a rectangular declared Dry container and a validated frozen Job/Plan, supported orientation is XYZ with world Y as width. Derive BODY and uncertainty envelopes from the same Job, per-unit mode, reserve and placement. A row group is the unique set of envelopes whose X start/end and Z start/end exactly match the selected envelope. The usable Y span is declared interior width minus both Y wall clearances. Scan every placed envelope and every declared obstacle/restricted zone against that row's X/Z corridor; if another envelope intersects but is not an exact member, or a declared obstruction cannot be excluded, return N/A with reason. Touching X/Z boundaries alone has zero-area intersection. Never ignore an unselected item.

For sorted row envelopes, verify bounds and actual separation at least world Y gap g. BODY sum plus both Y reserves per item plus `(n−1)*g` is required span; residual equals usable width minus required span. Independently compute start slack, internal extra gaps above g and end slack from coordinates; they must be nonnegative and sum to the residual. Physical bulge is included once in BODY according to mode. Results describe only this identified row and snapshot, not total container unused width, a single contiguous opening, a physical measurement or proof that more cargo fits.

| ID | Required result |
| --- | --- |
| R01 | Selected UID resolves to one frozen Job/Plan/source and a unique compatible XYZ row with exact X/Z envelope cross section; enumerate row UIDs and modes and identify world Y. |
| R02 | Scan all placed envelopes and declared obstacles for corridor interference; unsupported geometry, ambiguous partial overlap, unknown clearance/reserve/gap, invalid source, bounds or overlap produce N/A and a concrete reason, never a fabricated number. |
| R03 | Show width, both wall clearances, usable span, BODY sum, reserves, n−1 minimum gaps, required span and residual; verify actual start/end slack and extra gaps reconcile exactly in mm without double counting. |
| R04 | Selection and historical reopen recompute from their own immutable snapshot, do not change Job/Plan hash or existing JSON/CSV exports, and preserve route and fit disclaimers. |
| R05 | Independently test multi-mode and mixed reserve/gap, different rows/layers, off-row interference and omitted UID, invalid/unsupported data, 0 and negative/inconsistent cases; verify same-snapshot desktop/phone before/after and actual selection through UI. |


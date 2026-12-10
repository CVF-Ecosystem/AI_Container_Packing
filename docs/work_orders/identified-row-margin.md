# Identified row width margin

Status: READY
dispatchKind: INITIAL

Operator requests an explanation of the selected carton's identified row in the existing local result viewer. Independent source review, action-bound activation and pinned pre-dispatch must precede BUILD. This is a read-only view of the current validated Plan, not new mode editing, a hypothetical layout, path checking, field measurement or a guarantee that more cartons fit. No external network, provider, credentials, new dependencies, installation or publication; existing 127.0.0.1 app and historical snapshots remain in scope.

## Scope, algorithm and guardrails

Backend computes a separate projection from the validated frozen Job/Run/Plan and injects it into the result view; the viewer selects the precomputed entry for each selected UID. Bind projection to Job/Run/Plan refs and reject mismatch. Do not change stored or exported snapshot; standalone viewer without bound projection displays N/A. No solver changes. Resolve selected UID, Job revision/hash, Run/Plan source and actual placements from the same frozen snapshot. Only supported declared rectangular Dry container, fixed XYZ orientation, world Y width and complete source, mode, clearance, reserve, gap and envelope geometry qualify. Use selected envelope's exact X start/end and Z start/end as the corridor cross section; include every placed envelope with exactly those extents, sorted by Y. Scan ALL placed envelopes, including unselected and non-target ones, plus each declared obstacle or restricted zone; an envelope with positive-area X/Z corridor intersection but nonmatching cross-section, any unresolved obstacle or ambiguous coverage yields N/A with a specific reason. An envelope merely touching a corridor edge does not intersect. Unsupported geometry, rotations, zone semantics or missing data must not be silently ignored; named N/A rather than 0. Do not invent a zone model or presume unknown features absent.

Verify each row envelope is within the declared usable Y span after both wall clearances, ordered and separated by at least declared world gap; require valid source/uniqueness and one unambiguous group containing selected UID. Derive world body sizes and local reserve faces using supported XYZ and snapshot mode: conservative includes physical bulge in BODY once, measured outer dimensions contain their physical bulge already, nominal uses its own specified size. Reserves are separate; world gap is never rotated as cargo. Use integer mm: usable = interior Y − Y-wall-minus − Y-wall-plus; required = sum(BODY world-Y) + sum(Y-minus + Y-plus reserves) + (n−1)×world-Y-gap; residual = usable − required. Independently reconcile residual against start slack + end slack + all inter-envelope extra gaps above minimum; if negative, violated or unequal, return N/A, not a negative positive-looking margin. Display row UIDs, each current source mode, all quantities and number of gaps, and precise N/A cause. Never infer an unplaced UID as part of the row.

The residual is total extra slack across positions and may be split; it is not a single continuous hole, smallest gap, fit guarantee, whole-container remainder or physical clearance. Keep existing declared-geometry and unverified-loading-path labels. Recompute on selection and after reopening the exact historic snapshot; do not mutate snapshot, Plan hash, Run or existing exports. Unsupported profiles must produce an honest reason. Protect against malformed/tampered snapshots and preserve existing validation rules.

Changes limited to `app/`, `preview/`, `docs/reviews/identified-row-margin/` and project continuity/documentation; preserve installed runtime, prior evidence/receipts and reference package. User-chosen exports remain unchanged. Actual UI and independent computation tests must cover legacy and new selected snapshots, same-row multiple sizes/reserve/modes, gap nonzero/zero, one row and separate row/layer, n−1 gaps, wall clearances and calculated position slack, intersection from an unselected UID, partially overlapping corridor/obstacle N/A, missing/invalid source, overlap, unsupported rotations and modes, and exact zero. Show selecting different UID recomputes rather than mutating Plan; JSON and CSV byte compatibility; desktop/phone before and after the same snapshot, with source hash and screen identified. Do not treat the reference fixture or visual mock as proof of real loading safety.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/identified-row-margin/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/identified-row-margin-criteria.md",
    "heading": "## Identified row margin acceptance criteria",
    "sha256": "ae27999aebd28e0abc851834d042d4e64ff406a11132c24d29fb8a5a11843ed4"
  },
  "milestone": {
    "id": "M2_IDENTIFIED_ROW_MARGIN",
    "consumer": "Local container planner",
    "outcome": "Explain modeled world-width residual for the selected, unambiguously identified row without implying extra fit",
    "checkpoint": {
      "trigger": "UI and finite geometry evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess full-corridor scan, exact arithmetic, source identity, N/A conditions and actual UI before acceptance"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "R01",
      "R02",
      "R03",
      "R04",
      "R05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/identified-row-margin/",
    "budgetMinutes": 240,
    "stop": "Stop on unsupported profile, missing geometry, ambiguous corridor, inconsistent accounting, unsafe effect or exhausted budget; display N/A or error without inventing a number",
    "next": "Independent review of exact implementation, geometry and browser evidence"
  },
  "rows": [
    {
      "id": "R01",
      "state": "NOT_STARTED",
      "gap": "Selected-row scope not yet derived",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/identified-row-margin/",
      "evidence": []
    },
    {
      "id": "R02",
      "state": "NOT_STARTED",
      "gap": "Whole-corridor interference scan not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/identified-row-margin/",
      "evidence": []
    },
    {
      "id": "R03",
      "state": "NOT_STARTED",
      "gap": "Two residual calculations not yet reconciled",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/identified-row-margin/",
      "evidence": []
    },
    {
      "id": "R04",
      "state": "NOT_STARTED",
      "gap": "Selection and historical identity not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/identified-row-margin/",
      "evidence": []
    },
    {
      "id": "R05",
      "state": "NOT_STARTED",
      "gap": "Finite geometric and UI tests not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/identified-row-margin/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full MVP, actual equipment measurement and field validation remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

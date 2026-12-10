# Single-container partial packing

Status: READY
dispatchKind: INITIAL

The operator requests a finite opt-in partial result in one container. This packet requires action-specific independent review, activation reconciliation and pinned pre-dispatch before BUILD. No external network, provider, new dependency, installation, publication, multi-container support or manual cancellation. Existing 127.0.0.1-only service, installed solver and editable 1–100-unit manifest are in scope.

## Goal, candidate and evidence

Default remains `CAN_ALL_FIT`. Offer explicit `BEST_FEASIBLE_PARTIAL` only for the current editable manifest; mark all target units optional/eligible for this tranche, no mandatory priority UI or mixed required/optional. Goal and `priority_policy_id=optional-count-then-nominal-volume-v1` must be frozen in Job and hash; existing all-fit snapshots and flows stay unchanged. Unsupported goal or policy fails explicitly. Keep the same selected one ISO bin, inventory, allowed XYZ, declared payload, body/gap and strength constraints. Respect the existing conservative full-base support and S02 unknown rule: blank load remains INCOMPLETE and cannot be silently mapped to zero or PASS. A gross mass over the whole target payload must not automatically block a subset that fits; individually oversized items may remain unplaced if the remainder validates, but do not invent per-item cause where no evidence supports it.

Within the finite native budget, rank independently validated candidate(s) by number of optional placed and then their nominal volume, recording actual observable attempts/options. Describe the displayed result as a candidate found in the budget; never claim global or lexicographic optimality merely from a single run. Required checks, source identity and unique UID accounting independently evaluated on final candidate are mandatory. If an invalid or failed-check candidate is produced, reject or classify failure; never present it as valid partial. Zero placed, unsupported or missing required evidence yields no accepted/exportable partial Plan. Do not call budget exhaustion proof of infeasibility. All-fit result from the opt-in goal may be shown accurately if validated. Preserve existing guarded process deadlines, no unbounded retry; manual cancel remains out of scope.

Display exact placed/unplaced UIDs, SKU/lot, counts, the selected goal and any evidenced reason or explicitly unknown; do not assert all-fit success for partial. Scene and utilization derive only from placed items and the selected frozen Job; show route and geometric-unused-volume caveats. Allow a user to inspect/export/reopen a validated nonempty partial Plan only. JSON preserves all target UIDs in placements or unplaced with unchanged canonical hashes/source; partial CSV accounts for each target UID exactly once, adds explicit placement state, and leaves coordinate/pose fields blank for unplaced entries. Preserve formula-safe escaping and do not invent reasons. Legacy/full-plan CSV bytes/columns and old same-installation snapshots remain compatible. Switching input/goal invalidates or clearly marks old current result; reopened archive keeps its original Job/goal.

Changes restricted to `app/`, `preview/`, `probes/m1_native_probe.py`, `docs/reviews/single-container-partial/` and project continuity/documentation records. Preserve reference package, prior evidence, receipts, old snapshots and repair history. User-chosen export destinations allowed; keep existing Host/Origin and local-only bounds. Test one-bin full fit, a real nonempty partial driven separately by payload and space/oversize, zero fit, blank S02, known zero/nonzero load, invalid candidate rejection, 1–100 units, unknown reason and exact UID accounting. Verify goal default and revision/hash changes, correct utilization, output JSON/CSV, restart/reopen partial plus prior legacy full, stale on goal/input changes, no unintended partial export, time-budget disclosure and no second bin. Capture before/after screenshots of the same input on desktop and simulated phone with version and screen identified. Preserve failed attempts and any repair audit under project convergence rules; no field or physical-safety claim.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/single-container-partial-criteria.md",
    "heading": "## Single-container partial acceptance criteria",
    "sha256": "5e0b2826016cdc650751f53bb80c67e3c203fb5bab559894036c1fdc248d4653"
  },
  "milestone": {
    "id": "M2_SINGLE_CONTAINER_PARTIAL",
    "consumer": "Local container planner",
    "outcome": "Explicitly opt into an honest one-container partial candidate with placed and unplaced unit accounting",
    "checkpoint": {
      "trigger": "Native/UI partial/full/no-fit evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review source identity, candidate checks, objective claims, roundtrip and compatibility before acceptance"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "P01",
      "P02",
      "P03",
      "P04",
      "P05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; docs/reviews/single-container-partial/",
    "budgetMinutes": 300,
    "stop": "Stop on missing solver, unsupported policy, invalid or unknown required checks, source mismatch, unsafe effects or budget exhaustion; preserve errors without fabricating a partial result",
    "next": "Independent review of source, native evidence, per-UID accounting and interface results"
  },
  "rows": [
    {
      "id": "P01",
      "state": "NOT_STARTED",
      "gap": "Opt-in goal and default not implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/single-container-partial/",
      "evidence": []
    },
    {
      "id": "P02",
      "state": "NOT_STARTED",
      "gap": "Partial search and independent validation not demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/single-container-partial/",
      "evidence": []
    },
    {
      "id": "P03",
      "state": "NOT_STARTED",
      "gap": "Per-unit partial disclosure not demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/single-container-partial/",
      "evidence": []
    },
    {
      "id": "P04",
      "state": "NOT_STARTED",
      "gap": "Partial export and legacy compatibility not demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/single-container-partial/",
      "evidence": []
    },
    {
      "id": "P05",
      "state": "NOT_STARTED",
      "gap": "Actual interface and negative evidence not recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/single-container-partial/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full MVP, verified real equipment and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

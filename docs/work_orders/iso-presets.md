# ISO minimum-geometry presets in the local packing workflow

Status: READY
dispatchKind: INITIAL

This proposed action requires action-specific independent review, activation reconciliation and pinned pre-dispatch checks before implementation. Existing receipts do not admit this new action. The operator requested 20DC, 40DC, 40HC and 45HC presets, one container, the existing five synthetic cartons and explicit payload. The action is local/offline; no provider, external network, package acquisition, installation, real cargo data or publication. Local browser via 127.0.0.1 and installed solver are in scope.

## Scope and implementation boundaries

Use the exact minimum internal and door dimensions in the source criteria, with the Table 3 provenance surfaced to the operator as minimum reference values; do not claim a generic size label is a type code or the dimensions measure an individual container. A real equipment configuration would require its own verified source. Door size metadata is reference geometry only; no door-path claim is made. Payload is never inferred from ISO, previous Job, a carrier default, fixture or a package. The input starts blank and a positive explicit kg value is mandatory before solve; validate unit, finite decimal, precision and range. Bind payload, chosen minimum dimensions, source and revision to the immutable Job and hash.

Support only the existing synthetic five-carton inventory and four presets, while preserving prior reviewed synthetic Job and snapshots. Execute a new bounded native solver invocation with one selected bin and supported XYZ orientation; do not force stacking or copy a historical Plan. Check final candidate independently against selected Job for required coverage, dimensions, bounds, rotation, gaps, support, load and payload; unsupported or unverified required checks cannot pass. A blank, invalid or 50 kg payload must yield a clear input or capacity failure with no current successful Plan. Do not call a time-budget or capacity failure a proof of general infeasibility.

The viewer computes all scene geometry and status from the selected Job and final Plan, including actual dimensions, counts, payload, label and run identity; switching configuration clears or marks previous result stale. Use original source for JSON/CSV and opening a snapshot in a later session. Existing same-installation historical snapshots must remain viewable and unchanged. The unverified loading-path disclosure remains visible. No claim of real equipment verification or physically safe loading.

Changes limited to project `app/`, `preview/`, `docs/reviews/iso-presets/` and the project continuity/documentation records needed to report this slice. Avoid touching prior review evidence, reference package, existing native runtime or activation receipts. User-selected export destinations are allowed. If using loopback, bind exclusively 127.0.0.1 with host/origin checks and bounded input; no other network access. Record exact invocations, input/output hashes, meaningful failures, desktop and phone before/after screenshots on the same workflow and local start/stop instructions. Actual review must assess four size presets, matching dimensions and valid explicit payload, numeric malformed/blank and below-weight failures, fresh search, all required checks, switching/stale behavior, JSON/CSV identity, restart/reopen, and legacy snapshot compatibility. Evidence is finite, not full product, operational loading, arbitrary cargo or field acceptance.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/iso-presets/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/iso-presets-criteria.md",
    "heading": "## ISO preset integration criteria",
    "sha256": "3064893b53e13058cec591d28ed173ca6abb1cf5770ee2da285a6ccab9982bd7"
  },
  "milestone": {
    "id": "M1_ISO_PRESETS",
    "consumer": "Local container planner",
    "outcome": "Select one ISO minimum-geometry preset and explicitly declare payload for a new checked synthetic five-carton packing run",
    "checkpoint": {
      "trigger": "Four-preset workflow, negative tests and evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review evidence, source attribution, historic reopen and scope limits; accept the finite slice or return concrete findings"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "C01",
      "C02",
      "C03",
      "C04",
      "C05",
      "C06"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/iso-presets/",
    "budgetMinutes": 240,
    "stop": "Stop on missing attributed geometry, absent or invalid explicit payload, unsupported encoding, unverified required checks, unsafe effects or exhausted budget; record failures without changing constraints",
    "next": "Independent review of exact implementation, each preset, evidence and compatibility"
  },
  "rows": [
    {
      "id": "C01",
      "state": "NOT_STARTED",
      "gap": "Preset geometry and explicit payload input not yet integrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    },
    {
      "id": "C02",
      "state": "NOT_STARTED",
      "gap": "Fresh native solve per preset not yet established",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    },
    {
      "id": "C03",
      "state": "NOT_STARTED",
      "gap": "Independent validation per selected Job not yet established",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    },
    {
      "id": "C04",
      "state": "NOT_STARTED",
      "gap": "Dynamic scene and result identity not yet established",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    },
    {
      "id": "C05",
      "state": "NOT_STARTED",
      "gap": "New and legacy snapshot compatibility not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    },
    {
      "id": "C06",
      "state": "NOT_STARTED",
      "gap": "End-to-end preset and error evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/iso-presets/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full M1, arbitrary cargo, verified equipment and field validation remain incomplete",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

# Editable carton manifest on one container

Status: READY
dispatchKind: INITIAL

The operator authorizes a bounded editable carton manifest in the existing local one-container workflow. This packet is proposed, not evidence of admission. Independent review and action-bound activation/pre-dispatch checks are required before implementation. Prior action receipts and earlier successful reviews do not admit this change. No external network, provider, keys, package installation, publishing or new service exposure; existing local 127.0.0.1-only application and installed native solver may be used.

## Input and behavior

Support one to 100 total cartons across editable rows. Each row captures SKU and lot (nonempty trimmed text, maximum 80 characters each, no control characters), quantity (positive integer, aggregate at most 100), measured outer L/W/H (positive integer mm, each at most 100000), unit gross mass (positive finite kg, at most three fractional digits), and optional maximum weight above (blank unknown or finite nonnegative kg, at most three fractional digits). Use bounded input size; reject missing, duplicate-key, nonfinite, negative, fractional dimensions/quantity, invalid precision, zero total or over-100 units, and unsupported profiles explicitly. Preserve meaningful Unicode, prevent script injection, and neutralize spreadsheet formula prefixes after leading whitespace or controls in CSV while recording the export rule. Quantity is an integer; never parse a malformed value by truncating it.

Make allowed rotations upright XYZ only and validate physical body, gap, clearance and selected ISO dimensions from the frozen Job. Each unit receives a stable unique UID, and rows with different SKU, lot, size, weight or other constraints must not be merged in a way that loses identity. The operator supplies dimensions and optional load as input; do not assert they were independently measured or that carton strength has been physically verified. Payload remains a separately required explicit positive kg value. User changes invalidate the displayed current result, without overwriting historic snapshots.

Blank maximum weight above means **unknown**, never a fabricated zero strength. Before invoking the solver, report INCOMPLETE for a blank limit and explain that the user may enter 0 kg as an explicit operational allowance to prohibit loading above, or enter a positive declared limit. Do not invent support capacity. Apply inherited required S02 semantics: unknown strength makes S02 NOT_CHECKED and the Plan INCOMPLETE if no required FAIL. If the product cannot encode this without weakening an existing check, fail closed and state that limitation. Known zero is a user-declared zero operational allowance, not a measured crushing strength, and cannot carry a positive load; known nonzero uses the declared conservative descendant-load rule and full BODY base support. No physical safety certification or claim of general stability.

Call the pinned solver in a bounded subprocess on one selected ISO bin and the new frozen Job. Keep search, postprocessing and independent final checks separate. Required all-fit outcome is success only when every required UID is placed and required checks pass; show missing/unsupported/failing/unknown checks and unplaced items. On insufficient room, insufficient payload, timeout or no candidate, show an accurate diagnostic, no automatic second container and no proof of global infeasibility. Do not claim optimal partial packing. Preserve the solver artifact identity and immutable Job/Run/Plan refs, hashes, data and check evidence. For unsupported feature combinations, report explicit unsupported status.

Keep the prior fixture and ISO workflows and same-installation historic snapshot reopen unchanged. New result UI, replay, JSON and CSV must derive from the current frozen Job and final Plan: actual entered labels, quantity, placement, size, unit mass, run and container metadata. Preserve an explicit unverified loading-path disclaimer. Validate exact source consistency on reopening, reject tampered JSON and clearly identify historic output. No arbitrary filesystem routes. If loopback is used, bind only 127.0.0.1, validate Host and Origin, and bound request/file sizes. User-selected export locations are in scope. Changes limited to `app/`, `preview/`, `docs/reviews/editable-cargo/` and project continuity/documentation. Preserve earlier review evidence and activation receipts.

Test at least: two distinct lots, multiple quantities, known positive/zero/blank strength, at least one 1-unit and one 100-unit boundary, invalid 101/0/fractional/NaN-like fields, missing required input, payload too low, carton oversized and no validated all-fit candidate, changed input after success, export JSON/CSV/restart/reopen and tamper, old ISO and old synthetic snapshots. Capture direct evidence from real UI and desktop/phone screenshots of the same workflow before/after where baseline exists; provide local start/stop instructions and record exact execution environment, assumptions and limits. A passed finite test is not general safety, full M1 or field acceptance.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/editable-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/editable-cargo-criteria.md",
    "heading": "## Editable cargo acceptance criteria",
    "sha256": "4b367579c087cfd6910ac7246bf2264d790791e3a62586e3da96a9fef0e90068"
  },
  "milestone": {
    "id": "M1_EDITABLE_CARGO",
    "consumer": "Local container planner",
    "outcome": "Enter a bounded carton manifest and receive an accurately validated one-container result with source-preserving replay and export",
    "checkpoint": {
      "trigger": "Manifest workflows, negative tests and evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review input fidelity, exact solver output, unknown constraints, historical compatibility and evidence; accept or return concrete findings"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "M01",
      "M02",
      "M03",
      "M04",
      "M05",
      "M06"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/editable-cargo/",
    "budgetMinutes": 300,
    "stop": "Stop on unsupported encoding, invalid input, unsafe effects, inability to preserve required checks, missing solver, or exhausted budget; preserve observed failures and do not invent results",
    "next": "Independent review of actual implementation, evidence and limitations"
  },
  "rows": [
    {
      "id": "M01",
      "state": "NOT_STARTED",
      "gap": "Editable bounded input and rejection evidence absent",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    },
    {
      "id": "M02",
      "state": "NOT_STARTED",
      "gap": "Fresh Job and native mapping evidence absent",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    },
    {
      "id": "M03",
      "state": "NOT_STARTED",
      "gap": "Independent generalized finite checks absent",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    },
    {
      "id": "M04",
      "state": "NOT_STARTED",
      "gap": "Incomplete and unknown outcomes not yet shown",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    },
    {
      "id": "M05",
      "state": "NOT_STARTED",
      "gap": "Manifest-derived replay and historical reopen not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    },
    {
      "id": "M06",
      "state": "NOT_STARTED",
      "gap": "Actual interface evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/editable-cargo/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full M1, representative workloads, actual container verification and field acceptance remain incomplete",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

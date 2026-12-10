# M1 offline Job-to-plan integration

Status: READY
dispatchKind: INITIAL

This is a proposed bounded IMPLEMENT action. READY identifies the packet state; it is not a review or an action-bound activation receipt. The user requested continuation to a local Job → compute → one-container Plan workflow. Dispatch requires review, activation reconciliation and the pinned pre-dispatch checks for these exact packet bytes. Existing wheel-acquisition and probe receipts do not automatically admit this action.

## Scope and inputs

Build a small Windows local interface and launcher; prefer Python/Tk and local browser viewer, while a loopback-only browser route is acceptable if necessary. Reuse the already reviewed installed official `packingsolver` 0.1.1373 artifact and sealed `reference/handoff-v4.3.1/examples/job_stacked_positive.json` (SHA-256 `b63f9bc0a90e30c8c27b4b5364ce8beff509ccad6d6b31a30dc70a5b4f96d338`). Use only this synthetic Job and a clearly distinct, hash-bound derivative with payload below 54 kg for the negative test. This is not arbitrary Job support: reject malformed, altered or other inputs/profiles explicitly until they are implemented and checked. No network, provider, key, package download or installation, service exposure, publication, live cargo data or real equipment claim is authorized. Browser display of files or loopback is permitted; if a local server is used, bind only 127.0.0.1, validate Host and request origin, bound input size and do not permit arbitrary file access. Stop the local process after verification.

Allow changes only in bounded project families `app/`, `preview/`, `docs/reviews/m1-integration/`, and project-owned continuity/documentation records needed to report this slice. Preserve prior reference artifacts and probe evidence; do not modify solver installation or receipts. Output evidence must identify exact paths, commands, and source hashes. User-initiated JSON and CSV exports may be written only to the location chosen through the local UI. Do not add dependencies or change project-wide Python environments.

## Behavior and finite evidence

- The normal path reads a frozen selected Job and launches a **fresh** bounded native solve in a subprocess. The prior Run or hand-authored Plan is not a substitute. Retain actual run identity, solver artifact identity, options, state, input snapshot and final candidate after postprocessing; enforce a finite timeout and capture failures. Never silently substitute, fabricate or mark old results as current.
- Independently validate final output against the frozen Job: UID and required coverage, permitted orientation, integer mm, bounds, overlap, clearance/gap, payload, support and declared limits; do not trust solver feasibility alone. Required unknown, failed, unsupported or unavailable means the output cannot be labeled successful. Record each check's true scope and status. A finite reference checker is not a general production validator.
- Positive case: use the five-carton Job and report 5/5 and 54 kg only after required checks pass. The view, selection, playback and exports derive from the exact same resulting Plan, Run and Job. Keep `PRESENTATION_ORDER` / `UNVERIFIED_LOADING_PATH` visible: replay is an illustration, not a checked insertion route.
- Negative case: create a separate identifiable Job revision with payload below the actual total; preserve its source/hash and show a meaningful not-all-fit/error outcome. Independent payload and goal checks must prevent a success even if a solver returns or repairs an incomplete candidate. Do not assert infeasibility unless a proof exists.
- Support JSON bundle export and reopening in a new application session, including exact Job, Run, Plan and source identity validation, plus CSV reflecting the same actual Plan. Reject tampered/mismatched bundle data with an actionable message; do not silently load it as current. Changing selected input invalidates current output or clearly marks it stale; a reopened historic result stays tied to its original input.
- Test through the actual interface: local launch, select Job, compute, inspect item, replay controls, export JSON/CSV, exit, reopen bundle in a new session, compare UIDs, positions, orientations, hashes and CSV values, then run negative payload and confirm prior success is not shown as new. Exercise stopped/missing-solver/error paths as applicable. Capture reproducible evidence and screenshots of the same workflow at desktop and phone sizes where the local browser view supports those sizes, with explicit missing-baseline evidence if unavailable. Supply local start/stop instructions. One positive synthetic case does not prove general packing, safe loading, field performance or full MVP acceptance.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/m1-integration/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/m1-integration-criteria.md",
    "heading": "## M1 integration criteria",
    "sha256": "c4cadbb5e10f3c4e57b83e2d4ddf0e9e8186d3f537fc8f09db077b0e1685b048"
  },
  "milestone": {
    "id": "M1_LOCAL_INTEGRATION",
    "consumer": "Local planner and development team",
    "outcome": "A locally usable synthetic Job to fresh checked single-container Plan, replay and cross-session export/reopen workflow",
    "checkpoint": {
      "trigger": "Implementation and finite positive/negative evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review actual interface, evidence, source identity and limitations; accept or return findings for this slice"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "I01",
      "I02",
      "I03",
      "I04",
      "I05",
      "I06"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/m1-integration/",
    "budgetMinutes": 240,
    "stop": "Stop on missing admitted native artifact, unsupported profile, unsafe effect, failed required check, inability to isolate local access or exhausted budget; record failure and preserve prior evidence",
    "next": "Independent reviewer evaluates exact source, positive and negative evidence and product limits"
  },
  "rows": [
    {
      "id": "I01",
      "state": "NOT_STARTED",
      "gap": "No admitted interactive fresh run flow yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    },
    {
      "id": "I02",
      "state": "NOT_STARTED",
      "gap": "No integrated independent final-result check yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    },
    {
      "id": "I03",
      "state": "NOT_STARTED",
      "gap": "No linked fresh validated run and replay yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    },
    {
      "id": "I04",
      "state": "NOT_STARTED",
      "gap": "No end-to-end negative payload evidence yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    },
    {
      "id": "I05",
      "state": "NOT_STARTED",
      "gap": "No cross-session export and reopen evidence for a fresh run yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    },
    {
      "id": "I06",
      "state": "NOT_STARTED",
      "gap": "No user-flow verification for this integration yet",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/m1-integration/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Integration and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full M1 and real-world validation remain incomplete",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

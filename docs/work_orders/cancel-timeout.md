# Local solve cancellation and timeout

Status: READY
dispatchKind: INITIAL

The operator requests cancellation and accurate timeout UX. This action requires independent review, action-specific activation and pinned pre-dispatch before BUILD. No external network, provider, credentials, new dependency, install, publication, timer-setting UI or arbitrary process termination. Existing local 127.0.0.1 service and installed solver remain in scope; native 15-second and outer worker 22-second budgets remain unchanged.

## Lifecycle and race boundary

Keep legacy synchronous `POST /solve` semantics compatible with existing callers. UI starts a solve with a unique app-owned lowercase 32-hex request ID in `X-Solve-ID`; `POST /cancel` accepts the same ID. Validate identifiers and bound resources; cancellation must only terminate the matched live worker created for that request. Support cancel before registration via bounded, expiring tombstone or equivalent, avoiding a registration race. Bind token, Job/revision, process, result and terminal state, use a lock or equivalent atomic ordering for cancel vs publication, avoid duplicate IDs and protect local Host/Origin/size boundaries. Bound concurrent runs and tombstone retention; no ability to target unrelated PID. Invalid/missing token and repeated cancel are safe and explicit.

When cancel wins before publication, terminate the real Windows worker and wait/reap it, report CANCELED, with no Plan, CSV or new published result for that run. A previously saved immutable snapshot remains intact; current in-flight view is cleared/marked unavailable and never substituted with old data. After publication has atomically committed, completed result wins; late cancel cannot remove it or kill a subsequent run. Concurrent start and stale responses must not allow a cancel or late completion to affect the new request. Disable or state-guard controls during pending cancellation, restore them after terminal outcome, and prevent an old response from changing current UI after a form edit or new request. A closed browser or client abort must not be confused with proof that the worker stopped.

The native 15s budget and external 22s process deadline apply across attempts. If the actual native return exposes a candidate from the same Run at timeout and independent required checks and goal pass, the UI may show it as TIMEOUT with a clear budget/no-optimality limitation; preserve Run ID, source and actual evidence. A hard kill without a safely returned candidate yields TIMEOUT without Plan/view or export. Cancellation and solver error remain distinct; failed/unknown validation never becomes success and no old run may be rebranded. If native incumbent behavior cannot be observed, mark actual capability NOT_RUN and use clearly labeled simulated UI tests only, without claiming runtime support. No proof of infeasibility from timeout.

Bounded paths: `app/`, `preview/`, `probes/m1_native_probe.py`, `docs/reviews/cancel-timeout/`, and project continuity/documentation. Preserve old snapshots, prior evidence and receipts; user-selected existing export destinations remain unchanged. Verify actual Windows subprocess cancellation while running, process reaped, snapshot absence and retained prior data; concurrent A/B, cancel-before-start, repeated/late cancel, completed-before-cancel, direct legacy no-token solve, input change and new solve, native timeout with valid incumbent when observable, hard timeout without candidate, crash and failed checks. Use a controlled finite process/fixture as needed, identify simulation versus real native evidence. Capture same workflow before/after on desktop and simulated phone and document local start/stop. Review the actual implemented actions and outcome without a provider-backed governance claim.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/cancel-timeout-criteria.md",
    "heading": "## Cancel and timeout acceptance criteria",
    "sha256": "f5c3dcbb4d7afaab77334366cd2d9488f2c08b5195559f27c64f997020c95bb0"
  },
  "milestone": {
    "id": "M2_CANCEL_TIMEOUT",
    "consumer": "Local container planner",
    "outcome": "Cancel the active computation safely and see accurate timeout or completed results without mixing runs",
    "checkpoint": {
      "trigger": "Windows process, race and UI evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess lifecycle truth, cancellation/publication ordering, timeout evidence, compatibility and limitations"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "T01",
      "T02",
      "T03",
      "T04",
      "T05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; docs/reviews/cancel-timeout/",
    "budgetMinutes": 300,
    "stop": "Stop on unowned process identity, uncaught publication race, unknown worker termination, unsafe effect or budget exhaustion; preserve evidence and avoid fabricated completion",
    "next": "Independent review of exact process, timeout, race and browser evidence"
  },
  "rows": [
    {
      "id": "T01",
      "state": "NOT_STARTED",
      "gap": "Cancel UI and per-run identity not yet implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cancel-timeout/",
      "evidence": []
    },
    {
      "id": "T02",
      "state": "NOT_STARTED",
      "gap": "Actual worker terminate/reap not yet observed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cancel-timeout/",
      "evidence": []
    },
    {
      "id": "T03",
      "state": "NOT_STARTED",
      "gap": "Cancel/publication and stale races not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cancel-timeout/",
      "evidence": []
    },
    {
      "id": "T04",
      "state": "NOT_STARTED",
      "gap": "Timeout and cancellation classification not yet verified",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cancel-timeout/",
      "evidence": []
    },
    {
      "id": "T05",
      "state": "NOT_STARTED",
      "gap": "Windows and browser evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cancel-timeout/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full MVP, real equipment validation and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

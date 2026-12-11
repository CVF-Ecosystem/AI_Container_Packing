# Desktop D1 native Windows delivery

Status: READY
dispatchKind: INITIAL

The owner authorizes D1, bounded by `docs/specs/desktop-d1-criteria.md`. Inherit the independently reviewed local solver and validator and their existing package; use installed .NET Framework csc for native WPF. No product implementation before independent action admission and trusted pre-dispatch. This action provides local native UI, a bridge to the real local solver, packaging and finite product verification. No provider, dependency acquisition, external calls, deployment or field claims. D2–D6 remain open.

Install only the isolated named D1 product under `%LOCALAPPDATA%\ContainerLabDesktop-D1\app`; its per-user lot data and runtime state belong under `%LOCALAPPDATA%\ContainerLabDesktop-D1\data`; its Start shortcut is `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Container Lab Desktop D1.lnk`. The packaged installer may create only these product paths, and verification may clean only precisely identified artifacts it created there. Preserve unrelated data and earlier releases. Verify an actual standard medium-integrity account and capture exact identities and paths. Host network must not be disabled. A proven isolated network may establish offline verification; otherwise record full OS disconnection as unobserved and do not claim D05 complete. Normal use must have no browser or visible console, and exit must reap spawned child processes. Run and store the actual validated 5/5, 54 kg result under a named saved lot; reopen the same lot after process exit.

The reviewer must independently evaluate both the packaged deliverable and the exact acceptance evidence; no completion if any required check fails or isolation is unobserved. If repair fails once, retain evidence and enroll the required convergence assessment before dependent repair. All changes and temporary files are confined to the allowed paths and explicitly named per-user installation paths. Commit only under existing orchestrator authority.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d1-criteria.md",
    "heading": "## Desktop D1 acceptance criteria",
    "sha256": "ac71d66b79333a39b6d75be530d6a3a45e7df20f4de6508afc416b208557f4f5"
  },
  "milestone": {
    "id": "DESKTOP_D1",
    "consumer": "Windows container planning user",
    "outcome": "A native Windows window saves, solves and reopens a named five-carton lot",
    "checkpoint": {
      "trigger": "Packaged workflow, account, isolation and cleanup evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review actual solver output, named persistence, installation and boundaries"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "D01",
      "D02",
      "D03",
      "D04",
      "D05",
      "D06"
    ],
    "owner": "Local implementation worker",
    "output": "desktop/; scripts/; packaging/; .cvf/runtime/; release/desktop/; docs/reviews/desktop-d1/; project continuity and documentation records",
    "budgetMinutes": 360,
    "stop": "Stop on missing solver or validator, failed native result, data loss, unapproved network effect, unbounded cleanup or changed scope",
    "next": "Independent review and required gates before any D1 completion claim"
  },
  "rows": [
    {
      "id": "D01",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    },
    {
      "id": "D02",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    },
    {
      "id": "D03",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    },
    {
      "id": "D04",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    },
    {
      "id": "D05",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    },
    {
      "id": "D06",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d1/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D1 implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "D2–D6 and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

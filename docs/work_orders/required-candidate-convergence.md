# Convergence recovery — preserve valid native candidate

Status: READY
dispatchKind: INITIAL

The first admitted repair for W01–W04 preserved the 310 mm Job but a real native counterexample shows that applying a dominant required-unit score to every mixed partial search returned 2 units where the previous native result returned 3 valid units. Preserve original failure, prior package, rejected first repair, exact causal evidence and all related elapsed cost. This successor is blocked until independent review accepts the Repair Convergence Admission bound to its exact bytes.

Run original unchanged Knapsack and retain any independently validated nonempty required-complete candidate under existing count-first then nominal-volume ranking. Preserve the existing conditional no-stack OpenDimensionZ alternate as the second slot when its original condition applies. If that existing alternate is inapplicable, no validated nonempty required-complete candidate exists, and the original call returned with time remaining, use the second slot for one boosted Knapsack retry on the same Job/UIDs/geometry/source with exact required-dominating score and copies_min. Never replace a valid original candidate by the boosted retry. Maximum two native calls in total; no extra call after either second-slot choice. Both share one native 15 s and worker 22 s deadline, cancellation and independent final validation. If no time or safe representable exact score, fail truthfully without a Plan; no optimality or infeasibility assertion.

Test both fixed 310 mm failure and 3 kg count-rival counterexample in both input orders with original raw candidate retained; include zero/required-infeasible, all-fit/optional, timeout/cancel and relevant max-score cases. Preserve and rerun prior feedback rehearsal using actual native 300→310 and Excel, validate both archived exports/JSON/CSV/XLSX and make reproducible local Windows ZIP. Independent review compares outputs and certs; no source user snapshot or past evidence is overwritten. No new dependency or network.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/required-candidate-repair-criteria.md",
    "heading": "## Required partial candidate repair criteria",
    "sha256": "274a7ac21a358b0ebc3dcb2364da33ce2ef1b726338e1eb121328196405cbb7b"
  },
  "milestone": {
    "id": "M2_REQUIRED_CANDIDATE_REPAIR",
    "consumer": "Local container planner",
    "outcome": "Find a validated required-item partial candidate in the observed synthetic feedback case while preserving honest bounded outcomes",
    "checkpoint": {
      "trigger": "Reviewed repair convergence audit and exact candidate recovery evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review raw failure, causal comparison, native correctness, guardrails and packaged full flow"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "W03"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records",
    "budgetMinutes": 180,
    "stop": "Stop if original valid candidate is displaced, retry occurs with a valid original result, deadline is exceeded, validation fails or score is inexact; retain outcomes.",
    "next": "Independent causal review and rerun exact fixtures and packaged feedback workflow"
  },
  "rows": [
    {
      "id": "W01",
      "state": "NOT_STARTED",
      "gap": "Failure and comparison await review",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": []
    },
    {
      "id": "W02",
      "state": "NOT_STARTED",
      "gap": "A validated unchanged-Job required candidate is not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": []
    },
    {
      "id": "W03",
      "state": "NOT_STARTED",
      "gap": "Native boundary regressions await evidence",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": []
    },
    {
      "id": "W04",
      "state": "NOT_STARTED",
      "gap": "Full feedback and rebuilt-package rerun await review",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Convergence audit, restricted recovery and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "MVP review must account for observed regression; M3 field work is not run",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

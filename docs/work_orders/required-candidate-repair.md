# Repair required-item partial candidate search

Status: READY
dispatchKind: INITIAL

Operator authorizes continuing the local MVP and finite repair for the recorded synthetic feedback rehearsal. [Source criteria](../specs/required-candidate-repair-criteria.md) bind this action. The frozen 310 mm Job and native failure are `docs/reviews/required-candidate-repair/original-failure.json` SHA-256 `6a5e3bc077a05f5eea1145badff778e7ba2bf449a615daf475a7560b34402871`. Preserve the pre-change Plan and actual Excel feedback as separate historical evidence. The first repair must stay within one logical Run, same frozen Job, exact UIDs and existing 15 s shared native / 22 s worker budgets. A bounded scalar profit may add an exact required-unit bonus strictly greater than the sum of all offered optional scores, while preserving copies_min and the relative optional count-then-nominal-volume order. The bonus is constant among candidates that include all required units. Before execution verify the whole offered score bound is exactly representable under 2^53; reject unsupported overflow rather than rounding. Preserve a single original native request and existing shared deadline; do not mutate required status, sizes, masses, policy, source identity, or bypass the final independent validator. Record every search/attempt and winner; no claim of optimality or infeasibility from an unsuccessful bounded search.

Re-run original feedback on the packaged app, protect historical exports, test real native payload/rivalry/failure/cancel/time boundaries, and make a reproducible local ZIP with exact archive hash. Limit changes to the families below; no new dependency or network. Review action-specific admission and trusted pre-dispatch before BUILD; separately record signed results and closure without rewriting this packet.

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
      "trigger": "Same-Job native repair and rebuilt package end-to-end evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review raw failure, causal comparison, native correctness, guardrails and packaged full flow"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "W01",
      "W02",
      "W03",
      "W04"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/required-candidate-repair/; docs/reviews/m3-feedback-rehearsal/; project continuity and documentation records",
    "budgetMinutes": 240,
    "stop": "Stop on unvalidated candidate, changed frozen Job, exceeded shared budget, unsupported capability, failed repair requiring convergence review, or unapproved external effect",
    "next": "Independent review and final gates before renewed internal readiness"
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
    "trancheSummary": "Repair, causal evidence and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "MVP review must account for observed regression; M3 field work is not run",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

# Desktop D2 separate library candidate

Status: READY
dispatchKind: INITIAL

Owner authorizes D2 in parallel to the still-open D1 review. Independent admission and trusted pre-dispatch are required before implementation. Acceptance is L01–L05 in the linked specification. Use local real solver, preserve prior outcomes and all D1 bytes and data; import source folders strictly read-only. No network, provider calls, dependency acquisition, deployment, production data or field claims.

Mutation is limited to desktop/d2/, the shared desktop bridge and packaging build helpers (packaging/DesktopSetup.cs and scripts/package_windows_desktop.py), release/desktop-d2/, docs/reviews/desktop-d2/, and project governance records. Install D2 only in %LOCALAPPDATA%/ContainerLabDesktop-D2 and sibling Start shortcut Container Lab Desktop D2.lnk. Preserve D1 build option and existing D1 installer bytes. Verify packaged real workflow, history, clone, editing payload, import reports, atomic recovery and unchanged source. Independent reviewer owns action admission and final review. D1 environmental acceptance remains outstanding and cannot be inferred from D2.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d2-library.md",
    "heading": "## Desktop D2 acceptance criteria",
    "sha256": "7c28faa5f2b00e8ae45d2ac0dcb89fd57b4bef0c613241728fbde4a997f4c890"
  },
  "milestone": {
    "id": "DESKTOP_D2",
    "consumer": "Windows container planning user",
    "outcome": "Separate local desktop library with durable lots, immutable history, clone and safe read-only import",
    "checkpoint": {
      "trigger": "Packaged D2 workflow and recovery evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review L01–L05 and isolation from D1"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "L01",
      "L02",
      "L03",
      "L04",
      "L05"
    ],
    "owner": "Local implementation worker",
    "output": "desktop/d2/; desktop bridge; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d2/; docs/reviews/desktop-d2/; project continuity and documentation records",
    "budgetMinutes": 360,
    "stop": "Stop on data loss, source modification, unauthorized network or D1 mutation, or changed scope",
    "next": "Independent review and required gates before any D2 completion claim"
  },
  "rows": [
    {
      "id": "L01",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": []
    },
    {
      "id": "L02",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": []
    },
    {
      "id": "L03",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": []
    },
    {
      "id": "L04",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": []
    },
    {
      "id": "L05",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D2 implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "D1 environmental verification, D3–D6 and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

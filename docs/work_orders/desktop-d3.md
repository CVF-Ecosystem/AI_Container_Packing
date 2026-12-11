# Desktop D3 cargo entry upgrade

Status: READY
dispatchKind: INITIAL

Owner authorizes D3 using the existing D2 library. Independent admission and trusted pre-dispatch precede implementation. Acceptance C01–C06 is in the linked specification. Upgrade the existing per-user D2 root with a new payload and stable Container Lab Desktop.lnk; preserve SQLite v1 schema and data, old D2 executable and shortcut, D2 source build, and D1 release. Real local solver and real CSV/XLSX only. No D4 scope, network, provider, dependency acquisition, deployment or field claims. Independent reviewer owns admission and final review.

Mutation surface: desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d3-criteria.md",
    "heading": "## Desktop D3 acceptance criteria",
    "sha256": "c66ec9721e7dde870dc12e767e8849df8654c3d5685bc6954d76c085d6964dc4"
  },
  "milestone": {
    "id": "DESKTOP_D3",
    "consumer": "Windows container planning user",
    "outcome": "Editable cargo table and atomic spreadsheet import in upgraded local D2 library",
    "checkpoint": {
      "trigger": "Packaged D3 workflow and upgrade evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review C01–C06 and preservation"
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
    "owner": "Local implementation workers",
    "output": "desktop/d2/; desktop/d3/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d3/; docs/reviews/desktop-d3/; project governance records; existing per-user D2 root and new shortcut",
    "budgetMinutes": 360,
    "stop": "Stop on data loss, D1 mutation, unapproved external effects, or changed scope",
    "next": "Independent review and required gates before any D3 completion claim"
  },
  "rows": [
    {
      "id": "C01",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    },
    {
      "id": "C02",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    },
    {
      "id": "C03",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    },
    {
      "id": "C04",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    },
    {
      "id": "C05",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    },
    {
      "id": "C06",
      "state": "NOT_STARTED",
      "gap": "Evidence has not yet been produced or independently reviewed",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D3 implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "D1 environmental verification, D4–D6 and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

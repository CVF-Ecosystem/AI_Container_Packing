# Desktop D8 Windows library and navigation

Status: READY
dispatchKind: INITIAL

The owner asked to continue the approved [Windows redesign roadmap](../roadmaps/THIET_KE_LAI_UI_UX_WINDOWS.md) with U2. This exact action selects L01–L03 from the [follow-up criteria](../specs/desktop-ux-followup-criteria.md#u2-library-and-navigation-acceptance-criteria). It inherits the [independently reviewed D7 result](../reviews/desktop-d7-result/independent-review.md) and D6 transfer, recovery and support. Development verification uses local synthetic data. The independent reviewer owns exact admission and installed result review. The orchestrator owns continuity and any later separately authorized commit.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output.

Build a distinct D8 Windows x64 candidate **1.2.0-rc.1** using the established WPF toolchain and runtime. Its normal Start shortcut and write locations must be separate from D6 and D7. Reuse the SQLite library, editor, validated saved results, transfer, backup, restore and support. Apply D8-only behavior where shared files also serve frozen earlier builds. No solver, persisted-schema or new dependency changes. Room for D8-specific UI splits in the bounded source directories is allowed.

The Vietnamese library opens first and distinguishes an empty library from a search with no matches. Refresh preserves selection by stored lot ID. Open a lot and traverse the editor and D7-derived result page in the same main window. Record explicit save/discard/stay results on unsaved navigation and preserve the selected run identity and draft when returning from results. The library gives access to local transfer, backup, additive recovery and support. Verify with an empty library, separate restored library and prior fixture. Compare earlier D6/D7 packages, Start links and installed libraries before and after. Reuse reviewed D7 output path and result checks.

The authorized checkout starts at HEAD `f3478328b6ea8c1e7d136786936a317a69aa6db2` with accepted uncommitted D7 work. [Baseline snapshot](../reviews/desktop-d8-library/action-baseline.json) records the exact inherited paths and SHA-256 inputs. Preserve all pre-existing changes, evidence and earlier release bytes. Only alter shared source for bounded D8 behavior without rewriting the earlier artifact or proof. The owner has not authorized a commit. Stop on lost draft or history, wrong lot/run, earlier edition interference, or authority change.

No provider/API, network, credentials, deployment, publication, onward distribution, real cargo or physical safety claims. U3 cargo editor redesign, U4 redesigned comparison, U5 broader installed matrix and D6 R06/D5 B07/D1/M3 stay independently owned and open. Return the exact D8 candidate with finite installed evidence before making any U2 disposition.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-ux-followup-criteria.md",
    "heading": "## U2 library and navigation acceptance criteria",
    "sha256": "a0f4d28193681fa4dd569bb5f1c0b017fb16a876a54c05da941bc24e278f6aa1"
  },
  "milestone": {
    "id": "DESKTOP_D8_LIBRARY",
    "consumer": "Windows container planning operator",
    "outcome": "Open, find, and safely navigate lots and their saved results from a dedicated Windows library workspace",
    "checkpoint": {
      "trigger": "Exact D8 candidate, synthetic installed workflows and preserved prior editions returned",
      "owner": "Independent Local reviewer",
      "decision": "Evaluate L01-L03 and preserve broader UX and release/environment remainder"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "L01",
      "L02",
      "L03"
    ],
    "owner": "Local Windows implementation team",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; packaging/; scripts/package_windows_desktop.py; release/desktop-d8/; docs/reviews/desktop-d8-library/; project governance records; authorized disposable D8 per-user app and Start entry, isolated synthetic libraries and synthetic output",
    "budgetMinutes": 300,
    "stop": "Stop affected work on draft or record loss, wrong lot/run, prior edition side effect, or authority change",
    "next": "Run trusted worker-return, independently review exact D8 installed outcomes and preserve pending U3/U4/U5"
  },
  "rows": [
    {
      "id": "L01",
      "state": "NOT_STARTED",
      "gap": "D8 installed library start page, distinct empty/search states, and selection preservation unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d8-library/",
      "evidence": []
    },
    {
      "id": "L02",
      "state": "NOT_STARTED",
      "gap": "D8 keyboard → editor → saved result → editor navigation and save/discard/stay draft behavior unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d8-library/",
      "evidence": []
    },
    {
      "id": "L03",
      "state": "NOT_STARTED",
      "gap": "D8 installed transfer, true additive recovery, D6 historical run parity, support and previous-edition noninterference unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d8-library/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D8 U2 development-host scope pending installed implementation and independent review",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "U3, U4 comparison, U5, D6 R06, D5 B07, D1 environment and M3 remain owned and open",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

# Desktop D10 Windows saved-run comparison

Status: READY
dispatchKind: INITIAL

The owner approved U4 after independently reviewed U3. Select A01–A03 in the [comparison criteria](../specs/desktop-ux-followup-criteria.md#u4-comparison-remainder-acceptance-criteria), inheriting [accepted D9](../reviews/desktop-d9-cargo/independent-review.md) and earlier source-bound results. D10 uses the existing WPF, embedded Python, immutable library, checked result service and workbook writer. Local workers implement and return finite product observations. The independent reviewer owns admission and installed result review. The orchestration team owns open work and continuity. No commit is authorized.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output.

Build Windows x64 **1.4.0-rc.1** with separate D10 per-user installation, data, mutex and normal Start shortcut. Preserve earlier edition artifacts, installation links and libraries. In the existing one-window workflow, use date/version to choose two saved runs for the same lot. Align exact UIDs and explain state differences including a UID with no counterpart, an omitted UID, and an unavailable result. Each side keeps its immutable source and own normal export. Discard stale async results and reject cross-lot requests via existing source validation. Present loading path and result status per side without unsupported physical or global-optimum claims.

Implement shared direction and selection for a wide A/B view and narrow one-side A/B switch. Extend the saved-result camera with drag orbit and existing keyboard/angle controls, reset and a simple projected fallback; renderer mode, selection, filters and viewport never alter the plan or export. Compare both visual paths on the same reviewed stacked sample and exact UID to avoid changing scope into a route checker. This is the rendering work directly supporting A02; wide display matrix, representative performance and broad recovery belong to U5. Work remains offline and synthetic with no schema, solver or third-party dependency change.

Preserve [accepted prior artifacts](../reviews/desktop-d10-comparison/action-baseline.json) before and after. Work starts at checkout HEAD `f3478328b6ea8c1e7d136786936a317a69aa6db2` with the existing uncommitted reviewed successor editions. Exercise distinct same-lot runs, one-sided UID, no validated result, layout/synchronized reference controls and two exported XLSX artifacts against their exact stored sources. U5 cannot start as a dependent implementation action until this candidate has independent installed review. No network, provider, credentials, real cargo, onward distribution, deployment, publication or field authorization.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-ux-followup-criteria.md",
    "heading": "## U4 comparison remainder acceptance criteria",
    "sha256": "264b8cd5f8bf9de3a1b4761137137bb184281ef4c49444443b73e14c8edfebb7"
  },
  "milestone": {
    "id": "DESKTOP_D10_COMPARISON",
    "consumer": "Windows container planning operator",
    "outcome": "Compare two immutable saved results in one window, synchronize viewing and export each exact source independently",
    "checkpoint": {
      "trigger": "Exact installed local D10 candidate and same-lot synthetic comparison, camera and workbook evidence returned",
      "owner": "Independent Local reviewer",
      "decision": "Evaluate A01-A03 and preserve broader U5 installed evidence and legacy obligations"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "A01",
      "A02",
      "A03"
    ],
    "owner": "Local Windows implementation team",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; packaging/; scripts/package_windows_desktop.py; release/desktop-d10/; docs/reviews/desktop-d10-comparison/; project governance records; authorized disposable D10 per-user app and Start entry, isolated synthetic libraries and synthetic output",
    "budgetMinutes": 300,
    "stop": "Stop on wrong lot/run, altered prior record, misleading state, mislabeled renderer, unsafe inference or authority change",
    "next": "Run trusted worker-return and independent exact installed review before U5"
  },
  "rows": [
    {
      "id": "A01",
      "state": "NOT_STARTED",
      "gap": "Exact installed same-lot independent run identities and truthful Vietnamese one-sided or unsupported state unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d10-comparison/",
      "evidence": []
    },
    {
      "id": "A02",
      "state": "NOT_STARTED",
      "gap": "Installed shared view, narrow layout, continuous drag orbit and projected fallback equivalence unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d10-comparison/",
      "evidence": []
    },
    {
      "id": "A03",
      "state": "NOT_STARTED",
      "gap": "Installed exact separate selected-side exports with full source parity unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d10-comparison/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Exact D10 candidate and installed comparison evidence pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "U5 and separate D6 R06/D5 B07/D1/M3 remain open",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

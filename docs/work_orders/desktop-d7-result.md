# Desktop D7 saved-result workspace

Status: READY
dispatchKind: INITIAL

Owner-authorized Windows redesign implementation starts with U1 and the saved-result portion of U4. The [roadmap](../roadmaps/THIET_KE_LAI_UI_UX_WINDOWS.md) records the adopted order. The [specification](../specs/desktop-d7-result-criteria.md) binds S01–S06 to distinct native stacked and D6 continuity fixtures. Direct worker ownership is the designated implementation team. The independent reviewer owns exact-action admission and final review. The Local commit steward owns any separately authorized commit and continuity remains with the Local orchestrator.

Mutation surface: desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations.

Use native WPF, preserving the D6 editing and library entry points under the earlier build. Open a validated saved result inside the D7 main window, inspect stacked cargo with linked list and scene selection, run deterministic local replay, retain D6 data/provenance and export the same source snapshot's XLSX. Reuse the local bridge, solver, validation, SQLite library and workbook writer. Package a separate D7 candidate with a distinct Start entry and isolated synthetic test data. Include a byte-preserved copy of the archived native 20DC.json in a sample import folder under release/desktop-d7/. Preserve D1–D6 review evidence, rc.1 bytes and Start target, prior schema and saved records. Record exact installed package and reviewable synthetic observations under the named evidence family. No changes to the solver or persisted schemas, third-party dependencies, network/provider, credentials, actual cargo data, public release, onward distribution or safety claims.

Stop the affected action on wrong run/UID/Workbook identity, false plan or safety claim, data loss, wrong install isolation or authority change. Keep D1 environment, D5 B07, D6 R06 and M3 under existing custody. U2 library redesign, U3 cargo redesign, the comparison portion of U4 and broader U5 installed performance and environment checks remain follow-up work. The team owns their outcomes and checks. Return through worker-return and independent review before any disposition; no full roadmap or operational readiness claim is intended by this bounded action.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d7-result-criteria.md",
    "heading": "## Desktop D7 saved-result acceptance criteria",
    "sha256": "7fea1c28bbefe9251b254e1f746227f7abea65c92f1a05c3b7827727b82b1ecc"
  },
  "milestone": {
    "id": "DESKTOP_D7_RESULT",
    "consumer": "Windows container planning operator",
    "outcome": "Open an immutable saved lot result in the main window, inspect and replay stacked cartons, and export the exact saved run",
    "checkpoint": {
      "trigger": "Exact local D7 package and synthetic window and workbook evidence returned",
      "owner": "Independent Local reviewer",
      "decision": "Accept only the finite saved-result action S01–S06 or identify the actionable gaps"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "S01",
      "S02",
      "S03",
      "S04",
      "S05",
      "S06"
    ],
    "owner": "Local implementation team",
    "output": "desktop/d2/Desktop.cs; desktop/d4/; desktop/d6/DesktopSupport.cs; desktop/d7/; packaging/DesktopSetup.cs; scripts/package_windows_desktop.py; release/desktop-d7/; docs/reviews/desktop-d7-result/; project governance records; authorized disposable D7 Windows per-user payload, Start shortcut, synthetic isolated library and synthetic export destinations",
    "budgetMinutes": 300,
    "stop": "Stop affected work on source mismatch, unsafe claim, data or package isolation violation, or scope change",
    "next": "Run trusted worker-return checks, independently review finite D7 evidence and preserve owned roadmap and environment remainder"
  },
  "rows": [
    {
      "id": "S01",
      "state": "NOT_STARTED",
      "gap": "Installed D7 main-window saved-run open, draft navigation and reopen unobserved",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    },
    {
      "id": "S02",
      "state": "NOT_STARTED",
      "gap": "Installed stacked ISO 20DC two-way UID selection, body height and support label unobserved",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    },
    {
      "id": "S03",
      "state": "NOT_STARTED",
      "gap": "Installed deterministic carton motion, playback controls, path disclosure and view behavior unobserved",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    },
    {
      "id": "S04",
      "state": "NOT_STARTED",
      "gap": "Run-bound worksheet parity and draft separation for D7 unobserved",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    },
    {
      "id": "S05",
      "state": "NOT_STARTED",
      "gap": "D7 result lifecycle and truthful no-plan refusal unobserved",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    },
    {
      "id": "S06",
      "state": "NOT_STARTED",
      "gap": "D7 package identity, isolated normal launch and finite Windows layout/keyboard observations pending",
      "owner": "Local implementation team",
      "destination": "docs/reviews/desktop-d7-result/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Selected D7 saved-result evaluation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Library, cargo, comparison, broader installed verification, D1/D5/D6 offline checks and M3 remain separately owned",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

# Desktop D11 Windows readiness and result readability

Status: READY
dispatchKind: INITIAL

The owner approved U5 after independent local U4 acceptance. Select R01–R04 in the [installed readiness criteria](../specs/desktop-ux-followup-criteria.md#u5-installed-readiness-acceptance-criteria) for a focused readability successor to the exact [accepted D10 comparison](../reviews/desktop-d10-comparison/independent-review.md) candidate. Keep D10 and earlier artifacts, signed evidence, Start entries and libraries frozen. Deliver a separate Windows x64 **1.5.0-rc.1** with D11 per-user installation, library, mutex and normal Start entry. Developer-owned cases and independent review precede readiness or feedback. The Local verifier owns package, continuity and lifecycle regression; the UI worker implements R02 scoped readability; the rendering specialist owns representative performance and interaction observations; the independent reviewer owns independent display/contrast and terminal product review. Orchestration owns any missing receiver or corrective successor.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing.

R01. Verify normal installed Start, exact embedded payload, source hashes and application identity. Reuse the existing isolated fixture with D6 saved history and general installed recovery tooling. Verify supported import, single lot transfer, additive recovery over unrelated records, workbook parity and unchanged prior payload, Start entries and installed data. Record actual account, host and network conditions separately. Distinct D6 R06, D5 B07 and D1 environment retain their exact earlier packages, evidence and custody. This action does not silently absorb or close them.

R02. Implement only the saved-result readability work needed for the documented roadmap: a wide split scene with list and details visible alongside it, a narrow stacked or compact layout, search by UID or SKU, filters for placed/outside/required, selection synchronization and visible orientation, dimensions, mass and required status. Distinguish hidden/cut/filtered from unplaced. Keyboard users can reach scene, list and inspector, and focus returns appropriately after dismissing or changing the inspector. Preserve the single immutable source and 3D/2D rendering, comparative behavior, playback and Excel. Target actual 1366×768 and 1920×1080 across 100%, 125% and 150% system scaling. Record screen and working area in physical pixels, real DPI, resulting client area in device-independent pixels, title/taskbar allowances, keyboard focus and traversal, and Windows high-contrast and projected fallback. Restore altered test settings. Check a measured narrow/resized window separately if the display driver cannot furnish a target mode. An approximation cannot replace an unobserved mandatory physical setting; own that remainder without declaring readiness. No parallel desktop-driving automation.

R03. Freeze the same representative D7 baseline workload in D11: 99 STACK carton units, 650×550×300 mm, 1 kg and 50 kg declared max above; one 500×500×500 mm, 999 kg OVER carton and zero max above; BEST_FEASIBLE_PARTIAL, 20DC, declared 100 kg. D7 observed 99/100 placed including 84 above floor, solver RPC 3.297 s, and inspect RPC 0.947 s on the development system. If replaying D7 view timing, use only a fresh disposable D7 test-library ID, confirm previous normal D7 library and Start/app bytes unchanged, and import the same byte-preserved synthetic saved lot in D11. Before exact D11 timing, thresholds are solver RPC ≤15 s, inspection RPC ≤4 s, resulting installed view selectable ≤5 s, selection and yaw interaction each ≤750 ms, and at least two observable replay advances over 2 s at 1×. Measure actual shown frame/state timing or separately disclose when only control acknowledgment was measured. Identify same UID, pose, camera behavior and XLSX in drag orbit and the projected view. Numeric times are bounded acceptance criteria, not guarantees. Report independent platform and renderer observations.

R04. Replay the actual normal Start cancellation with a live solver child and retained immutable history, packaged native timeout with and without accepted candidate, no-plan export refusal, verified export and comparison through the exact candidate. Reuse same-package U4 observations if verified by identity and source; record listed compatible D1–D9 paths and any unobserved case explicitly. Preserve every earlier record, and report any relevant residual local package or test library outside the repository.

This packet permits D11-only WPF readability and packaging changes and finite relay of final installed evidence. Existing solver, persisted schemas, transfer contracts and previous installation/package identities stay unchanged. No release, publication, external distribution, provider/API, real cargo or field/safety claim. A validated defect within admitted boundaries must be corrected and replayed on exact candidate before acceptance or carried with its actual blocker. Work begins from f3478328b6ea8c1e7d136786936a317a69aa6db2 and the [accepted prior artifact baseline](../reviews/desktop-d11-readiness/action-baseline.json). No commit authorized.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-ux-followup-criteria.md",
    "heading": "## U5 installed readiness acceptance criteria",
    "sha256": "5359cf6609a296c36b2e9cc6658fb38ef811c69c46ec4856b2f22b8988d99c9c"
  },
  "milestone": {
    "id": "DESKTOP_D11_READINESS",
    "consumer": "Windows container planning operator",
    "outcome": "Use a readable, navigable versioned Windows candidate and establish bounded product readiness with installed evidence",
    "checkpoint": {
      "trigger": "Exact D11 Windows candidate and installed readiness observations returned",
      "owner": "Independent Local reviewer",
      "decision": "Evaluate R01-R04, retaining scope gaps and required follow-up; do not collapse history or field claims"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "R01",
      "R02",
      "R03",
      "R04"
    ],
    "owner": "Local Windows implementation and verification team",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; desktop/d10/; desktop/d11/; packaging/; scripts/package_windows_desktop.py; release/desktop-d11/; docs/reviews/desktop-d11-readiness/; project governance records; authorized isolated D11 app and Start entry, disposable D11 synthetic test libraries and a separate D7 baseline synthetic test-library ID only and outputs, bounded Windows display and contrast verification restored after testing",
    "budgetMinutes": 300,
    "stop": "Stop affected work on production data, prior-edition effect, unsafe settings change, corrupted identity, or authority change",
    "next": "Return exact local observations, run worker-return, and independently decide installed readiness or bounded open gaps"
  },
  "rows": [
    {
      "id": "R01",
      "state": "NOT_STARTED",
      "gap": "Exact final D11 native Windows install and recovery observations pending",
      "owner": "Local Windows implementation and verification team",
      "destination": "docs/reviews/desktop-d11-readiness/",
      "evidence": []
    },
    {
      "id": "R02",
      "state": "NOT_STARTED",
      "gap": "Actual resolution, DPI and contrast usability matrix, including fallback, pending",
      "owner": "Local Windows implementation and verification team",
      "destination": "docs/reviews/desktop-d11-readiness/",
      "evidence": []
    },
    {
      "id": "R03",
      "state": "NOT_STARTED",
      "gap": "Final 100-unit workload timings, signal and continuous camera/fallback equivalence pending",
      "owner": "Local Windows implementation and verification team",
      "destination": "docs/reviews/desktop-d11-readiness/",
      "evidence": []
    },
    {
      "id": "R04",
      "state": "NOT_STARTED",
      "gap": "Final installed Start-window cancellation and packaged native timeout/no-plan/comparison/export regressions pending",
      "owner": "Local Windows implementation and verification team",
      "destination": "docs/reviews/desktop-d11-readiness/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D11 readability, package and independent installed readiness pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Any unobserved part of R01–R04 as well as distinct D6 R06/D5 B07/D1/M3 remain owned",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

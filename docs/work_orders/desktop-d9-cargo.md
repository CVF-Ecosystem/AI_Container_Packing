# Desktop D9 Windows cargo entry

Status: READY
dispatchKind: INITIAL

The owner approved continuation of the [Windows redesign roadmap](../roadmaps/THIET_KE_LAI_UI_UX_WINDOWS.md), including U3 followed by independently admitted U4 and U5. This action selects only C01–C03 from the [cargo entry criteria](../specs/desktop-ux-followup-criteria.md#u3-cargo-entry-acceptance-criteria) and inherits the [independently accepted D8 candidate](../reviews/desktop-d8-library/independent-review.md) exact setup SHA-256 `afa4a57d8a4e5830cc5c7580cdb194d286c4d280f0fe3e762f5ebfe288fc2db3`. The Local implementation team develops and exercises the candidate; independent reviewer owns admission and installed product review; orchestrator owns continuity. No commit is authorized.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output.

Use separate D9 version **1.3.0-rc.1**, its own Windows per-user data, mutex, Start entry, package payload and isolated synthetic libraries. Preserve D6–D8 bytes and predecessor source-compatible builds. Existing WPF, Cargo Preview and shared save path, validation, embedded solver and local SQLite history remain the implementation boundary. Keep Vietnamese field labels and units; group container settings, support keyboard operation, normal file selection with visible filename and atomic CSV, XLSX and paste validation. Make row/field errors visible and focus the first correctable field. Cases exercise rejected data, corrected save, exact revision after solve and unchanged prior result and workbook. One-step undo is deferred as explicitly optional in C03, with future ownership at Local orchestration. No schema, solver, external dependencies, provider, network, deployment, actual cargo or safety claim.

The [baseline](../reviews/desktop-d9-cargo/action-baseline.json) identifies HEAD `f3478328b6ea8c1e7d136786936a317a69aa6db2` with inherited reviewed uncommitted D7/D8 work and preserved binary and review bytes. Source changes are confined to bounded D9 behavior in shared paths. Stop affected work if draft or record identity fails, required validation weakens, an earlier app or library changes, or scope changes. U4, U5, D6 R06, D5 B07, D1 environment and M3 remain separately owned. A development-host product review for C01–C03 is needed before the comparison successor.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-ux-followup-criteria.md",
    "heading": "## U3 cargo entry acceptance criteria",
    "sha256": "ddebbf0b72b9ae784cde76eab7e5f4b2ab237b3eb4acbb78a8b47f9746e149fc"
  },
  "milestone": {
    "id": "DESKTOP_D9_CARGO",
    "consumer": "Windows container planning operator",
    "outcome": "Enter, validate, save and solve cargo with concise in-context feedback and exact history",
    "checkpoint": {
      "trigger": "Exact D9 candidate and finite synthetic installed evidence returned",
      "owner": "Independent Local reviewer",
      "decision": "Evaluate C01–C03 with direct evidence and preserve comparison and installed-readiness remainder"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "C01",
      "C02",
      "C03"
    ],
    "owner": "Local Windows implementation team",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; desktop/d7/; desktop/d8/; desktop/d9/; packaging/; scripts/package_windows_desktop.py; release/desktop-d9/; docs/reviews/desktop-d9-cargo/; project governance records; authorized disposable D9 per-user app and Start entry, isolated synthetic libraries and synthetic output",
    "budgetMinutes": 300,
    "stop": "Stop on draft loss, false validation, corrupted source or version, earlier package interference, or authority change",
    "next": "Trusted worker-return and independent review before U4"
  },
  "rows": [
    {
      "id": "C01",
      "state": "NOT_STARTED",
      "gap": "Installed keyboard cargo entry, save and native solve unobserved in D9",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d9-cargo/",
      "evidence": []
    },
    {
      "id": "C02",
      "state": "NOT_STARTED",
      "gap": "D9 installed file-picker, middle-row error, field focus and atomicity unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d9-cargo/",
      "evidence": []
    },
    {
      "id": "C03",
      "state": "NOT_STARTED",
      "gap": "D9 versioned edit and independent prior immutable run and export parity unobserved",
      "owner": "Local Windows implementation team",
      "destination": "docs/reviews/desktop-d9-cargo/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Exact D9 installed workflow and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "U4, U5 and separate D6 R06/D5 B07/D1/M3 outcomes remain owned",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

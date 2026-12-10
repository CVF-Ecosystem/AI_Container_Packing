# XLSX Plan review export and offline Windows delivery

Status: READY
dispatchKind: INITIAL

The operator authorizes sustained local work toward a usable MVP before testing. This combined action has two separately testable tracks and one integrated acceptance. Exact action-specific independent review, activation reconciliation and pinned pre-dispatch precede BUILD. No provider, credentials, upload, cloud deployment, publication or live customer data. A finite read of pinned public license notices and metadata is authorized for dependency review; no other network access is authorized by this action. Use local synthetic data for internal readiness; M3 field pilot is a later separate event, not an internal-readiness gate.

## Track A — source-bound XLSX review workbook

Export from the exact selected frozen validated nonempty Job/Run/Plan, including valid partial plans, without mutating source. Provide Summary and per-target-UID review sheet in one workbook: source Job ID/revision/hash, Run ID/state and Plan hash, goal and coverage, units, profile/mode, SKU/lot, mass, BODY/oriented dimensions, orientation and coordinates for placed items, clear unplaced status and evidence-backed reason or unknown. Review status, observation time, note, reviewer and relevant measurement/obstacle reference are blank editable cells until observation. Include row-Y margin and exact scope where independently supported, otherwise N/A. Show route as presentation/unverified; identify incomplete or TIMEOUT status accurately. No field observation is inferred or auto-merged into Job/Plan. Mark row-margin N/A where its precise scope cannot be determined; do not generalize one row's margin.

All SKU/lot/review literals, including leading zeros or harmless formula-looking strings, must be explicit text cells and never formulas; no macros or external relationships. Reconcile every UID and displayed business value with the same JSON/CSV, including partial unplaced rows and blank coordinates. Do not auto-open external URLs, derive file paths from cargo text, or change existing JSON/CSV and same-installation reopen behavior. Test actual saved workbook by independent typed reader and target spreadsheet application where available; record NOT_RUN when unavailable. Protect source snapshots from review edits and do not accept export workbook as a cargo import.

## Track B — self-contained local Windows x64 delivery

Use an isolated project-local portable ZIP from the exact identified already installed CPython 3.13.12 AMD64 runtime and audited PackingSolver wheel, including Python and third-party license files. The permitted local source is `C:/Users/DELL/AppData/Roaming/uv/python/cpython-3.13.12-windows-x86_64-none/`, with `python.exe` SHA-256 `54057b04191dfb4a49ad39885adc4deb5963e7df771c011f9f8380ae0fc8484b`; record a complete local runtime file manifest without claiming a verified source archive; the wheel is `.cvf/runtime/m1-native/wheelhouse/packingsolver-0.1.1373-cp312-abi3-win_amd64.whl` SHA-256 `986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3`. Build/bootstrap offline without pip, global installation or network. Record exact Python executable, wheel and native binary versions/SHA-256, origin evidence and package manifest. If packaged dependencies are required but unavailable locally, first identify the exact artifact, version, source, license and destination in task evidence and route a separately bound finite acquisition before network use; operator has authorized necessary pinned dependency acquisition within this delivery, but no unknown install or unrelated package. Do not assume network access or modify shared installations. Build artifacts belong to `release/`, `.cvf/runtime/windows-packaging/` and project-scoped evidence; preserve existing snapshots and never recursively delete outside verified output directories.

Produce a reviewable local distribution that opens from a fresh extracted non-ASCII path with controlled minimal PATH, without relying on source repository or ambient Python. Check pristine extraction starts with no user snapshots; user-generated data persists in an explicitly writable local location across restarts, never temporary extraction paths. Bind server only to 127.0.0.1 with existing Host/Origin constraints. Give start/stop/recovery instructions; user can use application without terminal commands. After artifact preparation, test with network disabled and no model/key/account. Test an extraction under `.cvf/runtime/windows-packaging/` including a non-ASCII path, with controlled minimal PATH and no copied original snapshots. The exact distribution output lives under `release/`; `scripts/package_windows.py` is the reproducible build entry. Windows Sandbox is unavailable and no second physical Windows machine is verified; record both as outside this internal same-host validation. Use target Windows x64 actually available; do not call it a clean OS image or universal Windows support unless observed. Do not claim actual Windows/macOS installation or offline behavior from an archive alone.

## Integrated team acceptance

Maintain an A01–A21 matrix against the source acceptance, with evidence links and honest PASS/FAIL/NOT_RUN/N/A statuses; a finite pass is not a blanket production or field acceptance. The development team tests a representative declared workload (at least five SKU/lot rows and target size noted), manual/import → solve → inspect selected carton → playback → XLSX/JSON/CSV export → stop/reopen, plus partial/unplaced, cancellation and timeout/error boundaries where reproducibly available. Verify exported JSON and old snapshots stay source-bound, HTML viewer and fonts are local, process cleanup, package reproducibility and negative cases; record exact Windows/Python/solver version, times, memory where observable, hashes, extracted path and known limitations. Capture before/after screenshots of same workflow at desktop and simulated phone, and open the delivered local preview. If target environment or real native timeout cannot be exercised, explicitly record NOT_RUN; no user asked to perform developer QA. Finish all developer-owned evidence and independent review before requesting a user walkthrough. M3 actual cargo/field pilot is separately scheduled and is not falsely claimed or required for team readiness.

Changes limited to `app/`, `preview/`, `probes/m1_native_probe.py`, `packaging/`, `dist/`, `release/`, `scripts/package_windows.py`, `.cvf/runtime/windows-packaging/`, `docs/reviews/windows-offline/`, `docs/reviews/xlsx-offline-delivery/` and continuity/documentation records. Preserve prior reference, evidence, work-order history, receipts and user snapshots; user-selected export locations remain user-controlled. Preserve exact files/failed evidence and apply repair-convergence admission on failure. Deliverable or matching hashes do not themselves prove physical loading safety or live governance behavior.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; packaging/; dist/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/xlsx-offline-delivery-criteria.md",
    "heading": "## XLSX export and offline delivery acceptance criteria",
    "sha256": "44ce29221d0b7cd58dfd7523e1380319462b57c2dff15e990d69cf5df1e2c2dd"
  },
  "milestone": {
    "id": "M2_XLSX_OFFLINE_DELIVERY",
    "consumer": "Local container planner",
    "outcome": "Obtain an internally verified Windows offline MVP with a source-bound workbook for human review",
    "checkpoint": {
      "trigger": "Export, isolated package and integrated readiness evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess both tracks, native Windows package behavior, source identity, review workbook and remaining limitations"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "E01",
      "E02",
      "E03",
      "E04",
      "E05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; scripts/package_windows.py; release/; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/xlsx-offline-delivery/; project continuity and documentation records",
    "budgetMinutes": 480,
    "stop": "Stop on missing trusted distributable or license, unsupported package environment, unsafe effect, invalid Plan/export, unverified critical workflow or exhausted budget; retain partial evidence and report named blocker",
    "next": "Independent review and resolve findings before user checkpoint"
  },
  "rows": [
    {
      "id": "E01",
      "state": "NOT_STARTED",
      "gap": "Plan-bound XLSX workbook is not yet implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/xlsx-offline-delivery/",
      "evidence": []
    },
    {
      "id": "E02",
      "state": "NOT_STARTED",
      "gap": "Workbook safety and parity have not been verified",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/xlsx-offline-delivery/",
      "evidence": []
    },
    {
      "id": "E03",
      "state": "NOT_STARTED",
      "gap": "Isolated Windows distribution has not been produced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/xlsx-offline-delivery/",
      "evidence": []
    },
    {
      "id": "E04",
      "state": "NOT_STARTED",
      "gap": "Extracted offline end-to-end workflow has not been verified",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/xlsx-offline-delivery/",
      "evidence": []
    },
    {
      "id": "E05",
      "state": "NOT_STARTED",
      "gap": "Internal readiness and independent review remain open",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/xlsx-offline-delivery/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "XLSX, portable packaging and review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "M2 internal readiness and later M3 field pilot remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

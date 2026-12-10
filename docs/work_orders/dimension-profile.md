# Per-line dimension profile entry

Status: READY
dispatchKind: INITIAL

Operator requests dimension mode per editable manifest row. This is a proposed action; independent review, action-bound activation and pre-dispatch checks must precede BUILD. No external network, provider, keys, new dependencies, installation, publication or arbitrary file access. Existing local app, fixed one-bin solver and 1–100 unit constraints remain in scope.

## Supported modes and geometry

Provide `NOMINAL`, `MEASURED`, `CONSERVATIVE` per line, with the existing L/W/H controls labeled as measured outer for MEASURED and nominal for the other two modes. MEASURED uses the existing outer triple; to preserve historical behavior the existing Job representation stores that same triple as nominal and measured. This compatibility convention does not assert a distinct measured commercial nominal value or independent physical measurement. Source remains operator-declared. NOMINAL BODY = entered nominal triple. CONSERVATIVE BODY = entered nominal triple + corresponding physical minus/plus face values on each local axis. Show six independent integer-mm face inputs X− X+ Y− Y+ Z− Z+ each 0–100000, initially blank; all six must be explicitly supplied, including zero. Show derived BODY preview only after the triple and all faces validate, with every derived axis at most 100000 mm; physical Z bulge is allowed. Reject nonzero bulge on other modes. Validate positive dimensions, bounded integers, no fractional/negative/overflow, no missing fields, invalid mode or mismatched derived dimensions. No automatic extra bulge in MEASURED; no mode silently falls back to another.

All six virtual reserve faces remain zero as in the existing editable workflow; no user-facing reserve editor, nonzero reserve, new padding or no-stack exception is authorized. Keep declared world gap/clearance and full BODY support, payload and S02 rules unchanged. Never treat physical bulge as reserve or vice versa. Each row's SKU/lot/properties and declared source remain identifiable; use the derived BODY consistently in input validation, oversize precheck, native candidate mapping, independent geometry/support checks, selected row-margin projection and volume. Partial ranking continues to use nominal volume, not bulged BODY volume. All-fit and partial ranking retain existing semantics; do not change solver budgets or claim global optimum.

Preserve existing eight-key input, CSV/XLSX imports, default MEASURED mode, hashes/IDs and old stored snapshots. An explicit default equivalent to the old shape must preserve legacy Job identity; a real change of mode or face values creates distinct frozen source/hash and appropriate revision, never mutate saved data. Prevent stale display after edits. Reopen historical and new snapshots with their own mode, dimensions and calculated BODY; retain JSON/CSV existing layouts and bytes for old exports. If a new profile is unsupported, fail closed with a clear message. Keep snapshot and Plan immutable; don't assert input measured merely because operator selected MEASURED.

Allow changes only in `app/`, `preview/`, `probes/m1_native_probe.py`, `docs/reviews/dimension-profile/` and project continuity/documentation. Preserve previous evidence, receipts, references and runtime. User-selected existing import/export paths and 127.0.0.1 Host/Origin guards remain unchanged. Test derived asymmetric X/Y/Z bulges, all three modes and mixed rows through true native solve and independent checks, mode-only and face-only revision/hash, reserved faces zero, invalid/missing/fractional/negative/oversize including partial, all-fit/default, changed form stale, old CSV/XLSX/manual input and legacy snapshot/byte export, loaded new profile; test 1–100 units bounds and intentional unknown strength. Capture same input and workflow desktop/phone before and after with screenshots and independent calculations. No real cargo, equipment verification or field safety is demonstrated.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/dimension-profile-criteria.md",
    "heading": "## Per-line dimension profile criteria",
    "sha256": "82556c971c143ae3c0cf66e8a6a82b762d656bde36e3e7921d4b09361757f00d"
  },
  "milestone": {
    "id": "M2_DIMENSION_PROFILE",
    "consumer": "Local container planner",
    "outcome": "Enter explicit per-row body dimensions with separate physical bulge semantics while retaining old manifest identity",
    "checkpoint": {
      "trigger": "Mode, geometry and finite interface evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review source and derived geometry through solve, validation, display, exports and historical compatibility"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "D01",
      "D02",
      "D03",
      "D04",
      "D05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; docs/reviews/dimension-profile/",
    "budgetMinutes": 300,
    "stop": "Stop on ambiguous mode or source, unsupported geometry, nonzero reserve, failed check, unsafe effects or budget exhaustion; preserve evidence without inventing values",
    "next": "Independent review of final source, calculations, identity and browser evidence"
  },
  "rows": [
    {
      "id": "D01",
      "state": "NOT_STARTED",
      "gap": "Per-row mode controls and validation not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/dimension-profile/",
      "evidence": []
    },
    {
      "id": "D02",
      "state": "NOT_STARTED",
      "gap": "Profile identity and legacy preservation not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/dimension-profile/",
      "evidence": []
    },
    {
      "id": "D03",
      "state": "NOT_STARTED",
      "gap": "Mode geometry through solve and projection not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/dimension-profile/",
      "evidence": []
    },
    {
      "id": "D04",
      "state": "NOT_STARTED",
      "gap": "Imports and historic output compatibility not yet evidenced",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/dimension-profile/",
      "evidence": []
    },
    {
      "id": "D05",
      "state": "NOT_STARTED",
      "gap": "Finite mode and UI evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/dimension-profile/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Editable reserve, independently measured provenance and field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

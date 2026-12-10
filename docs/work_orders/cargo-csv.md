# Cargo manifest CSV import and template

Status: READY
dispatchKind: INITIAL

The operator requests loading an editable carton manifest from UTF-8 CSV and downloading a CSV template. This packet is proposed, not proof of admission; action-specific independent review, activation and pinned pre-dispatch checks precede BUILD. No XLSX, cloud/provider, outside network, package download or installation, publishing or arbitrary filesystem access is authorized. The existing loopback-only local interface and installed solver remain in scope.

## Input and behavior

The exact header names are `sku,lot,quantity,length_mm,width_mm,height_mm,mass_kg,max_above_kg`; require each once, reject extra, missing or duplicate headers and result-layout exports. The downloaded template contains one explicitly synthetic, valid example row, never an equipment payload or purported real measurements, and must import unchanged. Document integer mm, decimal kg and optional blank strength. UTF-8 accepts an optional BOM; comma and semicolon are supported as separators with standard double-quoted fields, embedded delimiters and doubled quotes. Accept decimal comma in a quoted comma-delimited field or an unquoted semicolon-delimited field; reject malformed/unclosed quotes, ragged rows, invalid UTF-8 and ambiguous or unsupported dialects instead of silently guessing. Bound uploaded bytes (at most 200 KB) and parsing work. Numeric syntax, text/quantity bounds and total 1–100 units use the existing manifest contract; do not coerce invalid numbers. Preserve exact labels, Unicode and original row order, blank optional maximum as unknown, and raw input meaning. Spreadsheet-safe output escaping must not be blindly stripped on import; distinguish raw cargo CSV from layout/result CSV.

Parse and validate the whole file in isolation before touching active form, selected Job or viewer. On any error report file or row number and reason and preserve prior rows, active selection and displayed result. On success atomically replace editable cargo rows, select custom mode, and hide or explicitly mark any old result stale; no solver invocation is implicit. If the user edits rows, changes container or starts another import while a prior file is still being processed, the stale completion must not overwrite newer state. A subsequent user-initiated solve uses the existing frozen Job, selected ISO preset, explicit payload, single-bin native solver and required independent checks. Blank max remains unknown and must produce INCOMPLETE / S02 NOT_CHECKED before solver, not 0 or PASS; explicit 0 is a user-declared operational allowance, not a measured strength. Keep original manual entry, legacy snapshots and existing JSON/CSV export behavior intact.

Permit changes only to `app/`, `preview/`, `docs/reviews/cargo-csv/` and project continuity/documentation; preserve earlier artifacts, receipts and repair history. Upload uses a user-selected file and template download a user-selected destination. Continue 127.0.0.1-only binding and Host/Origin checks. Do not expose external services or include real customer data in test evidence.

Finite UI verification must cover both delimiters, BOM and no BOM, quoted comma/semicolon/quote and Unicode labels, template download and reimport, multi-row valid solve and JSON/CSV identity, one and 100 total units, rejection of 0/101/fractional quantities and malformed numeric/UTF-8, duplicate/missing/extra headers and malformed quoting. Test blank strength, successful-import stale result, failed-import row/result preservation, result-layout CSV rejection and prior ISO/manifest snapshot reopen on a new session. Capture desktop and simulated-phone before/after screenshots of the same workflow and record commands, environment, exact results, limitations and local start/stop instructions. CSV input/output does not validate real equipment, cargo or safe loading.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/cargo-csv/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/cargo-csv-criteria.md",
    "heading": "## Cargo CSV acceptance criteria",
    "sha256": "b53f05f8bad071efc7cf7992fd4a08e4ebbe19199336418d1a1df16c1cb06753"
  },
  "milestone": {
    "id": "M2_CARGO_CSV",
    "consumer": "Local container planner",
    "outcome": "Load a validated UTF-8 carton manifest into editable rows for the existing single-container solver",
    "checkpoint": {
      "trigger": "CSV implementation and finite positive/negative interface evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review parsing, atomicity, source identity, prior workflow preservation and evidence; accept finite slice or return findings"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "F01",
      "F02",
      "F03",
      "F04",
      "F05",
      "F06"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/cargo-csv/",
    "budgetMinutes": 240,
    "stop": "Stop on unsupported encoding, malformed or ambiguous CSV, invalid manifest, unsafe effect, unbounded input or exhausted budget; preserve failure without modifying prior state",
    "next": "Independent review of implementation, finite evidence and compatibility"
  },
  "rows": [
    {
      "id": "F01",
      "state": "NOT_STARTED",
      "gap": "Manifest template not yet implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    },
    {
      "id": "F02",
      "state": "NOT_STARTED",
      "gap": "CSV decoding and mapping not yet validated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    },
    {
      "id": "F03",
      "state": "NOT_STARTED",
      "gap": "Atomic failure and boundary validation not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    },
    {
      "id": "F04",
      "state": "NOT_STARTED",
      "gap": "Imported blank strength and solver identity not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    },
    {
      "id": "F05",
      "state": "NOT_STARTED",
      "gap": "Stale and unchanged-on-failure behavior not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    },
    {
      "id": "F06",
      "state": "NOT_STARTED",
      "gap": "Desktop and phone actual-interface evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-csv/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "XLSX, general import and physical or field acceptance remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

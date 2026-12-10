# XLSX cargo manifest import and template

Status: READY
dispatchKind: INITIAL

Operator requests local Excel template and XLSX cargo import extending the existing CSV/manual one-bin workflow. This proposed action requires independent source review and action-bound activation/pre-dispatch controls before BUILD. No external network, provider, package acquisition, new runtime dependencies, publishing or arbitrary filesystem access; use standard Python/JS facilities and the existing 127.0.0.1-only application/installed solver. Spreadsheet files are treated as untrusted user input.

## Format, bounded processing and behavior

Input is `.xlsx` only; reject `.xls`, macro-enabled workbooks and encrypted archives. Accept exactly one worksheet total, visible, with the eight exact manifest field names from the criteria in row 1, each once (reordered header keys may be matched by name). Reject extras, duplicates, missing headers, blank or ragged meaningful rows, unsupported formulas including cached formula values, error/boolean/date cells, numeric SKU/lot cells, invalid numeric values and unknown cell types. Do not execute formulas or external references. Support string values from shared strings and inline strings and valid finite numeric cells; preserve Unicode labels and text identifiers including leading zeroes. The existing exact numeric precision, dimensions, names and 1–100 total-unit constraints apply; no truncation or invented units. Empty `max_above_kg` is unknown; zero is explicit. Accept valid workbook structure, not arbitrary Excel constructs: reject merged relevant cells, external relationships/links, embedded objects, macros and unsupported features with clear actionable reasons rather than guessing.

Use a bounded ZIP/XML parser: uploaded compressed file at most 2 MB, at most 100 archive entries, total declared and actual expanded bytes at most 10 MB, and per-entry maximum 5 MB; reject inconsistent sizes, duplicate member paths, traversal, unsafe paths, encrypted entries and oversized XML before material allocation. XML must not resolve external entities or contact any external resource. Enforce bound while streaming/decompressing and stop on violation. No named scratch directory outside project or dependency installation. Retain Host/Origin checks and 127.0.0.1-only binding. Downloaded template has one visible sheet and exact headers, one clearly synthetic example row and no payload. It must roundtrip unchanged through import. Help text names mm, kg and blank-strength meaning; template values must be usable by the actual importer.

Parse and validate the entire workbook before changing the form, container selection or viewer. Failure preserves active rows, selection and current result, with a file/row/field diagnostic. Successful import atomically replaces editable rows, sets custom mode and marks or clears prior displayed result; it does not invoke solver. If a newer import, edit, selection or other user action occurs while an old request is pending, discard the old completion. On explicit solve keep unchanged Job/Run/Plan hashing and independent checks; unknown load yields INCOMPLETE/S02 NOT_CHECKED before native, zero is a declared operational limit. Preserve CSV import, manual editing, legacy same-installation reopen and JSON/layout CSV exports; never claim loading-path or physical safety verification.

Changes limited to `app/`, `preview/`, `docs/reviews/cargo-xlsx/` and project continuity/documentation records. Preserve existing reference, evidence, repair history and activation receipts. User-selected import and template export locations are allowed. No real customer content in evidence.

Test template download/reimport and equivalent CSV/XLSX rows on the same preset with equal frozen Job and fresh native solve, including identifier leading zeroes, Unicode, numeric and string number values, optional blank versus explicit zero. Test one and 100 units, >100/zero/fractional/malformed, malformed archive/XML, formula (including cached), shared strings, hidden/multiple sheets, error/boolean/date cells, extra/missing/duplicate header, merged cell, external link, macro, oversized or compressed-bomb bounds, and concurrent import/change. Verify failed files preserve rows and active result; successful file invalidates old output. Verify JSON/CSV parity, same-installation restart/reopen and prior CSV/ISO snapshots. Capture same-workflow desktop/phone before/after screenshots and record exact commands, bounds, source hashes and stop instructions. Finite success does not establish arbitrary spreadsheet compatibility or field acceptance.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/cargo-xlsx/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/cargo-xlsx-criteria.md",
    "heading": "## Cargo XLSX acceptance criteria",
    "sha256": "50cb86ac323fe99dbe15fe25b6ea253e6e9d127f10e6951c80489568c2a055b0"
  },
  "milestone": {
    "id": "M2_CARGO_XLSX",
    "consumer": "Local container planner",
    "outcome": "Load a bounded, value-only Excel manifest into the existing local editable one-container workflow",
    "checkpoint": {
      "trigger": "XLSX implementation and finite positive/negative evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess workbook boundaries, atomicity, CSV parity, source identity, legacy compatibility and actual UI evidence"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "X01",
      "X02",
      "X03",
      "X04",
      "X05",
      "X06"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/cargo-xlsx/",
    "budgetMinutes": 300,
    "stop": "Stop on unsupported workbook structure, formulas, invalid data, resource bounds, unsafe effects or exhausted budget; preserve failures and prior state",
    "next": "Independent review of exact implementation, finite evidence and limitations"
  },
  "rows": [
    {
      "id": "X01",
      "state": "NOT_STARTED",
      "gap": "Excel template and roundtrip not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    },
    {
      "id": "X02",
      "state": "NOT_STARTED",
      "gap": "Value-only parsing and CSV parity not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    },
    {
      "id": "X03",
      "state": "NOT_STARTED",
      "gap": "Workbook safety and malformed input rejection not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    },
    {
      "id": "X04",
      "state": "NOT_STARTED",
      "gap": "Atomic and race handling not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    },
    {
      "id": "X05",
      "state": "NOT_STARTED",
      "gap": "Solver and historical snapshot compatibility not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    },
    {
      "id": "X06",
      "state": "NOT_STARTED",
      "gap": "Actual desktop and phone evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/cargo-xlsx/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "General spreadsheets, real equipment validation and full MVP remain incomplete",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

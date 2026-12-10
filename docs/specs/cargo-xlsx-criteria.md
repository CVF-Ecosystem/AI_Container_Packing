# Cargo XLSX manifest criteria

Finite offline XLSX extension of the reviewed [CSV manifest](cargo-csv-criteria.md) and [editable cargo](editable-cargo-criteria.md) contracts. The template is synthetic and input values are operator supplied, not certified equipment, physical strength or safe loading. No new dependencies, external services or network are authorized. Action-specific admission and independent review precede implementation.

## Cargo XLSX acceptance criteria

Workbook input is value-only `.xlsx` with one visible worksheet and no other worksheet, exact header keys `sku`, `lot`, `quantity`, `length_mm`, `width_mm`, `height_mm`, `mass_kg`, `max_above_kg` in the first row, and 1–100 total required units using the existing cargo validation. SKU and lot are text cells, preserving leading zeroes. Blank maximum load is unknown; explicit numeric zero is a declared operational allowance, not measured strength. XLSX input is distinct from the layout CSV export.

| ID | Required result |
| --- | --- |
| X01 | Download a local, clearly synthetic Excel template with one visible sheet, exact headers, example row, clear units, no container payload, and verify it can be imported unchanged. |
| X02 | Parse finite XLSX cell values, including shared or inline text and numeric cells, without interpreting formulas; preserve text labels and row order and match equivalent CSV Job data. |
| X03 | Reject invalid ZIP/XML, resource-limit breaches, macros, external references, hidden/multiple worksheets, formula cells even with cached values, errors, booleans, dates, unsupported cell types and ambiguous or malformed headers without partially changing current state. |
| X04 | Import atomically into editable rows and invalidate the prior result only on success; preserve prior form and current result on failure, and discard late responses when a newer user action supersedes them. |
| X05 | User-initiated solve uses the existing one-bin solver and validators; blank maximum load stays INCOMPLETE / S02 NOT_CHECKED before native, explicit zero remains zero, and new plus historical snapshots/export paths remain consistent. |
| X06 | Through actual desktop and phone-sized local UI verify XLSX/CSV Job parity, template roundtrip, positive native solve, blank versus zero, malformed and dangerous workbooks, row limits, failure atomicity, races, export/reopen and prior snapshots; record commands, source/version and before/after screenshots. |


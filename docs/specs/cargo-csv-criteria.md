# Cargo manifest CSV criteria

Finite offline CSV extension of the independently reviewed editable one-container manifest. Source: [editable manifest criteria](editable-cargo-criteria.md), [import/export safety](../../reference/handoff-v4.3.1/08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md), and [editable integration review](../reviews/editable-cargo/independent-review.md). This action does not implement XLSX, arbitrary CSV mapping or prove physical loading safety. Review source and action before implementation.

## Cargo CSV acceptance criteria

Cargo manifest CSV uses exactly these field names, with each appearing once: `sku`, `lot`, `quantity`, `length_mm`, `width_mm`, `height_mm`, `mass_kg`, `max_above_kg`. Required limits and unknown-strength meaning are inherited from the editable manifest. Files use UTF-8 with optional BOM; comma or semicolon is the delimiter and quoted labels may contain the delimiter or escaped quotes. A cargo input is not a layout/result export.

| ID | Required result |
| --- | --- |
| F01 | Provide a locally downloadable manifest CSV template with the exact headers, clear units and one explicitly synthetic, valid example row that can be imported unchanged; do not include a payload. |
| F02 | Parse valid comma and semicolon UTF-8 manifests, including optional BOM and properly quoted Unicode labels, with one-to-one field mapping and preserved values and row order. Decimal comma is allowed only inside a quoted comma-delimited field or an unquoted semicolon-delimited field. |
| F03 | Validate the entire file and total count before changing the editable rows; malformed encoding, headers, column counts, quoting, numeric values or 1–100 unit limits produce a clear row or file error without partial import or lost prior state. |
| F04 | Preserve blank maximum load as unknown; imported values use the same supported manifest validation, single-bin solver, source identity, unknown-strength and incomplete-result semantics as manual entry. |
| F05 | Successfully importing new input hides or marks the prior result stale, while a failed import preserves existing rows and currently displayed result; explicitly reject result-layout CSV as cargo input. |
| F06 | Verify actual local UI on desktop and simulated phone for template, comma and semicolon import, Unicode quoting, valid solve/export, blank strength, malformed and boundary cases, stale behavior, unchanged state on failure and legacy reopen, recording screenshots and exact results. |


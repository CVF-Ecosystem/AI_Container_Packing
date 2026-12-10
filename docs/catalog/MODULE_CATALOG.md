# Module Catalog

Machine-readable source: `docs/catalog/MODULE_REGISTRY.json`

Status: GOVERNED

## Metrics

- Total modules: 9
- Enforced: 0
- Partial: 9
- Contract-only: 0
- Stub: 0
- Deprecated: 0

| id | status | path | evidence | description |
|---|---|---|---|---|
| m1-local-packing | PARTIAL | `app/container_app.py` | docs/reviews/dimension-profile/independent-review.md | Solves bounded one-bin manifests with per-line nominal, measured-outer or conservative declared dimensions; virtual reserves remain zero. |
| m1-replay | PARTIAL | `preview/viewer.html` | docs/reviews/single-container-partial/independent-review.md | Presents selected-snapshot placement, unplaced units and utilization; exports and reopens same-installation snapshots without asserting route safety. |
| m2-active-job-cas | PARTIAL | `app/active_job.py` | docs/reviews/measurement-atomic-cargo/independent-review.md | Serializes canonical local active Job updates using exact identity and revision conflict detection. |
| m2-cargo-csv | PARTIAL | `app/cargo_csv.py` | docs/reviews/cargo-csv/independent-review.md | Imports bounded UTF-8 cargo CSV with atomic validation and a local template; arbitrary mapping is not supported. |
| m2-cargo-xlsx | PARTIAL | `app/cargo_xlsx.py` | docs/reviews/cargo-xlsx/independent-review.md | Imports a bounded value-only single-sheet XLSX manifest atomically; arbitrary workbooks and formulas are not supported. |
| m2-measurement-selection | PARTIAL | `app/measurement_profile.py` | docs/reviews/measurement-atomic-cargo/independent-review.md | Selects source-bound observations and maps declared profile evidence; actual field measurements require separate review. |
| m2-plan-xlsx-export | PARTIAL | `app/plan_xlsx.py` | docs/reviews/xlsx-offline-delivery/independent-review.md | Exports a source-bound per-UID review workbook; observations are separate from the immutable source and field validation remains open. |
| m2-row-margin | PARTIAL | `app/row_margin.py` | docs/reviews/identified-row-margin/independent-review.md | Projects conservative world-Y row slack from a selected validated snapshot; ambiguous corridors return N/A and extra fit is not guaranteed. |
| m2-windows-portable | PARTIAL | `packaging/start_windows_portable.py` | docs/reviews/xlsx-offline-delivery/independent-review.md | Prepares the pinned solver offline from a bundled runtime; validation is limited to the tested Windows host. |

# Module Catalog

Machine-readable source: `docs/catalog/MODULE_REGISTRY.json`

Status: GOVERNED

## Metrics

- Total modules: 5
- Enforced: 0
- Partial: 5
- Contract-only: 0
- Stub: 0
- Deprecated: 0

| id | status | path | evidence | description |
|---|---|---|---|---|
| m1-local-packing | PARTIAL | `app/container_app.py` | docs/reviews/dimension-profile/independent-review.md | Solves bounded one-bin manifests with per-line nominal, measured-outer or conservative declared dimensions; virtual reserves remain zero. |
| m1-replay | PARTIAL | `preview/viewer.html` | docs/reviews/single-container-partial/independent-review.md | Presents selected-snapshot placement, unplaced units and utilization; exports and reopens same-installation snapshots without asserting route safety. |
| m2-cargo-csv | PARTIAL | `app/cargo_csv.py` | docs/reviews/cargo-csv/independent-review.md | Imports bounded UTF-8 cargo CSV with atomic validation and a local template; arbitrary mapping is not supported. |
| m2-cargo-xlsx | PARTIAL | `app/cargo_xlsx.py` | docs/reviews/cargo-xlsx/independent-review.md | Imports a bounded value-only single-sheet XLSX manifest atomically; arbitrary workbooks and formulas are not supported. |
| m2-row-margin | PARTIAL | `app/row_margin.py` | docs/reviews/identified-row-margin/independent-review.md | Projects conservative world-Y row slack from a selected validated snapshot; ambiguous corridors return N/A and extra fit is not guaranteed. |

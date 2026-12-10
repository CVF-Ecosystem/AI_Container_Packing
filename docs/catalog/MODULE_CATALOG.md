# Module Catalog

Machine-readable source: `docs/catalog/MODULE_REGISTRY.json`

Status: GOVERNED

## Metrics

- Total modules: 2
- Enforced: 0
- Partial: 2
- Contract-only: 0
- Stub: 0
- Deprecated: 0

| id | status | path | evidence | description |
|---|---|---|---|---|
| m1-local-packing | PARTIAL | `app/container_app.py` | docs/reviews/m1-integration/independent-review.md | Runs and checks the supported synthetic Job and its low-payload derivative locally; arbitrary Jobs remain unsupported. |
| m1-replay | PARTIAL | `preview/viewer.html` | docs/reviews/m1-integration/independent-review.md | Presents a validated synthetic run and exports JSON/CSV; reopening requires its local snapshot and loading path is unverified. |

# Cancel and timeout criteria

Finite offline lifecycle extension of the [technical run-state contract](../../reference/handoff-v4.3.1/01_TECHNICAL_CONTRACT.md), [timeout presentation](../../reference/handoff-v4.3.1/04_AI_AND_3D_CONTRACT.md) and [partial review](../reviews/single-container-partial/independent-review.md). No provider governance behavior claim follows from process tests. Independent action review and admission precede BUILD.

## Cancel and timeout acceptance criteria

One local user-initiated solve has one app-owned unique Run/request token and existing bounded native 15-second / worker 22-second budgets. The existing synchronous `/solve` interface remains compatible. Cancel wins only before result publication: terminate the correct worker process and reap it, return CANCELED, and publish no new Plan or snapshot. If publication already committed, the completed result wins; a late or repeated cancel must not erase it or affect another run. A TIMEOUT with an actual safely returned validated candidate of that same run may be shown with its timeout and nonoptimality disclosure; a hard deadline without such a candidate yields TIMEOUT with no Plan/view. No manual cancellation may present an incumbent or pretend to certify solver behavior.

| ID | Required result |
| --- | --- |
| T01 | Offer clear cancel control only during the active solve, bind it to the correct unique request and keep default and partial solve workflows and legacy synchronous endpoint compatible. |
| T02 | Demonstrate a real bounded Windows worker process is terminated and reaped when cancellation wins before publication, without snapshot, CSV or a new accepted Plan; preserve prior historical snapshots and clear current view appropriately. |
| T03 | Synchronize cancel and publish, including cancel-before-registration, repeated or late cancel, concurrent or fresh subsequent run and form/input change; no stale result or cancellation can affect another run. |
| T04 | Distinguish user cancellation, timeout, solver failure and ordinary completion in UI and persisted run evidence. Preserve native timeout candidate only when same-run source, goal and required validation actually pass; otherwise no valid Plan, with no optimality or infeasibility claim. |
| T05 | Verify actual local Windows subprocess lifetime, race paths, legacy/full and partial runs, timeout branches and independent validation; separate synthetic timeout UI simulations from observed native timeout evidence and capture before/after desktop and phone UI. |


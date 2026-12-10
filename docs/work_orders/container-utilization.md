# One-container utilization display

Status: READY
dispatchKind: INITIAL

The operator requests a display of utilization from the exact accepted Plan in one container. This packet is proposed; independent review and action-bound activation/pre-dispatch checks precede BUILD. No new export formats, external network, provider, package installation, publication or other service. Existing 127.0.0.1-only local app, snapshot renderer and documented exports stay in scope.

## Calculation and boundaries

Use only selected snapshot Job/Run/Plan after existing source identity and validation requirements. For each unique placed UID resolve that same frozen Job unit/type and `body_size_mm` in the final Plan; sum integer mm³ of BODY placements and exact kg of placed units, not nominal dimensions, total requested cargo or solver envelope. Count placed and unplaced against the recorded target set. Divide by declared positive interior dimensions and user-declared positive payload. Display used BODY m³ / internal reference m³, geometric difference in m³, used gross kg / declared payload, remaining kg and percentages. ISO dimensions represent minimum reference sizes, not measurements of a specific container. Leave existing JSON/CSV output schema and historical snapshot bytes unchanged.

Round only for display; compute from exact integral mm³ and decimal kg (or mathematically equivalent bounded exact arithmetic). Define formatting so a positive nonzero value never appears as zero without a less-than qualifier, and below-full utilization never appears as exactly 100%; distinguish zero and exact full. Unknown/duplicate/missing UID, nonpositive denominator, negative result, unvalidated or inconsistent source must produce an explicit unavailable/error state, never a fabricated 0/100 or silent clamp. Do not infer a new business success or change validation state. For old supported snapshots without fields needed for a metric, show that metric unavailable and name the missing field; do not mutate data to fill it.

Place a concise explanation adjacent to the metric: unused volume includes gaps, clearances and reserved space and may be distributed; it is not an available contiguous cavity or guarantee that further cartons fit. Payload is the declared value; modeled container size and declared cargo weight do not certify real operations, load distribution, floor pressure or route. Keep the existing unverified loading-path notice. A change in current form invalidates or marks stale the current result; reopening a historic Plan shows only its own original values.

Allow changes only to `app/`, `preview/`, `docs/reviews/container-utilization/` and project continuity/documentation. Preserve previous evidence, installed runtime, reference handoff, receipts and prior snapshot/export contracts. Test the same Job in before-version and after-version at desktop and simulated phone, including a real generated selected Run, manually calculated positive 3-carton example, another independent changed mass/size, exact zero/full/near-zero/near-full formatting, invalid/missing dimensions or payload, duplicate/missing identity and supported legacy reopen. Check exported JSON/CSV still reflect the source and are not rewritten. Retain screenshots, commands and exact arithmetic evidence; repeat tests in an isolated ignored local-runs directory to avoid overwriting proof.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; docs/reviews/container-utilization/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/container-utilization-criteria.md",
    "heading": "## Container utilization acceptance criteria",
    "sha256": "b13141db3d1435e6142cc0d2a91e87a5b1b8dad8d847caec62417f477beb5e98"
  },
  "milestone": {
    "id": "M2_CONTAINER_UTILIZATION",
    "consumer": "Local container planner",
    "outcome": "See accurate one-container geometric and payload utilization for the exact selected accepted Plan",
    "checkpoint": {
      "trigger": "UI calculations and finite independent evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review arithmetic, source identity, rounding, limits and historical snapshot evidence"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "U01",
      "U02",
      "U03",
      "U04",
      "U05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; docs/reviews/container-utilization/",
    "budgetMinutes": 180,
    "stop": "Stop on inconsistent or invalid snapshot, unsupported arithmetic, missing data, unsafe effects or exhausted budget; preserve failure without displaying fabricated figures",
    "next": "Independent review of exact implementation, calculations and evidence"
  },
  "rows": [
    {
      "id": "U01",
      "state": "NOT_STARTED",
      "gap": "Selected snapshot volume metrics not yet implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/container-utilization/",
      "evidence": []
    },
    {
      "id": "U02",
      "state": "NOT_STARTED",
      "gap": "Selected snapshot payload metrics not yet implemented",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/container-utilization/",
      "evidence": []
    },
    {
      "id": "U03",
      "state": "NOT_STARTED",
      "gap": "Snapshot identity and invalid-data behavior not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/container-utilization/",
      "evidence": []
    },
    {
      "id": "U04",
      "state": "NOT_STARTED",
      "gap": "Rounding and non-fit claim limits not yet demonstrated",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/container-utilization/",
      "evidence": []
    },
    {
      "id": "U05",
      "state": "NOT_STARTED",
      "gap": "Actual interface and independent arithmetic evidence not yet recorded",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/container-utilization/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Full MVP, actual equipment measurement and field validation remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

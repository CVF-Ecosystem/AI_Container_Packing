# Draft — A17 observation selection and A21 atomic active input

Status: READY

Independent action-specific admission and trusted pre-dispatch are required before dependent BUILD.
dispatchKind: INITIAL

## Source and boundaries

Sources: `reference/handoff-v4.3.1/02_ACCEPTANCE_AND_PILOT.md` A17 and A21, `06_MEASUREMENT_AND_FIELD_REVIEW.md` §§2–4 and `08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md`. Operator authorized continuing these internal MVP gaps; real observations and M3 field pilot remain separate.

## A17 — companion observation selection

Given a bounded, explicit raw synthetic or recorded observation set, require unique observation identifiers, sample identifiers, SKU/lot, compatible reference axes, carton/measurement state, unit, measurement time and three positive integer millimetres; reject non-mm units and fractional values without silently converting or rounding. Selected observations must match the specified SKU/lot, axes and condition; malformed, incompatible, duplicate or missing data cannot be silently discarded. Explicit exclusions retain IDs and reasons. `PER_AXIS_OBSERVED_MAX` calculates maxima over the selected set only. Count distinct physical `sample_id` separately from selected observation count; measured_at is the latest selected observation timestamp normalized to UTC. Preserve source reference/revision, selected and excluded IDs, sample IDs, raw evidence, method, assumptions, author, timestamp, results, content hash and revision in an immutable companion selection record. Source type accurately distinguishes SYNTHETIC from MEASURED or DECLARED; do not convert empty templates to measurements. The local dependency-free companion CLI produces an immutable selection and amended canonical Job mapped to existing measured outer, profile revision and measurement source reference fields. Opening the supported resulting Job and solving natively must preserve that source while profile is unchanged; dimension, SKU/lot or mode edits explicitly reset provenance to operator DECLARED. Do not add unsupported Job schema fields or alter old snapshots. One source case explicitly covers 3 observations of one physical carton and synthetic maxima [472,310,262], ordering independence, invalid/mixed-lot and exclusions, and raw/source integrity. No field-data claim or mandatory new UI.

## A21 — shared atomic active input service

Specify active editable input owner and lifetime clearly; saved Job/Plan snapshots remain immutable. A form import before required payload is supplied is a staged preview, not a committed Job; preserve this workflow. Commit a fully validated canonical Job at the existing Tính phương án step (or a clearly named explicit save step). Any GUI/import caller preparing an active update carries exact expected `(job_id, job_revision, job_hash)` of its base. Validate and stage the whole candidate, then under one shared lock compare all three with current active tuple and publish exactly one new revision only on equality. A changed job ID, revision, or same-ID/revision different hash rejects as conflict without rebase or partial changes; caller may inspect and retry. For two callers on one base, at most one commits. Changes between validation and commit also conflict. Invalid/corrupt/oversized/canceled imports do not alter active state or its saved snapshot. Existing per-page generation and stale UI controls remain supplementary, not proof of server CAS. Define recovery and explicit scope of local process restart; do not claim multi-process/distributed locking without implementation and evidence. Ensure all GUI and import paths use the same service, expose clear conflict feedback, preserve old exports/reopen, and verify state and files after failure.

## Required admission and evidence

Pin separate acceptance IDs and normalized authority section in a successor work order and coverage registry only after current work is at an allowed transition. Pre-dispatch independent review must approve affected paths, ownership, shared identity semantics, data limits and effect boundaries. Evidence includes two actual local callers racing one tuple; same id/rev different hash, different job, changed-between-validate-and-commit and failed import; browser desktop/phone same workflow before/after; synthetic selection fixtures, source and record hashes, review and actual supported-schema mapping. No external network, customer data, provider, new dependency or modification of existing snapshot history is authorized by this action. Rebuild and bind final archive hash, then verify a fresh non-ASCII extraction and packaged companion CLI, with same-host scope and clear target-machine limits.

## Required units, XY reserve and saving Job

Add an explicit required/optional row choice while preserving existing all-required behavior in all-fit and existing all-optional partial defaults when no declaration was supplied. For partial search retain all required UIDs as required and optional selection goal count then nominal volume; never declare a candidate successful if a required UID was omitted. Verify native runtime with a small required item plus larger optional rival, and enforce final independently checked GOAL01. If native selected objective cannot support required constraints, fail closed and report capability gap; do not claim unsupported search/optimality. Add separate declared nonnegative virtual reserve on local X and Y faces, zero Z reserves for this supported stacking policy. BODY, collision envelopes, solver bounds and independent checks, rotations supported by policy, utilization and scoped row margin must maintain separate semantics; test reserve without double-counting and unchanged measured outer. Preserve old input and exports by defaulting absent reserves to zero. Offer explicit save canonical Job JSON even when no valid Plan exists; this must not imply solve or overwrite frozen snapshots.


## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/measurement-atomic-cargo-criteria.md",
    "heading": "## Successor acceptance criteria",
    "sha256": "1c36a7d3989381239a80489bbae62957744dcaf7a105415744cb92c3dd6e5ef7"
  },
  "milestone": {
    "id": "M2_MEASUREMENT_ATOMIC_CARGO",
    "consumer": "Local container planner",
    "outcome": "Enable source-bound measurements and atomic active Job updates with required cargo and explicit lateral reserve",
    "checkpoint": {
      "trigger": "Actual application integration and independent evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess source provenance, atomicity, geometry and actual native required coverage"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "S01",
      "S02",
      "S03",
      "S04",
      "S05"
    ],
    "owner": "Local implementation worker",
    "output": "app/; preview/; probes/m1_native_probe.py; packaging/; release/; scripts/package_windows.py; .cvf/runtime/windows-packaging/; docs/reviews/windows-offline/; docs/reviews/measurement-atomic-cargo/; project continuity and documentation records",
    "budgetMinutes": 480,
    "stop": "Stop on unsupported native required semantics, geometry mismatch, CAS conflict integrity failure, untrusted provenance or unapproved effect; retain evidence and admit any repair",
    "next": "Independent review and finite evidence before any readiness claim"
  },
  "rows": [
    {
      "id": "S01",
      "state": "NOT_STARTED",
      "gap": "Source selection and provenance mapping pending",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": []
    },
    {
      "id": "S02",
      "state": "NOT_STARTED",
      "gap": "Shared active Job CAS pending",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": []
    },
    {
      "id": "S03",
      "state": "NOT_STARTED",
      "gap": "Required/optional native partial support pending",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": []
    },
    {
      "id": "S04",
      "state": "NOT_STARTED",
      "gap": "Separate XY reserve pending",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": []
    },
    {
      "id": "S05",
      "state": "NOT_STARTED",
      "gap": "Job saving and full-flow evidence pending",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Successor implementation and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Field pilot and target-machine verification remain open",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

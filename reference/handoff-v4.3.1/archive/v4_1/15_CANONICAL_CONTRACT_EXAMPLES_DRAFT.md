# 15 — Canonical Job & Run Examples (illustrative draft)

**Status:** `SPEC_SKETCH`, **not** a formally validated JSON Schema, not installed API behavior. Examples deliberately tiny; extend under SPEC gate after G0/G1 probes.

## Units and coordinates
- Unit convention: **integer mm**, **kg** for mass (decimal kg permitted), **ISO-8601 UTC** timestamps, all field names explicit.
- Canonical origin: **door-left-floor**, +X inward to far end, +Y toward right viewed from door, +Z upward.
- Half-open extents `[x, x+dx)` and negative coordinates are invalid for placed boxes.
- Orientation tokens: `XYZ, YXZ, ZYX, YZX, XZY, ZXY` define local-axis permutations; **solver binding mapping is unverified** until tested. Face-specific allowances must permute and sign-map consistently; if an orientation includes reversals, define them before use.
- Container/preset data must include source, revision, and *verified status*. Test dimensions below are synthetic, not a real ISO/reefer specification.

## Example A: `Job` (descriptive, not complete schema)
```json
{
  "schema_version": "0.1-draft",
  "job_id": "pilot-SYN-001",
  "job_revision": 1,
  "container": {
    "container_id": "SYN-TEST-1000",
    "kind": "DRY_TEST_FIXTURE",
    "interior_mm": [1000, 1000, 1000],
    "door_opening_mm": [900, 900],
    "payload_kg": 1000,
    "data_source": "synthetic-fixture",
    "source_revision": "SYN-1",
    "verified_for_real_unit": false
  },
  "cargo_types": [
    {
      "sku": "BOX-A",
      "nominal_mm": [500, 500, 500],
      "mass_kg": 10,
      "rotation_allowed": ["XYZ"],
      "measurement_profile": {
        "lot": "LOT-01",
        "mode": "CONSERVATIVE",
        "local_face_allowances_mm": [0, 0, 0, 0, 0, 0],
        "sample_count": 0,
        "source": "synthetic-demo-no-physical-measurement",
        "uncertainty_policy": "SYNTHETIC_ONLY"
      }
    }
  ],
  "cargo_units": [
    {"uid": "A-001", "sku": "BOX-A", "required": true},
    {"uid": "A-002", "sku": "BOX-A", "required": true}
  ],
  "goal": {
    "mode": "CAN_ALL_FIT",
    "require_all_optional": true,
    "priority_policy_id": "required-first-v0"
  },
  "policy": {
    "required_checks": ["I01", "I02", "I03", "G01", "G02", "G03", "W01", "R01"],
    "gap_clearance_mm": 0,
    "wall_clearance_mm": 0,
    "solver_budget_s": 10,
    "policy_version": "pilot-draft-0.1"
  }
}
```

`job_hash` derives from a *canonicalized validated job*, covering container geometry/source revision, units/measurements, objective, cargo requirements, check policy, and other feasibility-affecting inputs. The serialization algorithm (e.g. ordered-key UTF-8) must be **specified and versioned** before implementation. The synthetic `CONSERVATIVE` profile is not permission to use zero bulging for real cargo.

## Example B: `RunRecord` + `ValidatedPlan` (illustrative, not a solver result)
```json
{
  "schema_version": "0.1-draft",
  "run_id": "RUN-SYN-001",
  "job_id": "pilot-SYN-001",
  "job_revision": 1,
  "job_hash": "PLACEHOLDER_COMPUTED_AT_RUNTIME",
  "run_state": "COMPLETED",
  "solver": {"name": "candidate", "version": "UNVERIFIED", "time_budget_s": 10},
  "goal_result": "ALL_TARGET_UNITS_PLACED",
  "plan_validation": "VALIDATED_DECLARED_CHECKS",
  "placements": [
    {"uid": "A-001", "x_mm": 0, "y_mm": 0, "z_mm": 0, "dx_mm": 500, "dy_mm": 500, "dz_mm": 500, "orientation": "XYZ"},
    {"uid": "A-002", "x_mm": 500, "y_mm": 0, "z_mm": 0, "dx_mm": 500, "dy_mm": 500, "dz_mm": 500, "orientation": "XYZ"}
  ],
  "unplaced": [],
  "constraint_results": [
    {"id": "I02", "status": "PASS", "method": "uid-accounting", "evidence": "two unique units accounted"},
    {"id": "G02", "status": "PASS", "method": "half-open-aabb", "evidence": "all placements within fixture"},
    {"id": "D02", "status": "NOT_CHECKED", "method": "none", "evidence": "insertion path out of scope"}
  ],
  "required_checks_not_checked": [],
  "disclosure": ["OPERATIONAL_SAFETY_NOT_CERTIFIED", "UNVERIFIED_LOADING_PATH"],
  "illustration_only": true
}
```

**Example B intentionally omits detailed rows for the remaining required checks; do not treat it as proof that `VALIDATED_DECLARED_CHECKS` has actually been calculated.** `D02` can be `NOT_CHECKED` while scoped plan validation passes only if `D02` is explicitly non-required. UI/export must still disclose it.

## Error / boundary contract (candidate)
- Missing `mass_kg`: `INPUT_MASS_REQUIRED`; do not use solver's `volume` default as cargo weight.
- Invalid `orientation` or dimension: `INPUT_INVALID_DIMENSION_OR_ROTATION` with row/uid/field.
- Capability missing for declared required constraint: `UNSUPPORTED_REQUIRED_CONSTRAINT`; block supported-mode claim.
- No complete required-unit plan found by budget: `NOT_FOUND_IN_BUDGET`; not a mathematical infeasibility claim.
- 3D overlap / out-of-bounds: `VALIDATION_GEOMETRY_FAIL`.
- Changed source/measurement/objective after solve: `STALE_JOB_REVISION`.
- Solver crash/time budget: run `ERROR` / `TIMEOUT`, plan may be absent or prior archived and clearly attributed.

## Required formalization before SPEC lock
- Validate with actual schema tooling, two roundtrip fixtures, orientation face mapping under all permitted rotations, repeated UID failure and stale job/source-change tests.
- Define whether **same sku, different lot** generates distinct cargo types and how exact mass/measurement is carried per UID.
- Define numeric mass precision, source provenance validation and digital signing/hash not required unless proven necessary.

## Draft interfaces newly required for DESIGN

- `UpdateProposal(expected_job_revision, patch, source, actor, reason)` -> validated diff, not implicit commit.
- `apply_input_patch` -> new immutable job revision/hash; old plans/replays marked stale.
- `ReplayManifest(job_hash, run_id, plan_hash, sequence_kind, path_check, steps)` -> stable render contract; each step binds one UID, staging pose, final calculated pose, motion parameters and verification status.
- `get_replay_manifest(run_id, plan_hash)` -> read-only programmatic interface for GUI/optional external agent.

A complete **illustrative JSON example** with caveats is in `17_DATA_DRIVEN_3D_SIMULATION_CONTRACT.md` §5. Not a validated JSON Schema; no guarantee that an insertion path is physically feasible.

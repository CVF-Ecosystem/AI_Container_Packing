# 17 — Data-Driven 3D Simulation / Replay Contract (MVP REQUIRED)

**Source:** Explicit user clarification 2026-11-18: MVP must demonstrate **real movement tied to actual cargo and computed plan**, not a decorative or unrelated animation. **Status:** user-confirmed product intent; mechanics below PROPOSED for SPEC and verification. **BUILD NOT AUTHORIZED.**

## 1. Definition of Done: what "real dynamic demonstration" means

The MVP must display cargo **moving in 3D as a function of the actual Job and selected solver/validator Plan**, not a pre-recorded generic video/scene. Each moving object corresponds to an actual cargo UID, exact normalized dimensions/orientation, solver final coordinate, and scenario policy. Changing cargo quantity, dimensions, rotation, container, bulging/clearance or selected run must generate a correspondingly different replay after re-solving/revalidating.

**Minimum core UX:** Play / Pause / Next / Previous / Reset, speed slider, progress and visible step index; selection highlights UID/SKU, dimensions, mass, orientation and intended position; camera orbit/zoom with fixed orientation reference; surface/container remains anchored. Export and replay use **the same** validated source snapshot and plan hash.

A simple object fade-in or arbitrary box movement unrelated to placements is **not acceptable**.

## 2. Three layers; do not mislabel them

| Layer | Source and behavior | Allowed claim | MVP position |
|---|---|---|---|
| **A. Placement-bound motion** | For each UID, interpolate object from a declared staging position near/outside the door to its *exact* solver final placement; dimensions and orientations come from plan | Data-driven animated visualization, **not verified loading path** | **Required MVP**, with explicit disclosure when path unchecked |
| **B. Geometry-checked route** | Validate path sampled/swept against container, door aperture, already placed cargo and zones; verify intermediate pose and support assumptions | `GEOMETRY_PATH_CHECKED` only for declared movement model, resolution and constraints | Preferred bounded MVP probe / conditional addition; do not imply operator feasibility |
| **C. Operationally executable loading** | Handling equipment, lifting clearance, reach, carton deformation, access, staging, stability during operations, safety | Requires separately reviewed domain tests/field evidence | Post-MVP |

A planned continuous motion path should ideally not traverse previously positioned cargo; **if no geometry-valid path is found, do not animate an apparently collision-free, executable path and claim success**. Offer a visibly labeled placement reveal/step-through fallback and highlight that path is `NOT_CHECKED` / `FAILED`; do not misrepresent it as an achievable loading operation.

## 3. Canonical data flow

```
Editable Job / Measurement Profile / Container
                     |
                   Solve
                     v
Immutable normalized PackingResult [job_hash, run_id, placements, unplaced]
                     |
              Independent validator
                     |
              ValidatedPlan Snapshot
                     |
        Replay Builder [geometry, sequence, paths, coverage]
                     |
  ReplayManifest [job_hash, run_id, plan_hash, sequence_id, path_status]
                     |
      Interactive Viewer (render each time t deterministically)
```

Do not compute placements independently in the renderer. Rendering transforms are derived from canonical half-open AABBs, declared local->world axis permutation, and `door-left-floor` coordinate. 3D engine units may be meters internally, but input/output remain integer mm with explicit `mm -> scene units` transform.

## 4. Sequence semantics

- A solver returns **final placement locations**, not necessarily an executable loading order.
- MVP may generate a **presentation sequence** based on layout (e.g., rear-first then front, bottom before top) with deterministic tie-breaking, clearly marked `PRESENTATION_ORDER`.
- Each frame of the **placement-bound motion** uses the same real UID and a path ending exactly at the final placement. Define a simple staged approach motion in the container coordinate frame, but label `UNVERIFIED_LOADING_PATH` unless geometric path verification is performed.
- If an attempted path intersects another loaded carton or zone, display a **path problem**, never quietly fly the box through existing contents as if feasible. Geometry-check option can reject/skip and show explanatory placement step.
- A `GEOMETRY_PATH_CHECKED` result is valid only for that specific sequence, moving-box envelope, collision model and sample tolerance. It is **not** certification of forklift or manual handling.
- Repeated/modified job invalidates sequence and replay; do not keep stale routes.

## 5. Candidate ReplayManifest (illustrative, not final JSON Schema)

```json
{
  "schema_version": "replay-draft-0.1",
  "job_hash": "HASH_OF_JOB_SNAPSHOT",
  "run_id": "RUN-EXAMPLE-001",
  "plan_hash": "HASH_OF_NORMALIZED_VALIDATED_PLAN",
  "sequence_id": "SEQ-EXAMPLE-001",
  "sequence_kind": "PRESENTATION_ORDER",
  "path_check": {
    "status": "NOT_CHECKED",
    "method": "none",
    "limitations": ["UNVERIFIED_LOADING_PATH", "OPERATIONAL_SAFETY_NOT_CERTIFIED"]
  },
  "steps": [
    {
      "step": 1,
      "uid": "BOX-001",
      "from_mm": [-1000, 0, 0],
      "to_mm": [1000, 0, 0],
      "orientation": "XYZ",
      "motion_kind": "STAGED_TRANSLATION",
      "path_status": "UNVERIFIED",
      "duration_ms": 1200
    }
  ]
}
```

`from_mm` is a temporary **staging pose** in the animation coordinate frame, **not** a placement and not subject to nonnegative packing bounds. Define whether `from/to` address the lower-left-front corner or center and freeze this in SPEC. A negative staging X does not permit negative carton placements inside the container.

## 6. Update behavior

Input editor changes `CargoUnit`, SKU quantity, measurement profile, orientation, clearance, container source or constraints -> new job revision/hash -> **old plan and replay STALE**. User must solve/revalidate and regenerate replay. Select an archived run -> replay its original immutable job/plan, with visible date/hash; no cross-run mixing.

Moving the camera, changing playback speed, selecting/highlighting SKU does **not** mutate job or plan. Manual placement edit is a different scenario: revalidation and new plan hash required.

## 7. Rendering and performance principles

- For rectangular cartons, **procedural box meshes directly from canonical placements** are preferred. Do not require Blender, glTF export or complex mesh pipelines for normal MVP replay. Three.js or equivalent viewer can animate many shared geometries/materials efficiently, with item IDs retained in pick metadata.
- Keep calculation separate from animation: solver should not rerun for every frame; cache one immutable plan. Viewer interpolates transforms from the manifest.
- Camera/view can use animation but is not the product's required dynamic demonstration; **cargo must actually move according to plan**.
- Any 3D screenshot, report or Play/Step state must resolve back to one `job_hash`, `run_id`, `plan_hash` and exact UID set.

## 8. Acceptance candidates

- **SIM-01:** Distinct SKU counts + shapes -> replay displays exact number and dimensions of placed units, never generates extra boxes.
- **SIM-02:** Final frame item poses match plan coordinates/orientations within explicit scene conversion tolerance; export rows match UID.
- **SIM-03:** Change SKU dimensions, bulging or allowed rotations -> prior replay stale; new run causes visibly different geometry/layout where solution changes.
- **SIM-04:** Play/Pause/Next/Previous/Reset keep deterministic state: returning to step k yields same poses/selection.
- **SIM-05:** A UID placed in two steps or a missing UID -> error, not silent duplication/deletion.
- **SIM-06:** Rejected plan/geometry error -> no authoritative "successful loading" animation; show reasons.
- **SIM-07:** Collision/insertion-path counterexample -> no misleading `PATH_VERIFIED`; geometric fallback clearly labeled.
- **SIM-08:** Display explicit `PRESENTATION_ORDER` and `UNVERIFIED_LOADING_PATH` until a checked sequence is evidenced.
- **SIM-09:** Change job during playback -> stop/mark stale, not quietly mix runs.
- **SIM-10:** A sample scene of mixed dimensions, rotations and 10-mm-per-side bulging remains bound to job and solver outputs, not canned motion.
- **SIM-11:** Viewer supports at least basic orbit, zoom, per-UID selection and play controls in offline Windows pilot.
- **SIM-12:** A regression comparing plan JSON/Excel/3D final poses matches at every UID under the same coordinate transform.

## 9. Scope decision for MVP

**Must:** data-driven cargo motion from staging toward final locations, playback controls, UID trace, run revision/validation disclosure, input-dependent regeneration, consistent final snapshot.

**Bounded probe before lock:** viability of simple door-aligned path generation and sampled/swept collision checks for the selected Dry pilot. If it cannot be achieved without excessive complexity, retain a **clearly labeled data-driven placement motion / reveal**, not a fictional safe-loading sequence.

**Not required:** general-purpose robotic trajectory planning, accurate forklift kinematics, photorealistic animation, physics simulation, global optimum loading sequence or Blender runtime dependency.

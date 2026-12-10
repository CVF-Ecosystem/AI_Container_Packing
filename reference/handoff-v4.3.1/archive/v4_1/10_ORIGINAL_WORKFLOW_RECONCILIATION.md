# 10 — Original Workflow & Module Design Reconciliation

**Source:** Original flowcharts and module trees pasted by user in current conversation (2026-11-17). **Status:** historical user-supplied design input, NOT approved implementation. This file explicitly preserves ideas previously missing from research package.

## A. Original 8-stage user workflow, preserved
1. **Application startup:** load desktop GUI (PyQt/Tkinter candidates), initialize Data, AI Engine, Renderer.
2. **Input:** product name, dimensions, weight, quantities, container L/W/H; in-memory/JSON persistence.
3. **Preprocess:** instantiate Item/Container, assign IDs and colors, check input and fit, create DataModel.
4. **Packing engine:** heuristic/genetic candidates, compute x/y/z and rotation, collisions, iterate fill/CoG.
5. **Renderer mapping:** turn placements into container/box meshes, colors, labels/tooltips.
6. **GUI result:** 3D Play/Step, placed/total, fill, mass, Optimize again.
7. **Export/save:** JSON/Excel/PDF and reusable container configuration.
8. **Interaction:** orbit/zoom, step playback, edit data/re-run, strategy/preset switching.

**Modernized logical flow (PROPOSAL):**
`Startup → Input + provenance → Normalize units/allowances → Canonical Job → Solver adapter → Independent validation + metrics → Canonical Result → 3D / Play-Step / reports → Save/Export`.

The new validator and envelope normalization are additions motivated by practical field experience and source audit; they do not erase original stages.

## B. Original architecture layers and status
| Original element | Decision | Rationale / revised boundary |
|---|---|---|
| GUI Input/3D/Output panels | KEEP | Explicit user interaction concept; tech agnostic |
| Controller with signal/events | ADAPT | Async job state, cancellation, stale results; event mechanism depends on UI stack |
| Data Model Item/Container/Result | KEEP | Canonical, versioned, stable IDs and coordinates |
| AI Engine heuristic / genetic | ADAPT / DEFER genetic | Use external solver first; keep interchangeable strategy adapter; no AI claim without evidence |
| 3D renderer, camera, colors | KEEP | Shared canonical placements; door/origin consistent |
| Animation manager / Play-Step | KEEP as desired feature | Replay placements is not proof of executable loading sequence |
| JSON/Excel/PDF export | KEEP as user-stated capability | PDF may be staged after CSV/XLSX; confirm MVP priority |
| OBJ/GLTF export | DEFER | Useful downstream, not established MVP necessity |
| history.db (SQLite) | DEFER | Original proposal; JSON files sufficient until search/history use case demonstrated |
| config.yaml | ADAPT | Simple user-facing JSON config can suffice; format not architecture |
| PyQt/Tkinter | COMPARE | Original candidates; evaluate PySide6/PyQt vs local web UI; Tkinter may limit advanced 3D |
| layer_builder / EmptySpaces | DOCUMENT PATTERN | A solver strategy, not a mandatory module when using official solver |
| Genetic Algorithm | DEFER | No evidence of better end-to-end quality for pilot instances |
| AI Auto Mode | DEFER | Could be rules-based strategy selector after benchmarking; avoid unnecessary model calls |
| package.py / pallets | DEFER | MVP cartons; add only if actual pallet/group requirement confirmed |
| container_20.py, _40.py, _45.py | ADAPT | Data-driven preset registry, not a separate Python class per container |
| dry/reefer materials, camera, lighting | ADAPT | Viewer concerns; avoid engineering appearance as physical fidelity |
| coordinate_transform | KEEP | Essential for door-side and upstream solver coordinate differences |
| image_mapper, damage_overlay | DEFER | No demonstrated requirement; may imply unsupported damage assessment |
| collision_checker | KEEP as independent validator | Solver internal collision detection alone insufficient |
| metrics.py | KEEP | Distinguish nominal fill, envelope occupancy, payload and validation coverage |

## C. Original folder trees: preserve concept, not exact names
- `core/`: container, item, package, constraints, utils — map to **domain schema + geometry/constraints**, no class-per-container assumption.
- `data/`: `container_presets.json`, `sample_items.json`, `config.yaml` — map to **versioned sourced presets, fixtures, configuration**.
- `engine/`: optimizer, collision checker, layer builder, visualizer — split **solver adapter**, **independent validator**, and **viewer adapter**; avoid duplicating solver internals.
- `ui/`: main window, input form, container view, metrics panel — preserve 3-panel user concept; implementation file layout depends on selected GUI.
- `storage/`: history DB, CSV/Excel exporter, OBJ/GLTF exporter — MVP file persistence first; DB and mesh export optional.
- `3D_MODEL_LAYER/`: geometry, materials, renderer, mapping — consolidate in renderer modules; retain coordinate transform, camera, colors; defer damage overlay.

## D. Original greedy algorithm flow, as reference rather than lock-in
`Load specs → Load items → Sort (volume/weight/size) → Initialize empty spaces → For each item: candidate fit + AABB collision → Place/update spaces or Unplaced → Compute fill/mass/CoG → PackingResult`.

This is a valid **reference heuristic pattern** and a potential baseline benchmark, not evidence that greedy, genetic or a layer builder should be hand-built. `Unplaced` means not found by the selected solver/time budget, **not proven infeasible**. Collision tests alone do not establish support, stacking safety, insertion through door or transit security.

## E. Previously missing UX requirements, now explicit
1. **Play / Step / Pause / Reset** to replay an ordered placement list; distinguish `solver_order`, `suggested_order`, and `validated_loading_order`.
2. **Optimize Again** with visible strategy/objective, budget and seed if applicable; compare alternatives without silently replacing an accepted result.
3. **Change container preset and strategy** without discarding cargo input; any changed assumptions invalidate old results.
4. **Export PDF** as a user-origin desired output; scope gate to decide whether MVP or follow-on.
5. **Save/reuse container configuration** with revision and source; custom dimensions must not be mislabeled official ISO dimensions.
6. **Color per SKU / per layer, tooltip, orbit/zoom**; renderer and exported coordinates must agree.
7. **Background solve progress / cancel** and explicit failed/timeout states; do not freeze GUI.

## F. Acceptance probes added to original 22 fixtures (proposed extensions)
- **U23** Play/Step sequence and labels: playback does not claim door-path verification; each step maps to UID and coordinates.
- **U24** Re-optimize: preserves job input, creates distinct run ID/options, retains previous validated result.
- **U25** GUI responsiveness: cancel/timeout and error handling without stale PASS.
- **U26** Preset change: invalidates previous plan; saves custom preset with provenance.
- **U27** Export parity: JSON/Excel/PDF (if in-scope) match same job hash and placements; PDF status label present.
- **U28** 3D camera/origin/door: axis and orientations consistent in viewer, reports and upstream adapter.
- **U29** GUI technology decision: Windows offline installer and interaction/3D performance measured for finalists.

## G. Decision gates / unknowns
**Confirmed as user-supplied historical design concepts:** all original flows, module names, export types, and UI interactions reproduced above.
**NOT confirmed as final choices:** PyQt vs Tkinter vs web, SQLite history, genetic optimizer, PDF in MVP, GLTF/OBJ in MVP, 3D animation as physically feasible loading instructions.
**Next gate:** user/local agent should classify user-origin ideas into MVP vs post-MVP before SPEC lock. Researcher must not quietly drop them or force all into BUILD.

## H. Additional initial brief
Another user-supplied historical input contains a 12-section project description, including training/planning-time objectives and aspirational thresholds (90% fill, <2s, ΔCz 5%). The user explicitly states it is **reference material only**. Decisions and relevant extracts are in `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md`. File 10 continues to preserve the detailed original workflow/module diagrams; file 11 does not override its source.

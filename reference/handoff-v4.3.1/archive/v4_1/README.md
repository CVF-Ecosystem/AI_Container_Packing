# AI Container Packing — Consolidated Research, Independent Review & DESIGN Delta (v4)

**Updated:** 2026-11-18  
**Source:** v3 ZIP snapshot dated 2026-11-17 (12 files) + subsequent independent review & user agreement.  
**Authority state:** `DESIGN_DIRECTION_ACCEPTED`, **NOT `SPEC_APPROVED`**, **NOT `BUILD_AUTHORIZED`**.

## Start from user intent, then design delta, then source evidence
1. `05_PRODUCT_INTENT_AND_REQUIREMENTS.md` — original operational reason and current phased product proposal.
2. `06_PRACTICAL_PACKING_SPEC.md` — bulging/dimensions, measurement profile, safety boundaries.
3. `10_ORIGINAL_WORKFLOW_RECONCILIATION.md` + `11_INITIAL_BRIEF_SELECTIVE_INTEGRATION.md` — historical ideas, **not binding architecture**.
4. `12_INDEPENDENT_CRITICAL_REVIEW.md` — independent P0/P1/P2 critique, source citations, R34–R46.
5. `13_SPEC_DELTA_DESIGN_DIRECTION.md` — decisions D01–D10 **accepted as design direction**, enforcement matrix, claim contract, stop criteria.
6. `15_CANONICAL_CONTRACT_EXAMPLES_DRAFT.md` — illustrative Job/Run/ValidatedPlan JSON; **not a machine-validated schema**.
7. `02_TECHNICAL_BLUEPRINT.md` — updated thin architecture and solver adaptation.
8. `03_DECISION_AND_ACCEPTANCE.md` — decision rubric, original F01–F22 and added regression references.
9. `07_UX_WORKFLOW_AND_REPORTING.md` — UX, separate states, 3D/educational limits.
10. `14_PILOT_EVALUATION_PROTOCOL.md` — paired manual baseline/target Windows trial protocol.
11. `01_RESEARCH_AUDIT_FINAL.md` — source research snapshot; may predate 2026-11-18 design corrections.
12. `08_CVF_ROADMAP_AND_GATES.md` — seven phases, permissions, G0–G5.
13. `04_LOCAL_AGENT_HANDOFF.md` — bounded evidence probes, **no BUILD work order**.
14. `09_CONVERSATION_TRACEABILITY.md` — origin of user intent vs researcher suggestions vs accepted direction.

## What changed in v4
- Included the **verbatim independent review** as file 12 without rewriting its evidence and caveats.
- Applied agreed P0/P1 direction to `02`, `03`, `04`, `05`, `06`, `07`, `08`, `09`.
- Added `13` decision/constraint matrix, `14` pilot protocol, `15` sample JSON+errors.
- Preserved `01`, `10`, `11` as source/historical context; never rewrite the earlier concept as if originally mandated.
- **Do not treat old file 01 as final architecture authority** where newer decision register supersedes it.

## High-level decision / no-go
- User-centered first: `CAN_ALL_FIT` (required cargo first), `BEST_FEASIBLE_PARTIAL` (policy-allowed optional goods), real carton tolerance, explicit limits.
- Solver: **conditional** official PackingSolver Python candidate; no declaration of production capability before Windows/objective/constraints tests.
- Pilot: one Dry container + rectangular cartons by default; Reefer optimization and verified loading paths are separate future gates.
- Independent validator: mandatory for each accepted candidate. Geometry fit is **not** a safe field loading instruction.
- Measure usefulness on 3–5 paired jobs; allow **Use Native / Defer** outcome rather than build for its own sake.

## Unverified / pending
No empirical benchmark, security SBOM, target Windows installer verification, user-selected pilot container/cargo, final formal schema, carton measurement program or actual loading path proof has been produced. The 2026-11-18 user agreement accepts the **recommendation to refine the dossier**, not a detailed final SPEC or permission to BUILD.


## v4.1 DESIGN clarification — user, 2026-11-18

**Two newly confirmed directions:** (1) AI/agent operation is future-ready **optional** in the architecture, with editable input and shared services; (2) actual **data-driven moving cargo Play/Step is mandatory MVP**, not an unrelated/decorative animation. See new documents:

- `16_OPTIONAL_AI_AGENT_EXTENSION_CONTRACT.md` — bounded advisor/agent-accessible input and operation contracts, permissions, offline fallback and tests.
- `17_DATA_DRIVEN_3D_SIMULATION_CONTRACT.md` — actual cargo-linked motion and replay manifest, route-claim boundary, test cases SIM-01..SIM-12.

These **supersede the former "Play/Step conditional MVP+" wording**, while the prior source research remains intact. No formal SPEC approval or BUILD authorization is implied.

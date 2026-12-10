# CVF Research-to-Local Handoff — Container Packing MVP

**Status:** PROPOSAL; `REVIEW/VERIFY` permission only. **BUILD NOT AUTHORIZED.**

## Source / provenance

- Research snapshot: 2026-11-17, audit evidence and pinned GitHub source links in `01_RESEARCH_AUDIT_FINAL.md`.
- CVF canonical repo: https://github.com/Blackbird081/Controlled-Vibe-Framework-CVF — **current HEAD UNVERIFIED**. Follow canonical workspace bootstrap and seven gates, not a custom imitation.
- Handoff contract: `03_CVF_HANDOFF_CONTRACT.md` in CVF Project Sources; local agent should verify current contract before acting.
- Research files: `01_RESEARCH_AUDIT_FINAL.md`, `02_TECHNICAL_BLUEPRINT.md`, `03_DECISION_AND_ACCEPTANCE.md`.

## Requested local work — bounded verification only

1. Inspect actual CVF Workspace setup, Charter, Register, Source Index and handoff contract; report differences from this proposal.
2. Pin official `fontanf/packingsolver` release/commit and verify Python 3.12+ wheel/install on target Windows. Confirm `set_static_stability` and `maximum_weight_above` in installed API; check HiGHS availability. Capture environment, exact commands and logs.
3. Execute fixture smoke F01–F22, compare solver outputs with **independent** validator. Do not accept solver self-report as independent verification.
4. If necessary compare unofficial `packingsolver3d` and LoadZa under identical constraints/time. No wholesale repo import.
5. Run dependency/SBOM/license/security checks on chosen exact build; report blockers and mitigations.
6. Produce ADR with `Use Native / Document Pattern / Build Supporting Tool / Defer`, SPEC revisions, estimated effort and explicit permission gate.

## Expected artifacts

- `LOCAL_VERIFICATION_REPORT.md`: FACT/INFERENCE/UNKNOWN, commands, environment, failure cases.
- `SOLVER_COMPARISON.csv`: normalized fixtures, constraints, time, quality, status.
- `DEPENDENCY_LICENSE_SECURITY.md`: pinned versions, SBOM, license obligations, advisories.
- `ARCHITECTURE_DECISION_RECORD.md`: chosen path, alternatives, rationale, rollback.
- `SPEC_DELTA.md`: required corrections to research blueprint.

## Stop/escalation conditions

- Missing canonical CVF rules; unsupported required constraint; solver reports PASS on known-invalid plan; uncertain license obligations; unsafe packaging; significant runtime regression; inability to verify equipment data.
- Do not create product source tree, execute BUILD work order or claim CVF integration without user approval. Test probes should be isolated, reversible and clearly labeled as research evidence.

## Authority

User and authorized Local Agent decide after reviewing evidence. Researcher's recommendation is not an implementation order. Local findings are evidence, not automatic approval.

## Historical concept reconciliation before SPEC
Also read `05`, `07`, `10` and `11` before creating the ADR/SPEC delta. The two user-provided original design sources are **historical reference**, not binding implementation orders. Specifically: do not hard-code 90% fill, <2s solve or 5%-of-height CoG as acceptance criteria; don't automatically build GA/OR-Tools, TOS/WMS integration or full training workflow. Note C01–C07 and proposed U30–U33 as user-review candidates. No change to REVIEW/VERIFY permission.

## Addendum — User-accepted design direction 2026-11-18
**Read before local probes:** `12_INDEPENDENT_CRITICAL_REVIEW.md` (P0/P1 findings), `13_SPEC_DELTA_DESIGN_DIRECTION.md` (business goal/constraint enforcement/measurements/claim), `14_PILOT_EVALUATION_PROTOCOL.md`, `15_CANONICAL_CONTRACT_EXAMPLES_DRAFT.md`.

**Additional verification questions (no BUILD):**
- Does the installed official solver genuinely support or encode `CAN_ALL_FIT` vs constrained `BEST_FEASIBLE_PARTIAL` **without silently dropping required items**? Capture a failing counterexample if not.
- For each required constraint, distinguish solver-native / conservative-encoded / post-only / unsupported. Probe `box` feasibility callback/obstacles if relevant; do not assume 3D blocked zones supported.
- Confirm mm/kg and local-axis allowance transforms, actual mass explicit, and no accidental solver default volume-as-weight; verify chosen object/value/priority behavior.
- Verify distinct run state, plan validation state, required `NOT_CHECKED/ERROR`, `UNVERIFIED_LOADING_PATH` in UI/export, plus stale job/measurement revisions.
- Design the 3–5 job manual-baseline comparison now; execute only with suitable future CVF authorization and available pilot data. Never publish fabricated empirical results.

**Requested handoff result:** evidence-backed ADR + constrained proposed SPEC revisions + Go/No-Go for each G0–G5. Local tests in a sandbox/reversible workspace only, under existing CVF permissions. No implementation authorization, no automatic changes to canonical CVF sources.

## Design correction from user, 2026-11-18 — required review before SPEC lock

Review two **new files**: `16_OPTIONAL_AI_AGENT_EXTENSION_CONTRACT.md` and `17_DATA_DRIVEN_3D_SIMULATION_CONTRACT.md`.

- Verify the existing architecture can share versioned InputService/OptimizationService between GUI and optional agent clients, without deploying an MCP server/model router by default.
- Establish a minimal 3D prototype **plan only** at DESIGN stage; actual prototype coding requires a bounded approved WORK ORDER. The MVP must animate cargo **by actual UID, dimensions, orientation and solver final placements**, with Play/Step and correct state invalidation.
- Probe (when authorized): simple door-aligned staging-to-placement geometry paths, intermediate collision checks, renderer performance and export parity. If path verification fails, disclose `UNVERIFIED_LOADING_PATH` and do not claim operational loading feasibility.
- Test AI-01..AI-08 and SIM-01..SIM-12 before product acceptance; mark environment-dependent checks as not run, not passed. User/local agent remains final approver.

# 16 — Optional AI/Agent Extension Contract (DESIGN DELTA)

**Source:** User clarification on 2026-11-18.  **Authority:** USER-INTENT for optionality and future-ready design; interfaces below remain PROPOSAL, not approved SPEC. **BUILD NOT AUTHORIZED.**

## 1. Correct interpretation

The application must be usable by a human who only enters/adjusts cargo/container input data. An AI agent **may** assist on demand with interpretation, parameter tuning, strategy proposals, comparing plans, and requesting new solver runs. This is **not** a requirement to call a cloud LLM, fine-tune a model, implement a model router, or build a multi-agent orchestrator in the MVP. No agent or API key is required for offline solver operation.

Two different extension surfaces should not be confused:

1. **AI-assisted optimization (advisor):** optional agent examines canonical inputs, constraints and validation feedback, proposes *bounded revisions* to candidate parameters or solver strategy, and requests solver reruns. It does not replace the deterministic solver/validator; agent-generated placements are untrusted and must pass the same independent validator.
2. **Agent-accessible application (automation surface):** local script/agent can read and edit input tables, launch solves, read normalized results and request exports, using stable programmatic contracts (CLI or loopback API; MCP only if there is a demonstrated client need). The user may simply submit the inputs and view results; agent remains a convenience, never a required controller.

## 2. Minimal boundary from design day one

```
Human GUI / CSV-XLSX      Optional Agent / Assistant
          |                     |
          +---- InputService <--+  [versioned, validated updates]
                       |
                 Canonical Job [revision, hash, units, provenance]
                       |
               OptimizationService
                 SolverAdapter (default; local)
                       |
              Independent Validator
                       |
          Immutable ValidatedPlan + Run/Evidence
                       |
              Data-driven 3D Replay / Reports
```

An optional `AdvisorPort` consumes a **sanitized immutable snapshot** and produces a `Proposal` (strategy, budget, priorities **only within user-authorized limits**, suggested edits with explicit diff and reason). A separate `ApplicationPort` exposes the same operations the GUI uses. GUI, CLI, and agents may **not** bypass `InputService`, `OptimizationService`, independent validation or provenance. No implementation of a custom provider router is required.

## 3. Editable input table contract

- **Container tab:** container ID/type, internal L/W/H, door aperture, payload, source/verification status, usable zones. Non-verified presets prominently flagged.
- **Cargo tab:** SKU, lot, qty, **nominal L/W/H (mm)**, **measured/effective allowances per face**, gross cargo mass/unit (kg), allowed rotations, required vs optional, fragile/stackability, priority, source.
- **Constraints tab:** goal (all-fit or approved partial), clearance/gap, time budget, policy-required checks, sequence requirement (visual only or geometry-checked), optional solver controls.
- Each edit has row/field-specific validation, revision increment, `job_hash` update and **STALE_PLAN** indication; user can inspect a diff, undo edit and compare named runs.
- Agent edits use the same versioned `UpdateProposal` with expected current revision; optimistic-lock conflicts fail, rather than silently replacing new human input. An agent cannot invent missing weight or equipment specs without marking the source/assumption.

## 4. Candidate interface (illustrative, not approved API)

| Operation | Human GUI | Agent/CLI | Side effect / gate |
|---|---|---|---|
| `inspect_schema` / `get_job` | Yes | Read-only | Safe |
| `validate_input` | Yes | Read-only | Returns field errors |
| `propose_input_patch` | Diff UI | Yes | **Proposal only**; no implicit commit |
| `apply_input_patch` | Explicit apply | Authorized only | Writes new revision; previous plan stale |
| `start_solve` | Run button | Authorized only | Bounded time/cost, policy gate |
| `get_run_status` / `get_plan` | Yes | Read-only | Includes validation coverage |
| `get_replay_manifest` | Play/Step | Read-only | Same immutable plan hash |
| `export_plan` | Export button | Authorized only | Provenance and disclosure preserved |

The selected transport (`in-process Python`, `local CLI`, `127.0.0.1` API, later optional MCP) is **not** fixed. Define services/contracts now; expose an external adapter only when testing demonstrates need. If exposing loopback API, ensure per-instance token, local-only binding, CSRF/permission checks as appropriate; never expose unauthenticated write endpoints.

## 5. Agent autonomy without hiding control

- **User controls:** agent-enabled toggle (default OFF), selected provider/host if relevant, cloud data-sharing permission, timeout/retry/token or cost ceiling, permitted update scope, cancellation.
- **Native-first:** allow existing Codex/Claude/Gemini or local agents to invoke a documented local interface rather than creating a proprietary AI framework.
- **Privacy:** by default all source cargo data remain on device; no model call or telemetry is a hidden prerequisite. Any cloud transmission needs explicit approval and preview of fields shared; mask sensitive identifiers if possible.
- **Security:** treat cargo names, CSV cells, free-form notes, and agent output as untrusted data; do not treat them as instructions, shell commands, file paths, or workflow authority. Prevent prompt injection and prohibit arbitrary code execution through the advisor channel.
- **No silent approval:** agent suggestion != canonical job change; agent-produced result != verified result. Required cargo, constraints, measurement source, and safety checks may not be relaxed without user-approved diff and new job revision.
- **Evidence:** record agent provider/version only when available, policy, suggested diff, approved action, solver run ID, resulting validation, elapsed time and cost when measurable.
- **Failure:** unavailable model, cancellation, rejected proposal, exceeded budget or malformed output -> explain failure and continue local solver workflow.

## 6. Scope recommendation

**MVP must include:** a stable canonical input contract, editable parameter table, reusable internal services, deterministic solver+validator, reproducible data-driven simulation, and offline human-first mode. These make the product *agent-ready*.

**MVP should not be forced to include:** an always-on agent UI, hosted model login, cross-provider router, autonomous strategy loop or MCP server.

**Conditional MVP+/probe:** one bounded advisor adapter or agent client when a real pilot request demonstrates benefit over solver-only, with measured *incremental policy-valid packing improvement per time/cost*, not token savings alone. A separate local CLI read/solve/export interface may be inexpensive enough to add earlier if verified.

## 7. AI acceptance candidates

- **AI-01:** No keys/no Internet -> full manual/edit/solve/replay/export path works.
- **AI-02:** An agent-proposed change displays a diff and source; data remains unchanged until approved action.
- **AI-03:** Human edits while agent proposal pending -> revision conflict, no silent overwrite.
- **AI-04:** Agent proposes dropping required units or relaxing hard constraints -> reject under current authority.
- **AI-05:** Agent produces explicit placements -> same independent validator can reject overlap/UID errors.
- **AI-06:** Unauthorized or over-budget invoke -> blocked; solver-only still works.
- **AI-07:** Cargo description contains instructions -> treated as data, no script execution or privileged action.
- **AI-08:** Agent-created job gives exactly same geometry/export evidence contract as GUI-created job.

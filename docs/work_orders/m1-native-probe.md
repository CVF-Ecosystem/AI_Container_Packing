# M1 native solver probe packet

Status: READY

This is a proposed bounded VERIFY action. READY is a machine-readable packet state, not an independent approval or an activation receipt. Execution requires the current project authority, verified activation, pre-dispatch controls and independent review. It does not authorize product BUILD, a GUI, publication, live data, APIs, network or package installation. The operator separately authorized the wheel acquisition in `docs/work_orders/m1-wheel-acquisition.md`; this probe requires its independently reviewed successful result and its own action-bound admission. If the dependency is missing or unattributable, record NOT_RUN and stop; do not fetch or install in this action.

## Finite probe and deliverables

Use only `reference/handoff-v4.3.1/examples/job_stacked_positive.json` as the synthetic input: five required cartons in two lots, 54 kg. The matching hand-authored Plan is a witness only, not a native solver result. Check SHA-256 against the criteria before use and preserve the input unchanged. The source handoff describes the official `fontanf/packingsolver` candidate, not the similarly named wrapper. An available compatible version is acceptable only when its actual version, local origin/provenance, native binary hash and environment are recorded; version 0.1.1373 is a lead, not proof of this installation's identity.

If prerequisites are admitted and available, use an isolated local script at `probes/m1_native_probe.py` and write only `evidence/m1-native-probe/native-output.json`, `evidence/m1-native-probe/normalized-candidate.json`, `evidence/m1-native-probe/probe-log.txt`, and `docs/reviews/m1-native-probe.md`. These paths are prospective; no file is yet evidence. Keep the probe non-product and preserve the raw output, invoked options, errors, timings and final candidate. Up to three native attempts in total, each with a hard 15-second native budget and an outer process deadline, fit within the 90-minute overall budget. Do not retry indefinitely, change the fixture, silently weaken required constraints or interpret failure to find a candidate as proof of infeasibility.

Use an independent check derived from the declared Job and final normalized candidate, not a solver feasibility flag. Report required UID/lot accounting and GOAL01, geometry including BODY versus reserve and world gaps, payload, S01 and S02 separately; record check coverage and assumptions. The bundled reference checker is finite and not a product validator: use it only where its input and capability genuinely fit and identify anything unverified. Capture the native output before and after repair if exposed; otherwise mark that capability NOT_RUN and do not invent internal counts. Do not equate a successful import, hand-authored witness or synthetic layout with a supported native stack profile.

Report P01–P03 separately as PASS, FAIL, NOT_RUN or NOT_APPLICABLE with commands, platform, exact artifact identity and hash, input/output hashes, limits and observed logs. A failed native attempt can answer the probe question but is not a PASS for P02/P03. Do not claim a whole M1, Windows product acceptance, collision-free loading, real carton strength, field pilot or governance behavior from this probe. Ask the independent reviewer to assess the source criteria and result before any successor action.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: EXACT_PATHS_WITH_NO_FORESEEABLE_SPLIT
foreseeableFileSplitDisposition: NOT_REQUIRED_UNDER_SIZE_BUDGET

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | probes/m1_native_probe.py; evidence/m1-native-probe/native-output.json; evidence/m1-native-probe/normalized-candidate.json; evidence/m1-native-probe/probe-log.txt; docs/reviews/m1-native-probe.md | EXACT_PATHS | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/m1-native-probe-criteria.md",
    "heading": "## Native solver probe criteria",
    "sha256": "0ec091a4cc15e2f5ac17d91c3584318c2b0b96e019f049b7812ba6f7283d414f"
  },
  "milestone": {
    "id": "M1_NATIVE_PROBE",
    "consumer": "Local project owner and development team",
    "outcome": "Determine whether the selected official native solver can produce a verifiable candidate for the five-carton Windows synthetic case",
    "checkpoint": {
      "trigger": "Probe result, or a bounded environment blocker, is returned",
      "owner": "independent Local reviewer",
      "decision": "Review evidence and decide whether to continue, investigate a specific blocker, or separately admit dependency acquisition"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "VERIFY",
    "selected": [
      "P01",
      "P02",
      "P03"
    ],
    "owner": "Local native solver probe worker",
    "output": "docs/reviews/m1-native-probe.md",
    "budgetMinutes": 90,
    "stop": "Stop on missing or unidentifiable native artifact, missing Windows/Python compatibility, unadmitted install/network, unsafe input, 90 minutes elapsed, or three native attempts; preserve failure and NOT_RUN evidence",
    "next": "Independent review of observed results; review the separate acquisition result or admit a successor action if needed",
    "question": "On this Windows machine, can the attributable official native solver search the fixed five-carton Job and produce a final candidate that independent checks can substantiate?",
    "sourceBoundary": "Read the pinned project-local handoff Job, contracts and reference checker, the Windows local Python environment and attributable local solver files; write only the isolated probe and evidence paths declared by this packet. No network, installation, service, secret, publication or changes to the reference package."
  },
  "rows": [
    {
      "id": "P01",
      "state": "UNKNOWN",
      "gap": "Local Windows and solver artifact identity not yet established for this action",
      "owner": "Local native solver probe worker",
      "destination": "docs/reviews/m1-native-probe.md",
      "evidence": []
    },
    {
      "id": "P02",
      "state": "UNKNOWN",
      "gap": "No native run of the five-carton Job established for this action",
      "owner": "Local native solver probe worker",
      "destination": "docs/reviews/m1-native-probe.md",
      "evidence": []
    },
    {
      "id": "P03",
      "state": "UNKNOWN",
      "gap": "No independently checked final solver output established for this action",
      "owner": "Local native solver probe worker",
      "destination": "docs/reviews/m1-native-probe.md",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Conditional native probe and independent review are pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "M1 end-to-end application, replay and field evidence remain unfinished",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

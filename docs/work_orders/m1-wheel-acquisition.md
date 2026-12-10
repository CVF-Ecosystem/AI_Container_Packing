# M1 wheel acquisition packet

Status: READY

The operator authorized download, hash, project-local installation and the native probe. This packet limits that authorization to wheel acquisition and installation. READY is a proposed machine state, not evidence of review or admission; the reviewer must assess its exact bytes and action-bound activation before execution. Native solver execution remains the separately bound `docs/work_orders/m1-native-probe.md` action.

## Explicit effects and limits

- Retrieve public JSON metadata for `packingsolver==0.1.1373` from `https://pypi.org/pypi/packingsolver/0.1.1373/json`; select one CPython 3.13, Windows x64 compatible official wheel. Follow its artifact URL only to `files.pythonhosted.org`; reject other origins or unexpected redirects. Do not supply secrets, credentials or business data.
- Save the one selected wheel under `.cvf/runtime/m1-native/wheelhouse/`; capture exact public URL, filename, metadata SHA-256, actual byte count and actual SHA-256 in `evidence/m1-native-probe/acquisition.json`. Check exact metadata hash and compatibility before installation. This establishes consistency with that metadata, not independent provenance or solver correctness.
- Create `.cvf/runtime/m1-native/venv/` using locally present Python 3.13 x64; install that exact local wheel with pip isolation, `--no-index`, `--no-deps`, and cache disabled. No system-wide install, dependency resolution, package substitution or network during installation. Redirect temporary files to `.cvf/runtime/m1-native/tmp/`; disable global pip configuration and version checks. Do not delete or overwrite an unrelated pre-existing environment; stop and report a conflict.
- Record Python, pip, package/version, filename, local binary path and SHA-256, commands, process exit codes, elapsed time, and success/failure in the evidence file. Read installed metadata to identify native binary; no native solver search is authorized by this packet. If dependencies or binary identity are missing, record the limitation and stop, without silently fetching more.
- Stop on unexpected source, missing/ambiguous wheel, incompatibility, mismatch, failure, new dependency or 30-minute total budget. Do not modify the sealed reference handoff, commit the wheel or virtual environment, publish, create a service, touch a provider API or use live data. A failed attempt remains evidence; do not rerun beyond the budget or claim a solver pass.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | .cvf/runtime/m1-native/wheelhouse/; .cvf/runtime/m1-native/venv/; .cvf/runtime/m1-native/tmp/; evidence/m1-native-probe/acquisition.json | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/m1-dependency-acquisition-criteria.md",
    "heading": "## Dependency acquisition criteria",
    "sha256": "909ed9529d8f23e6d94fc4428059cdd0c880e59b574d0b776cee70e410284b63"
  },
  "milestone": {
    "id": "M1_DEPENDENCY",
    "consumer": "Local native solver probe worker",
    "outcome": "Provide one identified official Windows wheel and isolated install for a separately admitted synthetic solver probe",
    "checkpoint": {
      "trigger": "Acquisition and installation evidence or bounded blocker returned",
      "owner": "independent Local reviewer",
      "decision": "Review exact wheel and environment evidence and decide whether the separate native probe may proceed"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "VERIFY",
    "selected": [
      "A01",
      "A02"
    ],
    "owner": "Local acquisition worker",
    "output": "evidence/m1-native-probe/acquisition.json",
    "budgetMinutes": 30,
    "stop": "Stop on incompatible or ambiguous wheel, untrusted endpoint, hash mismatch, failed install, unapproved extra dependency, or 30-minute budget; record observed blocker without fallback",
    "next": "Independent review of acquisition evidence and separate admission of native probe",
    "question": "Can the specified official wheel be identified, integrity-checked and installed without extra dependencies in the isolated project environment?",
    "sourceBoundary": "Read only public PyPI 0.1.1373 JSON metadata and the selected wheel from files.pythonhosted.org; write wheelhouse, virtual environment, local temporary files and acquisition evidence only to the declared project-local paths; no credential, provider API, live business data, system-wide installation or solver execution."
  },
  "rows": [
    {
      "id": "A01",
      "state": "UNKNOWN",
      "gap": "Wheel and metadata not yet downloaded or compared",
      "owner": "Local acquisition worker",
      "destination": "evidence/m1-native-probe/acquisition.json",
      "evidence": []
    },
    {
      "id": "A02",
      "state": "UNKNOWN",
      "gap": "Isolated install and native module identity not yet observed",
      "owner": "Local acquisition worker",
      "destination": "evidence/m1-native-probe/acquisition.json",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "Acquisition and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "Native probe and product outcomes remain unproved",
    "acceptance": [],
    "owner": "Local project owner"
  }
}
```

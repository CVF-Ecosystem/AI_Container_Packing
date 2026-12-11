# Desktop D6 internal Windows release candidate

Status: READY
dispatchKind: INITIAL

Owner-authorized D6 follows installed acceptance of D2–D4 and separately reviewed D5 B01–B06. Intake and design bound this action to local Windows x64 release-candidate verification. The [specification](../specs/desktop-d6-criteria.md) defines all six criteria. The initial action selects R01–R05; R06 stays with the independent Local reviewer and project orchestrator. Review the exact packet and pass trusted pre-dispatch before BUILD. The independent reviewer owns exact admission and final review. The Local commit steward owns checked local delivery.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations.

Build version `1.0.0-rc.1` as a separate per-user payload using the established offline runtime and stable Start shortcut. Include the one-page Vietnamese guide, app version details, bounded local redacted diagnostics, and package identity evidence. Use synthetic local data for installed D5 upgrade, isolated-library end-to-end, transfer, and backup recovery. Preserve earlier editions, library structure and data. Use the exact independently accepted D5 installer hash from the specification for upgrade. Own a finite replay kit and direct evidence of what was run. This action excludes network and provider calls, credentials, new dependencies, public release, onward distribution, deployment, and field or physical safety claims.

The candidate review may proceed with R06 marked open. Internal release readiness requires evidence from two distinct qualifying Windows x64 installations, including a clean standard-account environment with no development tools and disconnected network, and all blocking issues resolved. R06 evidence belongs under `docs/reviews/desktop-d6/second-host/`. Retain D5 B07 and D1 environmental checks under their existing ownership and evidence. Stop affected work on library loss, wrong app or version, incorrect required-carton display, unsafe handling or a change of authority. Apply the existing repair convergence admission after a failed repair.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d6-criteria.md",
    "heading": "## Desktop D6 acceptance criteria",
    "sha256": "35590a4c59cae32dee30ce26af4ea2648497d1bf8858412363e35fbdc1eccadb"
  },
  "milestone": {
    "id": "DESKTOP_D6",
    "consumer": "Windows container planning user",
    "outcome": "Install and use a versioned internal Windows candidate with preserved library, offline recovery and local support",
    "checkpoint": {
      "trigger": "Return of exact candidate and installed workflow evidence",
      "owner": "Independent Local reviewer",
      "decision": "Review R01-R06 and retain two-installation check where not observed"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "R01",
      "R02",
      "R03",
      "R04",
      "R05"
    ],
    "owner": "Local implementation workers",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; desktop/d6/; packaging/; scripts/package_windows_desktop.py; release/desktop-d6/; docs/reviews/desktop-d6/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations",
    "budgetMinutes": 420,
    "stop": "Stop affected work on library loss, wrong app or version, incorrect required-carton display, unsafe handling or change of authority",
    "next": "Run trusted worker-return checks and independent review with separate two-installation evidence and owned remainder"
  },
  "rows": [
    {
      "id": "R01",
      "state": "NOT_STARTED",
      "gap": "Exact candidate package version, hashes and stable shortcut target unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": []
    },
    {
      "id": "R02",
      "state": "NOT_STARTED",
      "gap": "Upgrade from exact accepted D5 and independent persistence readback unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": []
    },
    {
      "id": "R03",
      "state": "NOT_STARTED",
      "gap": "Installed synthetic fresh-library workflow, required-carton oracle and workbook unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": []
    },
    {
      "id": "R04",
      "state": "NOT_STARTED",
      "gap": "Installed transfer, backup, isolated restoration and refusal or retry unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": []
    },
    {
      "id": "R05",
      "state": "NOT_STARTED",
      "gap": "Packaged guide and bounded local version and diagnostic workflows unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": []
    },
    {
      "id": "R06",
      "state": "NOT_STARTED",
      "gap": "Independent evidence across two Windows x64 installations, including clean disconnected standard-account host, unavailable",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d6/second-host/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D6 local candidate and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "D6 two-installation release readiness, D5 B07, D1 environment and M3 remain open",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

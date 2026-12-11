# Desktop D5 lot transfer and library recovery

Status: READY
dispatchKind: INITIAL

Owner authorizes the D5 roadmap successor on the independently accepted D4 Windows library. D5 inherits D4 capabilities and enters at specification and exact work order after intake and design. Independent admission and trusted pre-dispatch precede BUILD. The [specification](../specs/desktop-d5-criteria.md) binds B01–B07. The initial local action selects B01–B06. B07 is retained for the independent reviewer and project orchestrator to run on a qualifying clean, offline receiver environment using the exact installer and portable synthetic verification materials prepared in this action. The reviewer owns exact admission and final review. The Local commit steward owns checked local delivery.

Mutation surface: desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations.

The installed D5 artifact is a separate versioned payload in the current per-user installation. Retarget the authorized stable shortcut and preserve previous editions and D1 deliveries. Use existing solver, validator, SQLite library and workbook writer. Exercise the installed D5 UI, upgrade, valid and invalid file handling, collision and retry, interrupted backup and recovery, and previous library preservation with synthetic inputs. Preserve the schema. Keep backup recovery additive and conflict-refusing. Record exact artifact and developer-owned results. Use local disk only. No network, provider or API credential use, new dependencies, external deployment, public release, D6 or field and physical safety claims.

An internal candidate may be independently reviewed with an explicit receiver-environment gap. D5 milestone acceptance requires B01–B07 and verified closure of applicable checks. For each outstanding item, record the observation, owner, evidence destination, and next condition. Stop affected work on data loss, incorrect run provenance, unsafe file handling, new external effects or scope change. After a failed repair, apply existing repair convergence admission before dependent repair.

## Gate-To-Role Closeability Contract

closeabilityContractVersion: cvf.gate-role-closeability@1.0.0
closeabilityDisposition: CLOSEABLE
returnTimeRecheck: REQUIRED_BEFORE_REPAIR
implementationTopologyPolicy: BOUNDED_PATH_FAMILIES
foreseeableFileSplitDisposition: COVERED_BY_BOUNDED_PATH_FAMILY

| gateId | mustPassBy | repairOwner | repairPhase | mutationSurface | topology | commitOwner | commitPhase | dependsOn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| authorization_review | PRE_DISPATCH | Local reviewer | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | DISPATCH_COMMIT | NONE |
| pre_dispatch_gate | PRE_DISPATCH | Local worker | PRE_DISPATCH | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | DISPATCH_COMMIT | authorization_review |
| dispatch_continuity | IMPLEMENTATION | session-sync-steward | IMPLEMENTATION | CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md material-SHA marker | EXACT_PATHS | session-sync-steward | DISPATCH_CONTINUITY_COMMIT | pre_dispatch_gate |
| focused_checker_tests | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | dispatch_continuity |
| adif_integrity | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | focused_checker_tests |
| pre_implementation_autorun | IMPLEMENTATION | Local worker | IMPLEMENTATION | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | adif_integrity |
| worker_return_fast | WORKER_RETURN | Local worker | WORKER_RETURN | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | pre_implementation_autorun |
| reviewer_fast | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | worker_return_fast |
| pre_commit | PRE_MATERIAL_COMMIT | Local worker | PRE_MATERIAL_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | reviewer_fast |
| terminal_completion_review | REVIEW | Local reviewer | REVIEW | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local reviewer | MATERIAL_COMMIT | pre_commit |
| continuity | CONTINUITY_COMMIT | session-sync-steward | CONTINUITY_COMMIT | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | session-sync-steward | CONTINUITY_COMMIT | terminal_completion_review |
| committed_range_closure | POST_MATERIAL_CLOSURE | Local worker | POST_MATERIAL_CLOSURE | desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations | BOUNDED_PATH_FAMILY | Local worker | MATERIAL_COMMIT | continuity |

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d5-criteria.md",
    "heading": "## Desktop D5 acceptance criteria",
    "sha256": "27ab1749863fa8afc251c3105898023d2f150f00e7a11937d7ee9f8081535269"
  },
  "milestone": {
    "id": "DESKTOP_D5",
    "consumer": "Windows container planning user",
    "outcome": "Hand off complete saved lots and safely recover the local library",
    "checkpoint": {
      "trigger": "Packaged D5 and recovery evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review B01–B07, record product readiness and own any receiver gap"
    }
  },
  "phase": "DISPATCH",
  "action": {
    "kind": "IMPLEMENT",
    "selected": [
      "B01",
      "B02",
      "B03",
      "B04",
      "B05",
      "B06"
    ],
    "owner": "Local implementation workers",
    "output": "desktop/d2/; desktop/d3/; desktop/d4/; desktop/d5/; packaging/; scripts/package_windows_desktop.py; release/desktop-d5/; docs/reviews/desktop-d5/; project governance records; authorized Windows per-user ContainerLabDesktop-D2 library, payload and Container Lab Desktop.lnk; authorized synthetic local file destinations",
    "budgetMinutes": 420,
    "stop": "Stop affected work on data loss, wrong run provenance, unsafe file handling or scope change",
    "next": "Run required checks and independent review, with separate receiver evidence and owned remainder"
  },
  "rows": [
    {
      "id": "B01",
      "state": "NOT_STARTED",
      "gap": "Portable lot and matched historical result/workbook on clean library unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B02",
      "state": "NOT_STARTED",
      "gap": "Repeat and global identity conflict behavior unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B03",
      "state": "NOT_STARTED",
      "gap": "Consistent whole-library backup and atomic additive recovery unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B04",
      "state": "NOT_STARTED",
      "gap": "Invalid, inconsistent and oversized file refusals unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B05",
      "state": "NOT_STARTED",
      "gap": "Backup replacement and restore interrupted recovery unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B06",
      "state": "NOT_STARTED",
      "gap": "Exact D5 installer upgrade, previous editions and installed dialogs unobserved",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    },
    {
      "id": "B07",
      "state": "NOT_STARTED",
      "gap": "Separate clean offline Windows recipient environment and end-to-end result unobserved",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": []
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "PENDING",
    "trancheSummary": "D5 local candidate and independent review pending",
    "trancheEvidence": [],
    "product": "PENDING",
    "productSummary": "D1 environment, all D5 criteria including separate Windows receiver, D6 and M3 remain open",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

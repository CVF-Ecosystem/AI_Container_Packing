# D3 closure evidence map

Status: REVIEW_EVIDENCE_READY

The installed candidate reviewed on Windows x64 26H2 build 26300.10248 is bound to installer SHA-256 `1acb6b42e90dccd7738250361045931409a9da2091ed985875877dcc4a3e9ef7`. The review credited keyboard and window observations to the producer test. The independent reviewer verified the installed files, source inputs, stored results and upgrade preservation. [Independent decision](independent-review.md) · [Exact package check](independent-package.json)

| Criterion | Observed outcome |
|---|---|
| C01 | Two Excel rows were pasted and edited with F2 and Enter. Restart reopened the same rows with four and three units, including one required row and one optional row. [Measured window and workflow](window-acceptance.json) · [Independent package and database check](independent-package.json) |
| C02 | A real CSV solved 5/5 at 37 kg. A real XLSX solved 100/100 at 100 kg. The independent check matched the stored Job and all 100 unique placements. [Stored CSV run](worker-saved-run.json) · [Measured window and workflow](window-acceptance.json) · [Independent package and database check](independent-package.json) |
| C03 | Bad middle rows identified spreadsheet row 3, column C and the correction. Invalid inline quantity prevented both a new draft revision and a solver run. [Measured window and workflow](window-acceptance.json) · [Independent package and database check](independent-package.json) |
| C04 | Preset, payload and solve remained visible and operable in the 1366 × 768 test window at 120 DPI. Advanced settings were accessible, with saved nonzero bulge and lateral reserve verified independently. [Measured window and workflow](window-acceptance.json) · [Independent package and database check](independent-package.json) |
| C05 | SQLite remained at version 1. The upgrade kept 13 existing lots, 22 input versions and 11 run records byte-identical in the record comparison. The D2 shortcut, installed executable and installer and D1 delivery artifacts retained their hashes. A separate D2 build from final source succeeded. [Before upgrade](upgrade-before.json) · [After upgrade](upgrade-after.json) · [D2 rebuild](independent-d2-rebuild.json) |
| C06 | The independent reviewer verified the exact installed payload, source hashes, Windows test record, stored results and upgrade preservation, then accepted C01–C06 for the tested environment. [Independent package and database check](independent-package.json) · [Measured window and workflow](window-acceptance.json) · [Worker return checks](gates/worker-return.json) |

D1 standard-account and isolated-network checks, other-host testing, D4–D6, field use and business acceptance remain open. The orchestrator owns the D3 closure decision.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d3-criteria.md",
    "heading": "## Desktop D3 acceptance criteria",
    "sha256": "c66ec9721e7dde870dc12e767e8849df8654c3d5685bc6954d76c085d6964dc4"
  },
  "milestone": {
    "id": "DESKTOP_D3",
    "consumer": "Windows container planning user",
    "outcome": "Editable cargo table and atomic spreadsheet import in upgraded local D2 library",
    "checkpoint": {
      "trigger": "Packaged D3 workflow and upgrade evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review C01–C06 and preservation"
    }
  },
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "C01",
      "C02",
      "C03",
      "C04",
      "C05",
      "C06"
    ],
    "owner": "Local project orchestrator",
    "output": "Evidence mapping for the independently reviewed D3 Windows installer",
    "budgetMinutes": 360,
    "stop": "Preserve the independently reviewed candidate and report unresolved scope or environment checks.",
    "next": "Run applicable closure checks and record the disposition in the active project records."
  },
  "rows": [
    {
      "id": "C01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/window-acceptance.json",
          "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-package.json",
          "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
        }
      ]
    },
    {
      "id": "C02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/worker-saved-run.json",
          "sha256": "3135115f2196c819178d8909a5d86a370f6febb587e977918b8d2692dc503c22"
        },
        {
          "path": "docs/reviews/desktop-d3/window-acceptance.json",
          "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-package.json",
          "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
        }
      ]
    },
    {
      "id": "C03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/window-acceptance.json",
          "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-package.json",
          "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
        }
      ]
    },
    {
      "id": "C04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/window-acceptance.json",
          "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-package.json",
          "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
        }
      ]
    },
    {
      "id": "C05",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/upgrade-before.json",
          "sha256": "524732e3fd5ad53b0de9a9705d4195e23abb4888a138ae10592897c0b6566b12"
        },
        {
          "path": "docs/reviews/desktop-d3/upgrade-after.json",
          "sha256": "3f8c0149e1144716d3b67ae96aeb50bd3cf922324b98d0a02bf8bbd6386dba9e"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-d2-rebuild.json",
          "sha256": "0ea37bced39d4c29326043f14b0bda138170276388adedcb6091bfe842dbd456"
        }
      ]
    },
    {
      "id": "C06",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d3/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d3/independent-review.md",
          "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
        },
        {
          "path": "docs/reviews/desktop-d3/independent-package.json",
          "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
        },
        {
          "path": "docs/reviews/desktop-d3/window-acceptance.json",
          "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
        },
        {
          "path": "docs/reviews/desktop-d3/gates/worker-return.json",
          "sha256": "11e1e5f9e9a1a435c0dba3d3e3e99d87598640ae3e2e58c182cae4623850622e"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "Independent C01–C06 verification completed on the exact installed D3 candidate. The orchestrator owns the formal closure and commit.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/desktop-d3/independent-review.md",
        "sha256": "53e4f5c8cc59d15afb9753b523b712fee627909aa86db8ebab9d6a26bf97007a"
      },
      {
        "path": "docs/reviews/desktop-d3/independent-package.json",
        "sha256": "d138d49e76f4882126079f0660aef9ebd3747c067a4ef4549c5304b7a6671073"
      },
      {
        "path": "docs/reviews/desktop-d3/window-acceptance.json",
        "sha256": "38cdc02a4ef58d258582318a93b23b746f67c78e080d01786e0cbd28c36a8cf8"
      },
      {
        "path": "docs/reviews/desktop-d3/gates/worker-return.json",
        "sha256": "11e1e5f9e9a1a435c0dba3d3e3e99d87598640ae3e2e58c182cae4623850622e"
      }
    ],
    "product": "PENDING",
    "productSummary": "D1 standard-account and isolated-network checks, other-host testing, D4–D6, field use and business acceptance remain open.",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

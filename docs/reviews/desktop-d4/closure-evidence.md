# D4 closure evidence map

Status: REVIEW_EVIDENCE_READY

The final installed D4 package is bound to installer SHA-256 d613965592a4580b991ad288f62a700a792452c716a1d0fde2c58c50cf43572f and payload SHA-256 5028efd7959f7375ac7071eeee7ed078c8f69985208c1874c33a443f641ae6c3. Evidence includes the exact installed runtime, synthetic Windows workflows and the reviewed upgrade. [Independent decision](independent-review.md) · [Final package hashes](build.json)

| Criterion | Review disposition | Evidence |
|---|---|---|
| V01 | The installed window showed 5/5 at 30 kg placed and 970 kg remaining. Independent snapshot calculations matched. | [Window result](normal.json) · [Independent totals](independent-rpc.json) |
| V02 | The installed window showed a 1/3 partial result. An independent 20 kg case placed 2/4 and left zero payload with over 99.9% modeled volume available. One omitted UID had a source-supported reason and the other retained explicit uncertainty. | [Packaged backend results](backend-results.json) · [Independent native cases](independent-rpc.json) · [Installed partial load](lifecycle.json) |
| V03 | The installed UI canceled an active native solve, reaped its process and retained the lot and history. A new solve remained available. | [Installed process and retry](lifecycle.json) · [Visible cancel state](canceled.png) |
| V04 | The installed UI showed a validated native deadline candidate (31/90) and a separate failed result with export disabled. Independent 15-second native fixtures demonstrated a deadline candidate with actual Excel output and a deadline without a candidate. A completed native search without a validation-passing result exposed neither geometry nor export. | [Native deadline and rejection evidence](independent-rpc.json) · [Installed result states](lifecycle.json) |
| V05 | Installed views supported top and door projections, zoom and selection in both directions. An omitted UID remained selectable without geometry. | [Comparison window controls](comparison.json) · [Omitted UID selection](omitted.json) · [Installed diagram with visible limitations](comparison.png) |
| V06 | The window reopened the same lot and compared saved input versions, showing the changed measurement and coordinates. A third run showed a UID on only one side. The backend refused cross-lot and mismatched-version requests. | [Saved run identities](normal.json) · [Comparison of the reopened lot](comparison.json) · [Independent history checks](independent-rpc.json) · [Cross-lot and mismatched-version rejection](backend-results.json) · [One-sided UID in the installed window](added.json) |
| V07 | The two selected sides produced real XLSX reports. Independent parsing matched the UID, run, local input version, dimensions and coordinates against the stored plan. The backend run also checked measured and modeled dimensions on omitted rows. | [Workbook A](compared-a.xlsx) · [Workbook B](compared-b.xlsx) · [Backend spreadsheet readback](backend-results.json) · [Independent UI workbook readback](independent-ui-readback.json) |
| V08 | The exact stable Start shortcut resolved to D4. All 36 prior lots, 58 input versions and 18 runs remained identical after installing and first opening D4. SQLite stayed at schema 1 and prior releases and payloads were preserved. | [Exact package and preserved installed files](independent-package.json) · [Immediately after install](upgrade-installed.json) · [After first open](upgrade-opened.json) · [Before final installer](upgrade-before-final-installer.json) |

Independent V01–V08 verification completed on the final installed D4 candidate. The orchestrator owns formal closure and local commit.

The compact comparison list shows raw True/False for placement flags. The side tables and selected item use Vietnamese labels.

D1 standard-account and isolated-network checks, other-host testing, D5–D6, M3 field use, business acceptance and physical loading safety claims remain open.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d4-criteria.md",
    "heading": "## Desktop D4 acceptance criteria",
    "sha256": "7228f8461a9ac66ef4d266a79f927e3b616647b4e12f8ea6deea63a7c3a64148"
  },
  "milestone": {
    "id": "DESKTOP_D4",
    "consumer": "Windows container planning user",
    "outcome": "Inspect a validated packing result and compare two saved runs of one lot",
    "checkpoint": {
      "trigger": "Packaged D4 workflow and upgrade evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review V01–V08 and record accepted scope and owned gaps"
    }
  },
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "V01",
      "V02",
      "V03",
      "V04",
      "V05",
      "V06",
      "V07",
      "V08"
    ],
    "owner": "Local project orchestrator",
    "output": "Evidence mapping for the independently reviewed D4 Windows installer",
    "budgetMinutes": 420,
    "stop": "Preserve the final candidate and record each unresolved D4 criterion, environment check and owner.",
    "next": "The orchestrator records the scoped disposition after the applicable final checks."
  },
  "rows": [
    {
      "id": "V01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/normal.json",
          "sha256": "ae39a0ecc621a9dcc819a3a58f2a607887487422c60ac786c3947e2e73a7c087"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-rpc.json",
          "sha256": "f64eb39189206299b2bddc28a41e801748e460b29b93ac0424d86a981b957442"
        }
      ]
    },
    {
      "id": "V02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/backend-results.json",
          "sha256": "42a325e9a9667d66c672c700c686e5856804e1f3b9eae057926be435ebdd4a05"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-rpc.json",
          "sha256": "f64eb39189206299b2bddc28a41e801748e460b29b93ac0424d86a981b957442"
        },
        {
          "path": "docs/reviews/desktop-d4/lifecycle.json",
          "sha256": "3f5c9c159b9b8d6e4ac60ecc39a2107e62494045593fd44da378299d4122f23d"
        }
      ]
    },
    {
      "id": "V03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/lifecycle.json",
          "sha256": "3f5c9c159b9b8d6e4ac60ecc39a2107e62494045593fd44da378299d4122f23d"
        },
        {
          "path": "docs/reviews/desktop-d4/canceled.png",
          "sha256": "d9b83ee64fb35c5ca3c3c1099f23c5ca49cf89867314e6cf2f48afe874425422"
        }
      ]
    },
    {
      "id": "V04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-rpc.json",
          "sha256": "f64eb39189206299b2bddc28a41e801748e460b29b93ac0424d86a981b957442"
        },
        {
          "path": "docs/reviews/desktop-d4/lifecycle.json",
          "sha256": "3f5c9c159b9b8d6e4ac60ecc39a2107e62494045593fd44da378299d4122f23d"
        }
      ]
    },
    {
      "id": "V05",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/comparison.json",
          "sha256": "4f9ba5084a2dcbcbceef40ff18249449773d8af74ccb1483507397bb700078a2"
        },
        {
          "path": "docs/reviews/desktop-d4/omitted.json",
          "sha256": "b2262c403ea9091e1573526382836a1e928b0b64a2ab7dbff3e78aa9d7d068f5"
        },
        {
          "path": "docs/reviews/desktop-d4/comparison.png",
          "sha256": "1d6b6d8af84b5d4c38570781099928f029096f6af4309154da7cf622daff4378"
        }
      ]
    },
    {
      "id": "V06",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/normal.json",
          "sha256": "ae39a0ecc621a9dcc819a3a58f2a607887487422c60ac786c3947e2e73a7c087"
        },
        {
          "path": "docs/reviews/desktop-d4/comparison.json",
          "sha256": "4f9ba5084a2dcbcbceef40ff18249449773d8af74ccb1483507397bb700078a2"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-rpc.json",
          "sha256": "f64eb39189206299b2bddc28a41e801748e460b29b93ac0424d86a981b957442"
        },
        {
          "path": "docs/reviews/desktop-d4/backend-results.json",
          "sha256": "42a325e9a9667d66c672c700c686e5856804e1f3b9eae057926be435ebdd4a05"
        },
        {
          "path": "docs/reviews/desktop-d4/added.json",
          "sha256": "11793387b0955b9ad14d9e3b61d441e4e8991f81eb18c5fcc2733b7ef03adb5f"
        }
      ]
    },
    {
      "id": "V07",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/compared-a.xlsx",
          "sha256": "4baa9347e06cee94a7caf448f2e646b1ceab99b2b675522ab69701a5df344eac"
        },
        {
          "path": "docs/reviews/desktop-d4/compared-b.xlsx",
          "sha256": "e66560bb03567932bc805a4ff3f618f816c90945bf8a9aa07b248512b5ddbc2a"
        },
        {
          "path": "docs/reviews/desktop-d4/backend-results.json",
          "sha256": "42a325e9a9667d66c672c700c686e5856804e1f3b9eae057926be435ebdd4a05"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-ui-readback.json",
          "sha256": "9e0fdc6fd52d6a4077c6eb72111040b451841572ed1d4ef4f90ac527f78eabe7"
        }
      ]
    },
    {
      "id": "V08",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d4/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d4/independent-review.md",
          "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
        },
        {
          "path": "docs/reviews/desktop-d4/independent-package.json",
          "sha256": "71a1b9a0431e0ba4666bc7a02bd52e5a8f4535801055dc19690c1c03438a1c87"
        },
        {
          "path": "docs/reviews/desktop-d4/upgrade-installed.json",
          "sha256": "341215d597ec5eb3ea57406d788dbff88c519e65d36feb045fd05606f5667d51"
        },
        {
          "path": "docs/reviews/desktop-d4/upgrade-opened.json",
          "sha256": "341215d597ec5eb3ea57406d788dbff88c519e65d36feb045fd05606f5667d51"
        },
        {
          "path": "docs/reviews/desktop-d4/upgrade-before-final-installer.json",
          "sha256": "85aca9bd250a23096c81ab386c80e525fb791df734aea4e6cfe3ebf1182e2e47"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "Independent V01–V08 verification completed on the final installed D4 candidate. The orchestrator owns formal closure and local commit.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/desktop-d4/independent-review.md",
        "sha256": "475d507ee8c677e36d571901ce0d8ad7d89722f328f510653a0e88d832b30894"
      },
      {
        "path": "docs/reviews/desktop-d4/build.json",
        "sha256": "b3a0419c039cad404632359cc1ed1180d9c61e188ae1cf9e97bd8ac5d03c244e"
      }
    ],
    "product": "PENDING",
    "productSummary": "D1 standard-account and isolated-network checks, other-host testing, D5–D6, M3 field use, business acceptance and physical loading safety claims remain open.",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

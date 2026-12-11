# D2 closure evidence map

Status: REVIEW_EVIDENCE_READY

The installed D2 Windows x64 candidate is bound to installer SHA-256 cf96c05464e737122a1ad4c7db9a1f260be3007df6fb6e52f0159b8719922118. The local independent review covers packaged synthetic cases on the observed Windows host. [Build and byte checks](independent-package.json) · [Independent decision](independent-review.md)

| Criterion | Observed outcome |
|---|---|
| L01 | Two exact same-name lots retained distinct IDs, draft payloads and histories after search, selection and restart. [Independent window checks](independent-workflow.json) |
| L02 | The clone began with the copied draft and empty history. Renaming and changing its payload left the parent unchanged after both were reopened. [Independent window checks](independent-workflow.json) |
| L03 | Successful runs at 97 and 120 kg kept distinct inputs. The failed 53 kg run left the 97 kg result accessible after restart. The component check also covered a repeated request ID. [Independent window checks](independent-workflow.json) · [Component evidence](storage-results.json) |
| L04 | The installed storage code was stopped after transaction writes and before commit. The original draft reopened with SQLite integrity and foreign keys intact, then a retry saved a complete new draft. [Independent recovery](independent-recovery.json) |
| L05 | The shipped importer brought in D1 draft and solved lots plus copied ZIP input and complete result records. It reported corrupt records and collisions, preserved valid source bytes, and returned stable repeated-import counts. Original run identity, placements and weights survived readback. [Final UI check](independent-import-final-ui.json) · [Direct packaged importer](independent-import-final-rpc.json) · [Independent stored result check](independent-storage-final.json) |

D1’s standard-account and isolated-network tests, D3–D6 and the M3 field pilot remain open. The independent report defines the tested environment and any additional limits. The orchestrator owns the closure decision.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/desktop-d2-library.md",
    "heading": "## Desktop D2 acceptance criteria",
    "sha256": "7c28faa5f2b00e8ae45d2ac0dcb89fd57b4bef0c613241728fbde4a997f4c890"
  },
  "milestone": {
    "id": "DESKTOP_D2",
    "consumer": "Windows container planning user",
    "outcome": "Separate local desktop library with durable lots, immutable history, clone and safe read-only import",
    "checkpoint": {
      "trigger": "Packaged D2 workflow and recovery evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review L01–L05 and isolation from D1"
    }
  },
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "L01",
      "L02",
      "L03",
      "L04",
      "L05"
    ],
    "owner": "Local project orchestrator",
    "output": "Evidence mapping for the exact D2 Windows installer",
    "budgetMinutes": 360,
    "stop": "Preserve the independently reviewed candidate and report any unresolved phase or scope boundary.",
    "next": "Run applicable closure checks and record the disposition in the active project records."
  },
  "rows": [
    {
      "id": "L01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-workflow.json",
          "sha256": "755da34c39a661eb8bda47e6fbe1876ac02402a6d780b1e8a7a82bcf9185e5d6"
        }
      ]
    },
    {
      "id": "L02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-workflow.json",
          "sha256": "755da34c39a661eb8bda47e6fbe1876ac02402a6d780b1e8a7a82bcf9185e5d6"
        }
      ]
    },
    {
      "id": "L03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-workflow.json",
          "sha256": "755da34c39a661eb8bda47e6fbe1876ac02402a6d780b1e8a7a82bcf9185e5d6"
        },
        {
          "path": "docs/reviews/desktop-d2/storage-results.json",
          "sha256": "e91bcf0105fda4a386c342c0651252ac4bcebad8918b6fd6d015eb1a42eccd64"
        }
      ]
    },
    {
      "id": "L04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-recovery.json",
          "sha256": "2af9922a101852b095e22c182302d0850d9d1d572d3d95e5861f9fde68c309ee"
        }
      ]
    },
    {
      "id": "L05",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local project orchestrator",
      "destination": "docs/reviews/desktop-d2/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d2/independent-review.md",
          "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-import-final-ui.json",
          "sha256": "df151730371bf69ad5b393bf61f4b38f61f6cf94fce1503b3002b7f31b51f7e2"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-import-final-rpc.json",
          "sha256": "72bd735832278cc3319dceaac72af81b603e1afbb3ff8bc52b59d4ded1d979a2"
        },
        {
          "path": "docs/reviews/desktop-d2/independent-storage-final.json",
          "sha256": "79e30223dfda3193944425ef0273d12048e7b6a6a83a06bf953fe6732e4120c8"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "Independent L01–L05 verification completed on the exact candidate. The orchestrator owns formal closure after the required commit.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/desktop-d2/independent-review.md",
        "sha256": "9eea1906b80414e0e8e7dafe3c62cf291da2bac7c9952c2074f00e051bb526f0"
      },
      {
        "path": "docs/reviews/desktop-d2/independent-package.json",
        "sha256": "79d39377679d8d0c0882f3ac7af9c8fdf7baef30fc64e72bc1762695eee50c1a"
      },
      {
        "path": "docs/reviews/desktop-d2/gates/worker-return.json",
        "sha256": "b739b00faa66f4788ab660c4a141358028030600a80004b08e6909ea34fc1a72"
      }
    ],
    "product": "PENDING",
    "productSummary": "The broader product remains incomplete. D1 environmental checks, later desktop milestones and M3 field evidence remain open.",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

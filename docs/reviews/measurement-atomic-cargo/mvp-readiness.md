# Internal MVP readiness — one Dry container

Status: COMPLETE

The developer test uses five SKU/lot lines and ten cartons, a pristine local Windows 11 AMD64 package, two saved runs and restart/reopen. A separate run exercises mixed required cargo, source-bound measured dimensions and revision conflict. The reviewed package SHA-256 is recorded in the portable and representative receipts. User walkthrough and field pilot are later observations. A different physical host and OS-wide network disconnect remain untested.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/measurement-atomic-cargo-criteria.md",
    "heading": "## Successor acceptance criteria",
    "sha256": "1c36a7d3989381239a80489bbae62957744dcaf7a105415744cb92c3dd6e5ef7"
  },
  "milestone": {
    "id": "M2_MEASUREMENT_ATOMIC_CARGO",
    "consumer": "Local container planner",
    "outcome": "Enable source-bound measurements and atomic active Job updates with required cargo and explicit lateral reserve",
    "checkpoint": {
      "trigger": "Actual application integration and independent evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Assess source provenance, atomicity, geometry and actual native required coverage"
    }
  },
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "S01",
      "S02",
      "S03",
      "S04",
      "S05"
    ],
    "owner": "Local orchestrator",
    "output": "Developer-owned internal readiness and exact Windows artifact",
    "budgetMinutes": 480,
    "stop": "Stop after source, packaged flow and independent evidence bind.",
    "next": "Provide the release to the operator for their own walkthrough."
  },
  "rows": [
    {
      "id": "S01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": [
        {
          "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
          "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/datamock-selection.json",
          "sha256": "2da51ea53e40e4eca3a79f5d39221efb005d5e4820ae3ce18aa8596a567c6b89"
        }
      ]
    },
    {
      "id": "S02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": [
        {
          "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
          "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/portable-results.json",
          "sha256": "fe649547fe00e6e297f1c205f2569cd761049be155af4c6cd2c27e8762ef5970"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/results.json",
          "sha256": "0081e19a67a5403b0a7cd2628b504d9df9b6fd60bc70faa64c00d712435a0741"
        }
      ]
    },
    {
      "id": "S03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": [
        {
          "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
          "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/results.json",
          "sha256": "0081e19a67a5403b0a7cd2628b504d9df9b6fd60bc70faa64c00d712435a0741"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/portable-results.json",
          "sha256": "fe649547fe00e6e297f1c205f2569cd761049be155af4c6cd2c27e8762ef5970"
        }
      ]
    },
    {
      "id": "S04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": [
        {
          "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
          "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/results.json",
          "sha256": "0081e19a67a5403b0a7cd2628b504d9df9b6fd60bc70faa64c00d712435a0741"
        }
      ]
    },
    {
      "id": "S05",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/measurement-atomic-cargo/",
      "evidence": [
        {
          "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
          "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/representative/representative-results.json",
          "sha256": "59b3840b4d83a1468dabb3054b0046d2bb00bc1883a01b0e51a694d34d59afa7"
        },
        {
          "path": "docs/reviews/measurement-atomic-cargo/portable-results.json",
          "sha256": "fe649547fe00e6e297f1c205f2569cd761049be155af4c6cd2c27e8762ef5970"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "S01–S05 independently accepted against the successor artifact.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
        "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
      },
      {
        "path": "docs/reviews/measurement-atomic-cargo/results.json",
        "sha256": "0081e19a67a5403b0a7cd2628b504d9df9b6fd60bc70faa64c00d712435a0741"
      }
    ],
    "product": "COMPLETE",
    "productSummary": "Internal Windows MVP readiness for one Dry container, scoped XYZ cartons and recorded DataMock on the test installation.",
    "acceptance": [
      {
        "path": "docs/reviews/measurement-atomic-cargo/independent-review.md",
        "sha256": "1ae54ac682365f71225175f6e358f7c5189a89fcf54d5e6fe920de1d93254e73"
      },
      {
        "path": "docs/reviews/measurement-atomic-cargo/portable-results.json",
        "sha256": "fe649547fe00e6e297f1c205f2569cd761049be155af4c6cd2c27e8762ef5970"
      },
      {
        "path": "docs/reviews/measurement-atomic-cargo/representative/representative-results.json",
        "sha256": "59b3840b4d83a1468dabb3054b0046d2bb00bc1883a01b0e51a694d34d59afa7"
      }
    ],
    "owner": "Local orchestrator"
  }
}
```

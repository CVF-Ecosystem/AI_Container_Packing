# Required partial candidate recovery closure

Status: COMPLETE

Independent finite W01–W04 review binds staged package SHA-256 `98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf`. Preserve prior failed evidence, immutable packet, repair history and assessment. The exact reviewed bytes were promoted to the local release path after controls passed. Field pilot remains NOT_RUN.

```cvf-milestone-coverage-json
{
  "schemaVersion": "cvf.milestoneCoverage@1.0.0",
  "authority": {
    "path": "docs/specs/required-candidate-repair-criteria.md",
    "heading": "## Required partial candidate repair criteria",
    "sha256": "274a7ac21a358b0ebc3dcb2364da33ce2ef1b726338e1eb121328196405cbb7b"
  },
  "milestone": {
    "id": "M2_REQUIRED_CANDIDATE_REPAIR",
    "consumer": "Local container planner",
    "outcome": "Find a validated required-item partial candidate in the observed synthetic feedback case while preserving honest bounded outcomes",
    "checkpoint": {
      "trigger": "Reviewed repair convergence audit and exact candidate recovery evidence returned",
      "owner": "independent Local reviewer",
      "decision": "Review raw failure, causal comparison, native correctness, guardrails and packaged full flow"
    }
  },
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "W01",
      "W02",
      "W03",
      "W04"
    ],
    "owner": "Local orchestrator",
    "output": "Independently reviewed required-candidate recovery and staged Windows package",
    "budgetMinutes": 180,
    "stop": "Stop after full-flow independent evidence and exact staged artifact bind.",
    "next": "Complete gates then locally promote the staged package for operator walkthrough."
  },
  "rows": [
    {
      "id": "W01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": [
        {
          "path": "docs/reviews/required-candidate-repair/independent-review.md",
          "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
        },
        {
          "path": "docs/reviews/required-candidate-repair/independent-convergence-runtime.json",
          "sha256": "674ab0151da5a11bd9c96e4ec498ffc3c8c1bebac1cb76ecc8657a9d0ee1e28f"
        },
        {
          "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
          "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
        }
      ]
    },
    {
      "id": "W02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": [
        {
          "path": "docs/reviews/required-candidate-repair/independent-review.md",
          "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
        },
        {
          "path": "docs/reviews/required-candidate-repair/independent-convergence-runtime.json",
          "sha256": "674ab0151da5a11bd9c96e4ec498ffc3c8c1bebac1cb76ecc8657a9d0ee1e28f"
        },
        {
          "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
          "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
        }
      ]
    },
    {
      "id": "W03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": [
        {
          "path": "docs/reviews/required-candidate-repair/independent-review.md",
          "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
        },
        {
          "path": "docs/reviews/required-candidate-repair/independent-convergence-runtime.json",
          "sha256": "674ab0151da5a11bd9c96e4ec498ffc3c8c1bebac1cb76ecc8657a9d0ee1e28f"
        },
        {
          "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
          "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
        }
      ]
    },
    {
      "id": "W04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Local orchestrator",
      "destination": "docs/reviews/required-candidate-repair/",
      "evidence": [
        {
          "path": "docs/reviews/required-candidate-repair/independent-review.md",
          "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
        },
        {
          "path": "docs/reviews/required-candidate-repair/independent-convergence-runtime.json",
          "sha256": "674ab0151da5a11bd9c96e4ec498ffc3c8c1bebac1cb76ecc8657a9d0ee1e28f"
        },
        {
          "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
          "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "W01–W04 independently accepted within finite synthetic scope.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/required-candidate-repair/independent-review.md",
        "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
      },
      {
        "path": "docs/reviews/required-candidate-repair/independent-convergence-runtime.json",
        "sha256": "674ab0151da5a11bd9c96e4ec498ffc3c8c1bebac1cb76ecc8657a9d0ee1e28f"
      },
      {
        "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
        "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
      }
    ],
    "product": "COMPLETE",
    "productSummary": "Internal MVP readiness on the tested Windows host after package promotion; operator walkthrough and M3 field pilot remain separate.",
    "acceptance": [
      {
        "path": "docs/reviews/required-candidate-repair/independent-review.md",
        "sha256": "4a3d1d522aad91087cb9a6653bc26a4ae6d4d72f6b3c44d4bdb107bc7d8c3ce1"
      },
      {
        "path": "docs/reviews/m3-feedback-rehearsal/evidence/results.json",
        "sha256": "6759e1f881ac066b36518ff1a59fda20d140c55dffe7a2d43e62a369da61ee42"
      }
    ],
    "owner": "Local project owner"
  }
}
```

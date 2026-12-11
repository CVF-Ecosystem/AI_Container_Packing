# D6 local Windows candidate review

Version 1.0.0-rc.1. See the [independent review](independent-review.md) for the observed environment, result and remaining limitation.

| ID | Result | Evidence |
| --- | --- | --- |
| R01 | Installed x64 setup, app, manifest and Start target agree on 1.0.0-rc.1. | [independent-review.md](independent-review.md) · [build.json](build.json) · [installed-package.json](installed-package.json) |
| R02 | D5 upgrade preserved the synthetic library and historical workbooks. | [independent-review.md](independent-review.md) · [independent-d5-before.json](independent-d5-before.json) · [independent-d6-after.json](independent-d6-after.json) · [ui-upgrade.xlsx](ui-upgrade.xlsx) |
| R03 | The installed application solved, reopened and exported the synthetic lot; required-item outcomes were checked independently. | [independent-review.md](independent-review.md) · [independent-fresh-rpc.json](independent-fresh-rpc.json) · [ui-flow.json](ui-flow.json) · [ui-readback.json](ui-readback.json) |
| R04 | Transfer and recovery preserved library records and the recovered workbook; invalid restore and retry checked. | [independent-review.md](independent-review.md) · [independent-fresh-rpc.json](independent-fresh-rpc.json) · [ui-flow.json](ui-flow.json) · [ui-readback.json](ui-readback.json) |
| R05 | Installed support window displayed the version, opened the guide and saved the bounded diagnostic file. Altered input was refused and another lot could be created. | [independent-review.md](independent-review.md) · [support-ui.json](support-ui.json) · [installed-guide.json](installed-guide.json) |
| R06 | A second distinct clean offline Windows installation remains unavailable. | [independent-review.md](independent-review.md) · [second-host/current-host-preflight.json](second-host/current-host-preflight.json) · [second-host/kit-verification.json](second-host/kit-verification.json) · [second-host/README.md](second-host/README.md) |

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
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "R01",
      "R02",
      "R03",
      "R04",
      "R05"
    ],
    "owner": "Independent Local reviewer",
    "output": "Exact installed candidate and replay kit, with independent results for R01-R05.",
    "budgetMinutes": 420,
    "stop": "Stop affected work on library loss, wrong app or version, incorrect required-carton display, unsafe handling or change of authority",
    "next": "Run separate clean offline verification for the outstanding environment conditions."
  },
  "rows": [
    {
      "id": "R01",
      "state": "VERIFIED",
      "gap": "Installed x64 setup, app, manifest and Start target agree on 1.0.0-rc.1.",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/build.json",
          "sha256": "3db72ddcf67af653faa6f8c8988ca7d1e1858f33e22a72144a3afbdfeb7764f0"
        },
        {
          "path": "docs/reviews/desktop-d6/installed-package.json",
          "sha256": "fc26c852d206586f85aebe4f3817cb7f376b38baa8fb2fa8e1325af3e7700b41"
        }
      ]
    },
    {
      "id": "R02",
      "state": "VERIFIED",
      "gap": "D5 upgrade preserved the synthetic library and historical workbooks.",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/independent-d5-before.json",
          "sha256": "8f3e67d67b500a1c8a19a74b22f0d3b99e6d742ab49e0bb484e63a9a5c082c24"
        },
        {
          "path": "docs/reviews/desktop-d6/independent-d6-after.json",
          "sha256": "ff1a1775bd31f4bcab71b452737e4b9beb500976a99a92491abe7ea3732ce283"
        },
        {
          "path": "docs/reviews/desktop-d6/ui-upgrade.xlsx",
          "sha256": "207164dbe05a03b2bf99af6c1158ee355b0f47b8aff6d71c2ac798f76ce8aac7"
        }
      ]
    },
    {
      "id": "R03",
      "state": "VERIFIED",
      "gap": "The installed application solved, reopened and exported the synthetic lot; required-item outcomes were checked independently.",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/independent-fresh-rpc.json",
          "sha256": "27e074519cc5ea4bdc757baa1b5c99ddeb729a84a89155a6f7d3a573c9759cb4"
        },
        {
          "path": "docs/reviews/desktop-d6/ui-flow.json",
          "sha256": "67e227d7b372df81dda6e9b50247f9105277e885277a898682001244b3536cbf"
        },
        {
          "path": "docs/reviews/desktop-d6/ui-readback.json",
          "sha256": "492e840aee6f11c0d6460478c67af9f9987508537a787b498955ae51fba4db88"
        }
      ]
    },
    {
      "id": "R04",
      "state": "VERIFIED",
      "gap": "Transfer and recovery preserved library records and the recovered workbook; invalid restore and retry checked.",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/independent-fresh-rpc.json",
          "sha256": "27e074519cc5ea4bdc757baa1b5c99ddeb729a84a89155a6f7d3a573c9759cb4"
        },
        {
          "path": "docs/reviews/desktop-d6/ui-flow.json",
          "sha256": "67e227d7b372df81dda6e9b50247f9105277e885277a898682001244b3536cbf"
        },
        {
          "path": "docs/reviews/desktop-d6/ui-readback.json",
          "sha256": "492e840aee6f11c0d6460478c67af9f9987508537a787b498955ae51fba4db88"
        }
      ]
    },
    {
      "id": "R05",
      "state": "VERIFIED",
      "gap": "Installed support window displayed the version, opened the guide and saved the bounded diagnostic file. Altered input was refused and another lot could be created.",
      "owner": "Local implementation worker",
      "destination": "docs/reviews/desktop-d6/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/support-ui.json",
          "sha256": "dc224c824692314b5632c32536e8fdce61967940f07465fd4d538f15d58f9264"
        },
        {
          "path": "docs/reviews/desktop-d6/installed-guide.json",
          "sha256": "a93dddfaeb1db4d129ef607b3a78f289b64a136bb83eea03d964cf9abb51f075"
        }
      ]
    },
    {
      "id": "R06",
      "state": "BLOCKED",
      "gap": "A second distinct clean offline Windows installation remains unavailable.",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d6/second-host/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d6/independent-review.md",
          "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
        },
        {
          "path": "docs/reviews/desktop-d6/second-host/current-host-preflight.json",
          "sha256": "0685fb535104be33a262123ae730d2f685b70a235173cb9694259b31d7508b78"
        },
        {
          "path": "docs/reviews/desktop-d6/second-host/kit-verification.json",
          "sha256": "85bc33b02e2a502eea7bd104c28fe9d423ae447c9af29b7789a9b673323a0e53"
        },
        {
          "path": "docs/reviews/desktop-d6/second-host/README.md",
          "sha256": "8c9f2aa12b7cd671e6185140483c6f66fb8ccb2934bffb26963c84307e668f60"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "Selected single-host R01-R05 completed independent review.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/desktop-d6/independent-review.md",
        "sha256": "d26ca454e8acab0ff2231fce15970c103f4bc2455f6f22d8c382304c1f72584e"
      },
      {
        "path": "docs/reviews/desktop-d6/build.json",
        "sha256": "3db72ddcf67af653faa6f8c8988ca7d1e1858f33e22a72144a3afbdfeb7764f0"
      }
    ],
    "product": "PENDING",
    "productSummary": "R06, D5 B07 and D1 environmental checks await a separate eligible offline Windows receiver. Field readiness and public release are separate decisions.",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

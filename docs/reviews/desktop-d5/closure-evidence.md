# D5 closure evidence map

Status: REVIEW_EVIDENCE_READY

The independently reviewed local candidate is bound to installer SHA-256 `74b90cd0a862c0611172812494a342df83442163fc4c8f7020ef321c72139b1a` and payload SHA-256 `a815a98dadd6f9fdf4d443e588a267d742a2a6b9a8e855bb0203e790eb16e7a4`. [Signed review](independent-review.md) · [Exact package](build.json)

| Criterion | Disposition | Evidence |
| --- | --- | --- |
| B01 | VERIFIED. Same-host clean receiving library retained every historical record and the unsolved draft. Reopened source-matched result and produced Excel without computing. | [independent-review.md](independent-review.md) · [independent-transfer.json](independent-transfer.json) · [independent-transferred.xlsx](independent-transferred.xlsx) · [same-host-receiver.json](same-host-receiver.json) · [ui-flow.json](ui-flow.json) · [same-host-ui-history.json](same-host-ui-history.json) |
| B02 | VERIFIED. Repeat import and three identity collisions kept the existing library unchanged. Lots with distinct identities and the same name coexisted. | [independent-review.md](independent-review.md) · [independent-transfer.json](independent-transfer.json) · [transfer-checks.json](transfer-checks.json) · [ui-flow.json](ui-flow.json) |
| B03 | VERIFIED. Whole clean restore matched the sender. Additive restore retained unrelated data, skipped identical copies and rolled back a preceding addable lot on late conflict. | [independent-review.md](independent-review.md) · [independent-transfer.json](independent-transfer.json) · [transfer-checks.json](transfer-checks.json) · [ui-flow.json](ui-flow.json) |
| B04 | VERIFIED. Bounded malformed, truncated, oversized and mismatched data refused without writes. The installed window showed refusal and continued into a valid file operation. | [independent-review.md](independent-review.md) · [independent-transfer.json](independent-transfer.json) · [transfer-checks.json](transfer-checks.json) · [ui-flow.json](ui-flow.json) |
| B05 | VERIFIED. The worker process was terminated before backup publication and before restore COMMIT. The prior backup reopened, the new unfinished path stayed absent, and transaction recovery and retries succeeded. | [independent-review.md](independent-review.md) · [independent-transfer.json](independent-transfer.json) · [transfer-checks.json](transfer-checks.json) |
| B06 | VERIFIED. The stable Start shortcut opened this exact D5 package. Previous programs and the library survived upgrade. The installed window exercised all transfer controls and picker cancellation, then produced a source-matched D4 historical workbook without computing. | [independent-review.md](independent-review.md) · [independent-package.json](independent-package.json) · [upgrade-installed.json](upgrade-installed.json) · [upgrade-installed-final.json](upgrade-installed-final.json) · [ui-flow.json](ui-flow.json) · [transfer.png](transfer.png) · [independent-ui-readback.json](independent-ui-readback.json) · [same-host-ui-history.json](same-host-ui-history.json) · [ui-reopened-history.xlsx](ui-reopened-history.xlsx) |
| B07 | OPEN. A separate clean offline Windows x64 receiver has not been exercised. The reviewer and orchestrator own the procedure and acceptance once a qualifying environment is available. | [independent-review.md](independent-review.md) · [receiver-preflight.json](receiver-preflight.json) · [receiver/README.md](receiver/README.md) · [receiver/expected.json](receiver/expected.json) · [receiver/example.cllot](receiver/example.cllot) |

The local B01–B06 slice completed independent review. D5 remains partial until B07 is observed. The team owns B07 and will run the receiver procedure when a qualifying machine is available.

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
  "phase": "REVIEW",
  "action": {
    "kind": "REVIEW",
    "selected": [
      "B01",
      "B02",
      "B03",
      "B04",
      "B05",
      "B06"
    ],
    "owner": "Independent Local reviewer",
    "output": "Independently reviewed installed Windows candidate B01–B06 with evidence and B07 receiver remainder",
    "budgetMinutes": 420,
    "stop": "Stop the affected outcome on data loss, provenance failure or unreliable recovery. Keep B07 open until eligible receiver evidence exists.",
    "next": "Local orchestrator records the partial D5 milestone and coordinates qualifying offline receiver verification with the independent reviewer."
  },
  "rows": [
    {
      "id": "B01",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transfer.json",
          "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transferred.xlsx",
          "sha256": "fd31af7101a417fa9cb96646d290398d2db8d3dfedd34225848366ccacf3a99d"
        },
        {
          "path": "docs/reviews/desktop-d5/same-host-receiver.json",
          "sha256": "2941a1706b21f18c6e6e3538dcdd1178fbe1e6a88027d27425451a918617910f"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-flow.json",
          "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
        },
        {
          "path": "docs/reviews/desktop-d5/same-host-ui-history.json",
          "sha256": "664c38e408b92613164559a2ee2d9aad064e3f84f1c114b966e1a244bdace55e"
        }
      ]
    },
    {
      "id": "B02",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transfer.json",
          "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
        },
        {
          "path": "docs/reviews/desktop-d5/transfer-checks.json",
          "sha256": "da6e248aba12db1d152b061d375a8156e631ddd7e40d4f5a41e9dd71b4b29e34"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-flow.json",
          "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
        }
      ]
    },
    {
      "id": "B03",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transfer.json",
          "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
        },
        {
          "path": "docs/reviews/desktop-d5/transfer-checks.json",
          "sha256": "da6e248aba12db1d152b061d375a8156e631ddd7e40d4f5a41e9dd71b4b29e34"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-flow.json",
          "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
        }
      ]
    },
    {
      "id": "B04",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transfer.json",
          "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
        },
        {
          "path": "docs/reviews/desktop-d5/transfer-checks.json",
          "sha256": "da6e248aba12db1d152b061d375a8156e631ddd7e40d4f5a41e9dd71b4b29e34"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-flow.json",
          "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
        }
      ]
    },
    {
      "id": "B05",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-transfer.json",
          "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
        },
        {
          "path": "docs/reviews/desktop-d5/transfer-checks.json",
          "sha256": "da6e248aba12db1d152b061d375a8156e631ddd7e40d4f5a41e9dd71b4b29e34"
        }
      ]
    },
    {
      "id": "B06",
      "state": "VERIFIED",
      "gap": "",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-package.json",
          "sha256": "dde6ff203b346f94f816d8fd696394f4be7a3cb8ced6e94886f7db73ccc0f0ef"
        },
        {
          "path": "docs/reviews/desktop-d5/upgrade-installed.json",
          "sha256": "063827e233d1b71ea61406d89b99c3a4b03d58b9d3439a85a11a926f5f578733"
        },
        {
          "path": "docs/reviews/desktop-d5/upgrade-installed-final.json",
          "sha256": "189011dc40f1d91f30f955641557a04a9ae99742bb373f44065bafeb3ffecc10"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-flow.json",
          "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
        },
        {
          "path": "docs/reviews/desktop-d5/transfer.png",
          "sha256": "fdc0bb51e38a06f0263f98410b6e5c73e2a8a3d7a20371535308c861784a3f2c"
        },
        {
          "path": "docs/reviews/desktop-d5/independent-ui-readback.json",
          "sha256": "22bb33648c34ce98cd386e385896a0bb27501b9fb53a32953113d366f28d43c8"
        },
        {
          "path": "docs/reviews/desktop-d5/same-host-ui-history.json",
          "sha256": "664c38e408b92613164559a2ee2d9aad064e3f84f1c114b966e1a244bdace55e"
        },
        {
          "path": "docs/reviews/desktop-d5/ui-reopened-history.xlsx",
          "sha256": "11d5caa18910180419640f4c470acd611f6c6520f3f531f44ffbbb29654bf96d"
        }
      ]
    },
    {
      "id": "B07",
      "state": "BLOCKED",
      "gap": "A separate clean offline Windows x64 receiver has not been exercised. The reviewer and orchestrator own the procedure and acceptance once a qualifying environment is available.",
      "owner": "Independent Local reviewer and project orchestrator",
      "destination": "docs/reviews/desktop-d5/receiver/",
      "evidence": [
        {
          "path": "docs/reviews/desktop-d5/independent-review.md",
          "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
        },
        {
          "path": "docs/reviews/desktop-d5/receiver-preflight.json",
          "sha256": "340a6284b6bd36b1db755f3b56c92e37b8a32b7e332a17644e600f984597c139"
        },
        {
          "path": "docs/reviews/desktop-d5/receiver/README.md",
          "sha256": "22c2d64bf1dccf61f3065cecdf89fcfca166bcbb67d271a45630ae7676f046cd"
        },
        {
          "path": "docs/reviews/desktop-d5/receiver/expected.json",
          "sha256": "67be3c7141b8979cb1a3530c014f90ad78ba394ed39930184007d08951726b9a"
        },
        {
          "path": "docs/reviews/desktop-d5/receiver/example.cllot",
          "sha256": "08d694e6d85e2f5e79fa572fbf8bdcd727c1ac7ee4997aefd4491accd5ea0ca4"
        }
      ]
    }
  ],
  "supportingWork": [],
  "conclusions": {
    "tranche": "COMPLETE",
    "trancheSummary": "Independent installed-candidate review verified the B01–B06 local slice. The local orchestrator owns formal disposition and commit.",
    "trancheEvidence": [
      {
        "path": "docs/reviews/desktop-d5/independent-review.md",
        "sha256": "c66b6b2d8098a4278294795efd140d7883fa6e1ad5522ba3589d125f10340780"
      },
      {
        "path": "docs/reviews/desktop-d5/build.json",
        "sha256": "6562837c653c433f7ad258b54ea52c6449e47d412c8334982562ad89fb800702"
      },
      {
        "path": "docs/reviews/desktop-d5/independent-transfer.json",
        "sha256": "7d2e280dfed430452c9a881960a53fd2785507817999aae0ecedf6d19024cfb5"
      },
      {
        "path": "docs/reviews/desktop-d5/ui-flow.json",
        "sha256": "6e24950a3d2b5191f754b6a0bd1611f8c9931f170edb0cd0d68da53c1c7fad70"
      }
    ],
    "product": "PENDING",
    "productSummary": "D5 is partial. B07 awaits installation, transfer and workbook comparison on a separate qualifying clean Windows x64 receiver with networking disconnected. D1 environment, D6 and M3 retain their own outstanding evidence.",
    "acceptance": [],
    "owner": "Local project orchestrator"
  }
}
```

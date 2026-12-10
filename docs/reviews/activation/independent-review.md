# Independent activation evidence review

Date 2026-12-10. Sol, independent Local REVIEWER. The Work Order Author and the operator of the original invocation are separate from this reviewer.

**Decision.** Accept the reviewed control evidence for the exact bounded intake VERIFY in [packing-intake.md](../../work_orders/packing-intake.md), whose raw SHA-256 is `c9d5af09805bbe1c9556f789b1538d0999c4c651f13554699575bccb4374aced`. Its selected criteria are V01 and V02. The operator's CVF enrollment request and the [active INTAKE handoff](../../../CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md) bound this decision to local project adoption and source identity. This is admission evidence for one mechanical verification, pending the final activation and pre-dispatch checks. Product implementation, runtime and field acceptance remain pending.

## Evidence reviewed

- The [source criteria](../../specs/packing-intake-criteria.md) and [authority registry](../../milestone-coverage-authority.json) bind the same INTAKE_VERIFY criteria. The pinned helper reproduced the normalized section SHA-256 `52ab721ece06e4b6c4aa4bbb3bc6c3ecd9435b7815896ea0abe2e205bf749903` and the exact action binding. The 30-minute VERIFY has a finite question, local source boundary, named report, stop condition and independent review as its next step.
- The [configured invocation](invocation.txt), [captured output](before-stdout.json), [machine receipt](before/pre-dispatch.json) and [launcher comparison](comparison-before.json) agree on the exact profile and packet evidence. I independently repeated the pinned Core runner against the same packet with `--no-receipt` and repeated the workspace launcher. Both exited 2 because the initial activation receipt was absent. INST, CONT, RANGE, APPL and COV again returned PASS, and ROUTE again returned NOT_APPLICABLE_WITH_REASON. The reviewer declaration changed the candidate count; the project HEAD and explicit packet remained the same.
- The clean local Core checkout and cached `origin/main` both pointed to `0daaeb87f48f6599177a0a0b7b35ae61cf378623`. The configured origin matched the manifest. The installed gate profile is `cvf.downstreamGateProfile@1.4.0`. Remote freshness was not measured.

## Dispositions

| Control | Decision and basis |
| --- | --- |
| INST, CONT, RANGE, APPL, COV | APPLIED for this packet. Independent accepted INVOCATION reviews bind each control to the command and captured evidence under [review/](review/). RANGE covers the local worktree and explicit packet. |
| CVF-DG-ROUTE-01 | NOT_APPLICABLE_WITH_EVIDENCE. The runner evaluated applicability. Intake VERIFY has no dispatchKind and does not return implementation for REWORK. It creates a read-only verification report and leaves the product work pending. |
| SUPPLEMENTAL_ASSESSMENT | HELD, NOT_INSPECTED under CORE_ONLY. The accepted INDEPENDENCE review covers only this action, which uses the local reference inventory and pinned Core sources. |
| CVF-DG-ACT-01 | Initial failure retained. Final recheck is required after the orchestrator binds the project-owned receipt. |

This review interprets the named local mechanical observations. V01 and V02 outcome evidence requires the separate post-admission verification report. Hosted CI, remote freshness and live provider governance are outside this evidence.

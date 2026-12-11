# Project Session Memory

Memory class: POINTER_RECORD

This is the project continuity front door. It is CVF-governed project state,
not provider-specific memory and not a chat transcript.

## Current Truth

- Contract: cvf.downstreamContinuityContract@1.0.0
- Current mode: REVIEW
- Active phase: REVIEW
- Active handoff: CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md

Update these four lines together with `CVF_SESSION/ACTIVE_SESSION_STATE.json`,
the active handoff and `IMPLEMENTATION_STATUS.json`. The portable gate runner
reports any disagreement with a field-specific locator.

## Startup Order

1. Read `.cvf/manifest.json` and `.cvf/policy.json`.
2. Read `CVF_SESSION/ACTIVE_SESSION_STATE.json`.
3. Read the active handoff named by that state file.
4. Read `IMPLEMENTATION_STATUS.json` and `docs/INDEX.md`.
5. Read matching records from `docs/reviews/learnings/README.md` before similar work; the home indexes shared findings and parent feedback.
   Before dependent dispatch assess `.cvf/workspace-activation.json` against the
   pinned profile and project policy; run the installed pre-dispatch gate with the
   explicit action packet. Core-only policy does not inspect supplemental packs.
6. State current mode, active handoff, next allowed move, parked checkpoint,
   and active role before material work.

## Mandatory Continuity Rehydration

Repeat the startup order before material work at every new or resumed
chat/session, after context loss or compaction, at the start of every new
tranche or work order, and whenever responsibility or the active handoff
changes. Read current files again; do not rely on chat history,
provider-local memory, or a declaration from a previous session.

Record a fresh `CVF Agent Declaration` in the active handoff, never in a
message to the owner, before the first material action. At a
tranche transition, also record the acknowledgment in the active handoff
before BUILD. If continuity surfaces disagree, stop and report
`BLOCKED_CONTINUITY_DRIFT`.

Active state: `CVF_SESSION/ACTIVE_SESSION_STATE.json`

Initial active handoff: `CVF_SESSION/handoffs/AGENT_HANDOFF_V1_2026-12-10.md`

Provider-local files may assist execution but are not project source authority.

## Packing project entry

[Project roadmap](docs/roadmaps/KE_HOACH_MVP.md) · [Integration action](docs/work_orders/m1-local-integration.md) · [Interface test results](docs/reviews/m1-integration/results.json). Independent review accepted I01–I06 for the finite integration. REVIEW remains active pending closure checks; full M1 remains open. The workflow is limited to the two synthetic cases; exported JSON reopens against a retained local run snapshot on the same machine. [Signed review](docs/reviews/m1-integration/independent-review.md).

## ISO preset preparation

[Action](docs/work_orders/iso-presets.md) · [Criteria and geometry source](docs/specs/iso-presets-criteria.md). The exact action has been independently reviewed and admitted for BUILD; verification is recorded below. Previous reviewed synthetic integration and its open closure remain unchanged.

## ISO integration return

All four ISO presets passed the local desktop and phone-sized Edge workflow, including 5/5 cartons, one bin, validation, exports and reopening. See `docs/reviews/iso-presets/results.json`. Product review and field acceptance are distinct.

Sol independently accepted C01–C06 for the four ISO presets in `docs/reviews/iso-presets/independent-review.md`. Further work concerns the cargo inventory and the remaining MVP scope.

## Editable cargo preparation

[Action](docs/work_orders/editable-cargo.md) · [Criteria](docs/specs/editable-cargo-criteria.md). The exact action has been independently admitted for BUILD; previously reviewed integrations and open closure history are preserved.

Editable manifest evidence: [Edge results](docs/reviews/editable-cargo/results.json) · [causal observations](docs/reviews/editable-cargo/causal-observations.md). Independent technical review accepted M01–M06; repair history and final full-flow evidence are enrolled in the milestone authority registry. Full MVP acceptance remains open. [Signed review](docs/reviews/editable-cargo/independent-review.md).

## Cargo CSV preparation

[Action](docs/work_orders/cargo-csv.md) · [Criteria](docs/specs/cargo-csv-criteria.md). Action-specific review and activation passed; BUILD is active, with prior evidence and repair history preserved.

Cargo CSV: [independent review](docs/reviews/cargo-csv/independent-review.md) accepted F01–F06; REVIEW remains active for final checks and closure. XLSX and broader MVP remain open.

## Cargo XLSX preparation

[Action](docs/work_orders/cargo-xlsx.md) · [Criteria](docs/specs/cargo-xlsx-criteria.md). Action-specific admission passed; BUILD is active, and earlier action and repair history remain intact.

Cargo XLSX: [independent review](docs/reviews/cargo-xlsx/independent-review.md) accepted X01–X06; REVIEW remains active for final checks and closure. General workbooks and field acceptance remain open.

## Container utilization preparation

[Action](docs/work_orders/container-utilization.md) · [Criteria](docs/specs/container-utilization-criteria.md). Action-specific admission passed; BUILD is active and earlier evidence and repair history remain intact.

Utilization E2E: [results](docs/reviews/container-utilization/results.json), same legacy snapshot before/after on desktop and phone. Independent review accepted U01–U05; REVIEW remains active for final checks and closure.

[Utilization independent review](docs/reviews/container-utilization/independent-review.md): exact selected snapshot metrics and finite rounding/source checks accepted; no extra-fit guarantee.

## Single-container partial preparation

[Action](docs/work_orders/single-container-partial.md) · [Criteria](docs/specs/single-container-partial-criteria.md). Action-specific admission passed; BUILD is active, and previous evidence and repair history remain intact.

Single-container partial E2E: [results](docs/reviews/single-container-partial/results.json), same 3-carton/20 kg input before and after on desktop/phone. Independent review accepted P01–P05; REVIEW remains active pending final checks.

[Partial independent review](docs/reviews/single-container-partial/independent-review.md): bounded one-container partial candidate with all-optional input; no global optimality or field safety claim.

## Cancel and timeout preparation

[Action](docs/work_orders/cancel-timeout.md) · [Criteria](docs/specs/cancel-timeout-criteria.md). Action-specific admission passed; BUILD is active and previous evidence and repair history remain intact.

[Cancel/timeout independent review](docs/reviews/cancel-timeout/independent-review.md) accepted T01–T05 in finite Windows cases, including real worker reap and native timeout with valid same-run candidate. REVIEW remains active for final checks; full MVP and field safety remain open.

## Identified row margin preparation

[Action](docs/work_orders/identified-row-margin.md) · [Criteria](docs/specs/identified-row-margin-criteria.md). Action-specific admission passed; BUILD active, earlier evidence and repair history preserved.

[Identified row margin review](docs/reviews/identified-row-margin/independent-review.md) accepted R01–R05 in finite cases; REVIEW remains active for final checks. Margin is modeled row slack, not an extra-fit guarantee.

## Dimension profile preparation

[Action](docs/work_orders/dimension-profile.md) · [Criteria](docs/specs/dimension-profile-criteria.md). Action-specific admission passed; BUILD active and prior evidence and repair history preserved.

[Dimension profile independent review](docs/reviews/dimension-profile/independent-review.md) accepted D01–D05 in finite cases; REVIEW remains active pending final checks. Physical bulge is declared by the operator; virtual reserves remain zero.

## XLSX review export and offline delivery preparation

[Action](docs/work_orders/xlsx-offline-delivery.md) · [Criteria](docs/specs/xlsx-offline-delivery-criteria.md). Independent admission pending; prior evidence and repair history are preserved. M3 field pilot remains separate.

## Internal MVP readiness — 2026-12-11

The internal MVP is frozen for operator walkthrough. [Readiness evidence](docs/reviews/measurement-atomic-cargo/mvp-readiness.md) binds the independent review and exact package SHA `9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85`. Second-host verification, OS-wide disconnect and M3 field pilot remain unobserved.

## M3 pilot intake

[Protocol and rehearsal](docs/roadmaps/CHUAN_BI_PILOT_M3.md). Both DataMock cases ran on the unchanged frozen ZIP. M3 field evidence is NOT_RUN pending the real cases and current-process baseline.

[M3 DataMock manual/native comparison](docs/reviews/m3-datamock-comparison/results.json) adds two prewritten reference layouts and exact frozen runs. Field baseline and pilot acceptance still require observed data.

## Required-item partial regression — 2026-12-11

A finite synthetic feedback rehearsal exposed a native empty result despite a required UID; `docs/reviews/required-candidate-repair/original-failure.json` preserves its Job, candidate and GOAL01 failure. Previous package was reviewed for finite cases but this successor is now open; no new internal readiness claim until independent repair and package review.

First repair has independently observed W03 count regression; first-repair-attempt records REPAIR/UNMET with elapsed UNKNOWN. Repair convergence and exact successor admission are required before implementation.

## Required partial convergence reviewed — 2026-12-11

Full-flow W03 MET and prior UNMET remain in repair history; the reviewed staged package SHA `98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf` passed final controls and was promoted locally. Synthetic review is not a field pilot.

## D1 desktop preparation — 2026-12-11

[Acceptance criteria](docs/specs/desktop-d1-criteria.md) · [Action](docs/work_orders/desktop-d1.md). Independent admission is pending; no D1 implementation or acceptance is claimed. D2–D6 and M3 remain open.

D1 Windows installer is in REVIEW. See docs/reviews/desktop-d1/desktop-flow.json and the active handoff. D04/D05 environmental acceptance remains open.

D1 taskbar observation passed. The field-test team can use release/desktop/Container-Lab-D1-Verification.zip on a standard-account, isolated Windows test machine. This host produced a truthful preflight refusal in docs/reviews/desktop-d1/isolation-preflight-host.json. D2 design is docs/specs/desktop-d2-library.md.

## D2 parallel candidate preparation

[Action](docs/work_orders/desktop-d2.md) · [Criteria](docs/specs/desktop-d2-library.md). Owner authorized a separate D2 candidate; independent admission passed and BUILD is active. D1 retains its original installer and outstanding environment checks.

D2 installed desktop library independently accepted for L01-L05 at docs/reviews/desktop-d2/independent-review.md. D1 environmental review stays open. Next roadmap item is D3 cargo entry.

## D3 cargo table preparation

[Criteria](docs/specs/desktop-d3-criteria.md) · [Action](docs/work_orders/desktop-d3.md). Independent admission passed; BUILD is active. D1 environmental review remains open.

D3 upgraded installed library submitted for independent review. Original D2 record reconciliation passed for 13 lots, 22 input versions and 11 runs.

D3 cargo table accepted independently on the installed Windows package for C01-C06. Review and evidence: docs/reviews/desktop-d3/closure-evidence.md. Next: D4 result inspection and comparison design. D1 environmental review stays open.

D4 design/spec and worker scope ready for independent admission, see docs/work_orders/desktop-d4.md and docs/specs/desktop-d4-criteria.md.

D4 desktop installer and result workspace submitted for review, exact build in docs/reviews/desktop-d4/build.json. Review D4 V01-V08, preserve D1 environmental remainder.

D4 V01-V08 independently accepted for the installed Windows candidate; review at docs/reviews/desktop-d4/independent-review.md. Next D5 local lot transfer, backup and restore. D1 environment, D6 and broader product readiness remain open.

D5 spec and action prepared for independent admission. B01-B06 local installed outcomes; B07 requires a second clean offline Windows environment.

D5 Windows candidate submitted for independent review, local transfer fixture and exact SHA are in docs/reviews/desktop-d5; separate clean offline B07 and D1 remain open.

D5 B01-B06 independently accepted on the exact installed Windows package; D5 overall remains open for B07 clean offline Windows receiver. Fixture and comparison instructions: docs/reviews/desktop-d5/receiver/README.md. D6 release readiness design can proceed independently of environment verification.

D6 1.0.0-rc.1 local Windows candidate R01-R05 independently accepted. Signed result and exact-install proof: docs/reviews/desktop-d6/independent-review.md. Next: separate clean offline Windows verification of R06, D5 B07 and D1 environment. Development team owns the synthetic kits; field pilot follows internal release.

## D7 Windows saved-result action

The owner approved starting the redesign with the saved-result workflow. [D7 criteria](docs/specs/desktop-d7-result-criteria.md) and [exact action](docs/work_orders/desktop-d7-result.md) are ready for independent admission. D1/D5/D6 clean offline checks and M3 remain open.

Independent admission accepted S01–S06 and trusted pre-dispatch passed for the exact packet. BUILD is active for the local D7 candidate. [Admission](docs/reviews/desktop-d7-result/admission/independent-review.md).

D7 1.1.0-rc.1 saved-result S01–S06 bounded installed acceptance: docs/reviews/desktop-d7-result/independent-review.md. 1366x768 physical matrix and later UX steps remain open. First follow-up criteria are in docs/specs/desktop-ux-followup-criteria.md.

## D8 library and navigation

[U2 criteria](docs/specs/desktop-ux-followup-criteria.md#u2-library-and-navigation-acceptance-criteria) and [D8 action](docs/work_orders/desktop-d8-library.md) are ready for independent admission. The action preserves the exact earlier D6 and D7 packages and data. D7 local review remains accepted and U3, comparison, U5, D6 R06, D5 B07, D1 environment and M3 stay open.

Independent admission and trusted pre-dispatch passed for D8 L01–L03. BUILD activates the exact local candidate and isolated synthetic checks. [Admission](docs/reviews/desktop-d8-library/admission/independent-review.md).

D8 exact 1.2.0-rc.1 local candidate returned for independent REVIEW. [Worker return](docs/reviews/desktop-d8-library/worker-return.md). Earlier package and environmental criteria remain separate.

D8 1.2.0-rc.1 library and navigation L01–L03 independently accepted on the development Windows installation. See docs/reviews/desktop-d8-library/independent-review.md. The next bounded action is U3 cargo entry; comparison, wider display and prior environment checks remain open.

## D9 cargo entry

[Cargo entry criteria](docs/specs/desktop-ux-followup-criteria.md#u3-cargo-entry-acceptance-criteria) and [D9 action](docs/work_orders/desktop-d9-cargo.md) are ready for independent admission. D8 remains a reviewed local candidate. Later comparison and readiness verification remain open.

D9 C01–C03 action independently admitted and trusted pre-dispatch passed. BUILD is active. [Admission](docs/reviews/desktop-d9-cargo/admission/independent-review.md).

Exact installed D9 1.3.0-rc.1 returned for independent C01–C03 review. [Worker return](docs/reviews/desktop-d9-cargo/worker-return.md).

D9 C01–C03 were independently accepted on the development Windows installation. [D9 result](docs/reviews/desktop-d9-cargo/independent-review.md).

## D10 saved-run comparison

[A01–A03](docs/specs/desktop-ux-followup-criteria.md#u4-comparison-remainder-acceptance-criteria) and [exact D10 scope](docs/work_orders/desktop-d10-comparison.md) are ready for independent admission. U5 and older environment evidence remain separate.

D10 A01–A03 independently admitted and trusted pre-dispatch passed. BUILD active. [Admission](docs/reviews/desktop-d10-comparison/admission/independent-review.md).

D10 exact installed 1.4.0-rc.1 candidate returned for independent A01–A03 review. [Worker return](docs/reviews/desktop-d10-comparison/worker-return.md).

D10 A01–A03 independently accepted on the development Windows installation. [Exact D10 result](docs/reviews/desktop-d10-comparison/independent-review.md).

## D11 installed-readiness action

[Installed criteria](docs/specs/desktop-ux-followup-criteria.md#u5-installed-readiness-acceptance-criteria) and [D11 scope](docs/work_orders/desktop-d11-readiness.md) are ready for independent admission. Preserve D10 and distinguish all physical display, historical Windows and field findings.

D11 R01–R04 independently admitted and trusted pre-dispatch passed. BUILD active. [Exact admission](docs/reviews/desktop-d11-readiness/admission/independent-review.md).

D11 exact installed Windows 1.5.0-rc.1 returned for independent review. [Worker return](docs/reviews/desktop-d11-readiness/worker-return.md).

[Windows visible-output learning](docs/reviews/learnings/windows-visible-output.md) records the exact observed rendering and high-contrast defects and the local replay. The reusable finding is recorded locally. Parent review or adoption is unobserved.

## D11 local candidate disposition

[Independent exact installed review](docs/reviews/desktop-d11-readiness/independent-review.md) accepts R01/R03/R04. R02 passed five physical modes, high contrast and compact 890.4 × 447.2 DIP, with 1366 × 768 at 150% open. D6 R06, D5 B07, D1 environment and M3 remain separately owned. No freeze or commit.

Owner-requested one-monitor alternative completed on installed 1.5.0-rc.1. Real 144 DPI, measured 1366 x 662 client pixels (910.67 x 441.33 DIP), keyboard/search/filter/projection/comparison-return checks passed. System display restored to 1920 x 1200 / 125%. Physical 1366 x 768 / 150% remains unobserved under the original R02 criteria. [Window evidence](docs/reviews/desktop-d11-readiness/window-1366x768-150.json)

D11 rc.2 compact first-open visibility repair independently admitted. Independently review installed D11 1.5.0-rc.2 compact first-open cargo visibility, keyboard and compatibility; retain separate physical and historical remainders.

D11 rc.2 independently accepted for compact first-open visibility on the installed Windows development host. At real 120 and 144 DPI, wide and compact high contrast, the five-carton fixture showed cargo on first opening. The one-click sample launcher opened the isolated 20DC lot. Review: docs/reviews/desktop-d11-readiness/compact-rc2/independent-review.md. Hand over the verified D11 rc.2 compact result and local sample. Keep original physical 1366x768/150%, D6 R06, D5 B07, D1 environment and M3 separately owned.

Installed rc.2 dense 100-carton interaction, compact and wide comparison/export, native solver cancellation, timeout with and without a validated candidate, and recovery were replayed on the development host. See docs/reviews/desktop-d11-readiness/compact-rc2/supplemental-review.md. Original physical profile and separate historical/field checks remain open.

Docker offline replay passed RC2 to RC2 and legacy D5 to D6 portable transfer, additive restore and three historical workbooks using the packaged Python sources in Linux. See docs/reviews/desktop-d11-readiness/compact-rc2/docker-offline.md. Windows setup execution and the separate clean receiver remain open.

RC2 local delivery accepted; exact package and two sample imports verified. Final physical matrix on rc2: five native profiles, compact and contrast passed; physical 1366x768/150% returned 120 DPI. Original settings restored. Await owner disposition on formal U5 criterion. See docs/reviews/desktop-d11-readiness/compact-rc2/local-handover-review.md and handover-package.json in that directory.

Local Windows UX roadmap accepted (U1-U5). Track physical 1366x768/150% compatibility, clean/offline D1/D5/D6 and M3 field work independently. docs/reviews/desktop-d11-readiness/compact-rc2/nghiem-thu-ui-ux.md

# Supplemental independent review — D11 rc.2 performance and lifecycle

Risk: R2
Worker: Local D11 installed verification workers
Reviewer: Independent Local REVIEWER

This supplement covers the same local Windows x64 `1.5.0-rc.2` executable `66fbad4475e89c53ae4dfc46f2b07d78b042348578574a6541edb92b106d1ed4` and setup `a08b8c64c8bbe6f6289cf5a5c0b6bbca4b96b33e247fafd791d6c5ef715da7a9`. It preserves the prior independently accepted compact correction and the separate physical 1366×768 at 150% requirement. [Package identity](installed-package.json) · [Compact decision](independent-review.md)

## Frozen 100-carton performance thresholds

All numeric R03 thresholds passed on the development host. D7 and rc.2 opened the same preserved 99/100 run with 84 cartons above floor, identical Job and Plan digests, and identical canonical Excel rows. Both rc.2 modes retained `CT-001-002` at 300 mm, supported by `CT-001-001`, orientation XYZ before playback. [Frozen criteria](../../../work_orders/desktop-d11-readiness.md) · [D7 source and baseline](../d7-100.json) · [rc.2 source and timings](worker-100.json)

| Check | Frozen threshold | Exact rc.2 observation |
| --- | ---: | --- |
| Solver / saved-result RPC | ≤15 s / ≤4 s | 4.000 s / 1.282 s |
| Installed view selectable | ≤5 s | 0.943 s orbit / 0.965 s top |
| Selection acknowledgment | ≤750 ms | 46.2 ms orbit / 48.6 ms top |
| Yaw acknowledgment | ≤750 ms | 29.5 ms orbit / 31.3 ms before switching to top |
| Replay advance at 1× | ≥2 changes in 2 s | Two distinct advances in both modes, including progress from 0 to 2 visible |

I inspected the recorded native foreground captures. During the dense segment the observed colors and carton shapes changed 33 times in 1.846 s in orbit and 31 in 1.813 s in top view. These are sampled transitions with capture overhead. The separate two-second progress run supplies the replay-advance threshold. The control timing sets yaw through Windows UI Automation and acknowledges the retained selection. Worker/test-process WPF tier 2 is environment context, and the installed app explicitly uses process-scoped software rendering. D7 same-host timings were 2.712 s selectable, 229.0 ms selection and 188.3 ms yaw acknowledgment. Its current-session foreground sample was blank, so only the timing comparison uses these paired measurements. [Orbit](dense-orbit.json) · [Top](dense-projection.json) · [Orbit pixels](D11-RC2-dense-0.png) · [Top pixels](D11-RC2-dense-1.png) · [D7 measurements](../d7-performance.json) · [Measurement harness](../measure-installed.ps1)

A separate exact-instance real pointer drag changed yaw from 35° to 59°. Top projection retained the same archived run and selected carton geometry. The 100-row workbook digest belongs to that common saved source. [Actual drag and projection](dense-camera.json)

## Installed lifecycle and recovery

The ordinary rc.2 Start window exercised Cancel with a live solver child, PID 8944. That process exited after cancellation. The pre-existing draft revision 3, history run and history digest matched after cancellation. [Installed Cancel](installed-cancel.json) · [Native Cancel harness](../check-native-cancel.ps1)

Native comparison opened two archived revisions of the same lot at wide and narrow widths, applied shared zoom, and retained the one-sided UID `CT-002-004` when switching views. Same-lot full 4/4, partial 2/5 and unavailable outcomes stayed distinct, with native export disabled for unavailable. The A and B native Excel exports retained their own archived IDs and versions with six and five placements. I independently matched both workbook file digests and the recorded source joins. [Native A/B](independent-window.json) · [Excel readback](independent-readback.json)

The exact installed runtime recovered into a library with an existing unrelated lot, adding one and skipping one on the first restore. The repeated restore added zero and skipped two, and a malformed backup was refused with records preserved. The recovered database reconciled to three lots, six input versions and three saved runs. I rechecked all six historical transferred/recovered workbook file digests against the source-readback report. [Installed recovery](regression/installed-regression.json)

Two actual native searches reached the 15-second solver deadline. At 16.531 s total, the first returned a validated 31/90 candidate and exported its workbook. At 16.453 s total, the second had no validated plan, left placement unknown and refused export. A distinct completed search with no validated plan likewise refused export. These deliberately timed-out cases exercise the availability contract. The 4.000 s R03 numerical threshold result belongs to the separate fixed 100-carton benchmark. [Installed timeout and unavailable cases](regression/installed-regression.json) · [Validated timeout workbook](regression/lifecycle/deadline-candidate.xlsx)

**Disposition: accept exact rc.2 R03 and R04 for these local Windows checks and the tested local R01 recovery route.** The physical display requirement of 1366×768 at 150%, separate clean-account/offline D1/D5/D6 evidence and M3 field acceptance remain open. The supplemental reviewer created files only in the project folder and used the recorded native evidence. Worker synthetic libraries for native Cancel and comparison remain under `%LOCALAPPDATA%/ContainerLabDesktop-D11-RC2/test-libraries/` with IDs `a8b172f52e35448ca0262813080213f4` and `ab2317f34fda46cfa00f4f005ddcf9f5`. The dense replay reused the existing isolated library `132c7954a016428cb598c4ba49cb5b08`.

Signed by the independent Local REVIEWER on 2026-12-11.

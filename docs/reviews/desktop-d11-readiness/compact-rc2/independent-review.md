# Independent installed review — D11 compact first-open correction

Risk: R2
Worker: Local D11 compact presentation and packaging workers
Reviewer: Independent Local REVIEWER

**Accepted for the bounded compact first-open correction on the development Windows host.** The exact installed Windows x64 version is `1.5.0-rc.2`. Setup SHA-256 `a08b8c64c8bbe6f6289cf5a5c0b6bbca4b96b33e247fafd791d6c5ef715da7a9`, app SHA-256 `66fbad4475e89c53ae4dfc46f2b07d78b042348578574a6541edb92b106d1ed4`. Start `Container Lab - Kiem tra RC2` resolved to that app. Six prior rc.1 release/review records, the installed executable and Start entry matched their baseline. [Exact package](installed-package.json) · [Prior files](rc1-baseline.json) · [Installed preservation](installed-preservation.json)

## Actual first-open Windows observations

In every case an ordinary Start launch selected the preserved synthetic archived run `PACK-dbca16c9281340e28328ada7c12d9909`. The harness applied the actual window size or maximized state in the editor before invoking Open Results and checked it again after the result loaded. The compact first-open captures show cartons, the 5/5 count, the primary playback controls and the route warning before scrolling. At 120 and 144 DPI the standard-palette foreground samples independently detected 150 and 206 sampled carton-face pixels, respectively. The high-contrast outlines, title, labels and controls are legible in the foreground pixels. [Native readings](installed-native.json) · [Harness](check-installed-compact.ps1)

| Native profile | Client pixels | Client DIP | First view |
| --- | ---: | ---: | --- |
| Compact, 125%, 120 DPI | 1113×559 | 890.4×447.2 | Stacked at scroll position zero. [Image](compact-120dpi-first-open.png) |
| Compact, 150%, 144 DPI | 1366×662 | 910.67×441.33 | Stacked at scroll position zero. [Image](compact-144dpi-first-open.png) |
| Maximized, 125%, 120 DPI | 1920×1111 | 1536×888.8 | Split scene, list and selected detail. [Image](wide-120dpi-first-open.png) |
| Compact, Windows high contrast, 125%, 120 DPI | 1113×559 | 890.4×447.2 | Visible scene and playback at scroll position zero. [Image](contrast-compact-120dpi-first-open.png) |

In all four cases actual keyboard input reached Compare and Export, moved from replay step 5 to 4 and back without changing the 5/5 total, tabbed through the search, filter and list, and activated the secondary top projection with Tab and Enter. Selecting `STACK-B-002` returned the same 300 mm base height on `STACK-A-001`, 12 kg, recorded dimensions and XYZ orientation. Comparison read the same immutable source on side A, and its Back action preserved the selected carton and returned keyboard focus to Compare. The worker’s separate native Excel dialog exported that archived source. Its seven workbook XML parts matched the exact installed runtime export, including all five placement rows, and the native and runtime ZIP containers had separate hashes. [144-DPI camera](compact-144dpi-projection.png) · [High-contrast comparison](contrast-compact-120dpi-comparison.png) · [Native Excel source check](worker-workbook.json)

The physical display stayed at 1920×1200 through the rc.2 replay. The original 125% scale and standard contrast off state, flags 126, were restored exactly, including the previously recorded inactive scheme name. The still-open R02 observation needs a physical 1366×768 display mode at 150%. The 144-DPI compact window provides separate evidence at the intended client size. Earlier D6 R06, D5 B07, D1 environment and M3 conditions also remain open. No commit, distribution, provider action or release readiness claim.

The independent synthetic test library remains at `%LOCALAPPDATA%/ContainerLabDesktop-D11-RC2/test-libraries/72a21bd2b3e04ad3980618e806a38c4b/`. It contains the synthetic `data/library.sqlite3` and the exact edition runtime cache. Screenshots and independent review records are in the project folder. [Reviewer fixture](reviewer-seed.json)

Signed by the independent Local REVIEWER on 2026-12-11.

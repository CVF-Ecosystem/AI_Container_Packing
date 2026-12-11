# Independent installed review — D11 Windows readiness

Risk: R2
Worker: Local D11 implementation and packaging workers
Reviewer: Independent Local REVIEWER. Candidate Windows x64 `1.5.0-rc.1`, setup SHA-256 `03f762a7652e8415c84b0f79c62d607257027916c771799224565e6cb51d4d4a`, installed executable SHA-256 `d3078eb0c8db3d932e3623533dace373ed43c3de9c479d78666cf10f4c780c46`. The Start shortcut `Container Lab - Kiem tra` launched that executable against isolated synthetic libraries. [Exact installed identity](installed-package.json)

Disposition: **Local readiness remains open.** The exact candidate's accessibility controls, installed local behavior, preserved workbook sources and render-model timing are evidenced. Normal foreground app client pixels were blank below the title when captured from the same desktop with a working Windows Settings control image. Treat this as a blocking visual observation until diagnosed. Windows on this host also did not sustain the required 1366×768 at 150% scaling.

| Criterion | Bounded independent disposition |
| --- | --- |
| R01 | **PASS on this development host.** Verified installed lineage to 665 payload files, 23 source inputs and 15 earlier artifacts, normal Start and native result entry. The exact installed backend reopens a compatible earlier library, preserves all three archived workbooks, merges a new lot alongside a receiver lot and rejects malformed transfer, with 3 lots, 6 versions and 3 runs after recovery. D6–D10 app, shortcut and available live database/WAL hashes match before/after. Separate standard-account and disconnected clean-OS evidence stays open. [Exact manifest](installed-package.json) · [Earlier editions before](prior-editions-before.json) · [Earlier editions after](prior-editions-after.json) · [Recovery and historical results](regression/installed-regression.json) |
| R02 | **OPEN.** Five standard-palette display profiles and one high-contrast profile passed the enabled-control, keyboard, layout-bounds, search/filter, selected-detail, fallback and focus-retention checks. Windows did not offer 150% at 1366×768. Enabling 150% first at 1920×1080 and lowering physical resolution reverted the launched app to 120 DPI. Direct capture of the standard and high-contrast results yielded blank client content below the native title. [Measured profiles and native events](independent-display-matrix.json) · [150% alternate route](independent-display-150-retry.json) · [Compositor control run](foreground-compositor.json) |
| R03 | **Thresholds met for instrumented timing. Foreground animation still open.** D11 measured 3.485 s solver, 1.161 s saved-run read, 2.325 s until selectable control, 74.7 ms for selection, and 41.5 ms for yaw acknowledgment. At 1×, its progress control advanced twice in the first two seconds. D7 and D11 reopened the same 99/100 saved source with 84 elevated pieces, matched the XLSX rows, and preserved the selected UID/300 mm/support through orthographic view. The hidden exact-WPF raster returned moving carton pixels in both modes, with 32/1.93 s orbit, 42/1.91 s top and 17/1.93 s for D7. These observations identify model rendering and interaction response. Direct foreground samples do not establish normal visible animation on this host. [Timings, source and raster scope](performance.md) |
| R04 | **PASS for finite installed regressions.** The normal Start window cancelled a live solver and preserved exact old draft and run fingerprints. Runtime returned one timeout with a checked 31/90 candidate and export, and a separate timeout and completed unavailable case with export withheld. Native same-lot A/B exercised wide/narrow selection, full/partial/unavailable outcomes, separate exports with exact source rows, and source invariance. Earlier environmental requirements and field acceptance remain separate. [Native cancellation](installed-cancel.json) · [Installed lifecycle](regression/installed-regression.json) · [Native comparison](independent-window.json) · [Both XLSX readbacks](independent-readback.json) |

## Physical display and focus

The Windows monitor reported the settings below at 60 Hz. Pixels and window DIPs were independently read via Windows; the taskbar consumes the difference between physical display height and work-area height. The layout column describes UI Automation bounds.

| Physical display | Scale and DPI | Work area (px) | App client (DIP) | Observed structure |
| --- | --- | --- | --- | --- |
| 1366×768 | 100%, 96 DPI | 1366×720 | 1366×697 | Split |
| 1366×768 | 125%, 120 DPI | 1366×708 | 1092.8×543.2 | Stacked |
| 1366×768 | 150% requested | — | — | System won’t retain 144 DPI in this mode |
| 1920×1080 | 100%, 96 DPI | 1920×1032 | 1920×1009 | Split |
| 1920×1080 | 125%, 120 DPI | 1920×1020 | 1536×792.8 | Split |
| 1920×1080 | 150%, 144 DPI | 1920×1008 | 1280×649.33 | Split |
| 1366×768, high contrast | 125%, 120 DPI | 1366×708 | 1092.8×543.2 | Stacked |

For all six measured profiles, the keyboard went from Back through Compare, Export, Play, Previous and Next. Search tabbed to its filter. Searching by UID found one source row and searching by SKU found all five. Filtering to unplaced carton rows left the selected carton details available alongside a hidden-by-filter message and left the 5/5 saved result unchanged. Top projection retained the result identity and the selected dimensions, mass, required status, orientation and 300 mm height on its exact supporting carton. Returning from comparison focused its launch control again. [Raw native evidence](independent-display-matrix.json) · [Fixture source, UID and workbook digest](matrix-seed.json)

The Windows Display Settings control produced readable screen pixels. The exact D11 library and editor captures from their separate UI Automation screens are byte-identical and show a blank client area. Result captures also show absent client content in normal and high contrast, although native chrome honors the contrast theme. [Foreground library](foreground-library.png) · [Foreground editor](foreground-editor.png) · [Standard result](matrix-1366x768-100.png) · [High-contrast result](matrix-1366x768-125-contrast.png)

The original active 1920×1200 at 60 Hz, 125% and standard contrast were restored, with off flags 126. Windows retained an inactive scheme name `High Contrast Black` where the original native read was empty. No account, driver or private registry operation was performed. The isolated reviewer library `%LOCALAPPDATA%/ContainerLabDesktop-D11/test-libraries/2103ac87f3994c93bd6709bc27460b18/` remains. Earlier isolated test files are listed separately. [Restoration readback](foreground-compositor.json) · [Test file locations](local-test-files.md)

The required independent visible check needs a normal Start launch with readable pixels, plus actual 1366×768 at 144 DPI on a Windows host/display that supports this mode. Preserve distinct earlier D6 R06, D5 B07, D1 environment and M3 field acceptance obligations. No freeze, commit, release or provider action was taken in this review.

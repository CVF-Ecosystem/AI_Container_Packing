# Supplemental D11 rc.2 package, recovery and solver replay

Risk: R2
Worker: Local installed regression worker
Reviewer: Independent Local REVIEWER

The exact Windows x64 1.5.0-rc.2 installed app SHA-256 was `66fbad4475e89c53ae4dfc46f2b07d78b042348578574a6541edb92b106d1ed4`, from setup `a08b8c64c8bbe6f6289cf5a5c0b6bbca4b96b33e247fafd791d6c5ef715da7a9`. Package readback repeated all 665 embedded and installed members, 23 build inputs, six frozen rc.1 files, and the exact Start shortcut destination. This verification modified the test runners only. [Package readback](regression/installed-package.json)

- **Transfer and recovery.** The archived transfer fixture arrived with exact records. A duplicate import was skipped. Additive recovery inserted one lot and kept the unrelated receiver lot; the resulting database held three lots, six input versions, and three saved runs. A repeated restore inserted zero and skipped two. A malformed backup left the receiver unchanged. Three transferred and three recovered historical Excel files matched the source data. [Installed recovery and lifecycle](regression/installed-regression.json)
- **Real cancellation.** From **Container Lab - Kiem tra RC2** the test opened the synthetic lot, started a native solve, observed solver PID 8944, and clicked Cancel. The process exited, the status confirmed the stop, and draft revision 3, the saved run ID and the history digest were identical before and after. Its separate `ContainerLabDesktop-D11-RC2/test-libraries/a8b172f52e35448ca0262813080213f4` folder remains available under `%LOCALAPPDATA%`. The regular RC2 library was absent after the test. [Native cancellation](installed-cancel.json)
- **Native deadlines and export.** The 16.531-second run timed out with a checked 31/90 result and exported the selected source correctly. A separate 16.453-second run timed out without a plan and refused export. A completed run without a checked plan also refused export. The replay additionally verified 2/4 partial, 4/4 and 5/5 full versions, their Excel files, and rejection of a wrong lot/run pairing. The project-local recovery and solver scratch folder was removed. [Installed lifecycle evidence](regression/installed-regression.json)

These observations apply to the existing development-host installer and synthetic data. Physical 1366 × 768 at 150%, earlier environment remainders and prior candidate evidence remain separately recorded. [Independent compact review](independent-review.md)

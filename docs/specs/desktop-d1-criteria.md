# Desktop D1 criteria

The owner authorizes the first native Windows desktop milestone. The existing reviewed native solver and validator remain authoritative; reuse their existing packaging rather than inventing a solver. D2–D6 and M3 field evidence remain open. Source: `docs/roadmaps/LO_TRINH_UNG_DUNG_WINDOWS.md` and reviewed local package SHA `98011e46c562c88beeaf3bce6d5adbee8eb53e3e4d6c1b3f75ccb4c5a11d1fdf`.

## Desktop D1 acceptance criteria

| ID | Required result |
| --- | --- |
| D01 | Native WPF window compiled with the installed .NET Framework compiler, with a named lot create/save/open workflow; no browser or console window launched by normal use. |
| D02 | Run the real existing solver and independent validator for the actual five-carton synthetic lot; display validated 5/5 and 54 kg from the run, not constants; reject failure without stale success. |
| D03 | Save a named lot and its actual validated run; close and reopen the application and recover that same named lot and result. |
| D04 | Provide reproducible per-user Windows installation and Start shortcut for a standard, medium-integrity account, without elevation; verify launch, taskbar and child process cleanup on exit. |
| D05 | Verify installation and complete named-lot workflow without external calls, on a proven isolated network if available. Do not disable host networking; if full OS isolation is unavailable, record this as UNOBSERVED and hold the offline acceptance claim. Preserve scoped test artifacts and clean only identified D1 test artifacts. |
| D06 | Record exact build/package hashes, source identity, commands, screenshots or equivalent observed UI evidence, test results, defects and independent review. Separate D1 outcome from D2–D6, second-host and field acceptance. |

## Development application

Pinned Core `0daaeb87f48f6599177a0a0b7b35ae61cf378623`, project policy R2 ceiling and live provider evidence for governance claims remain the common baseline. The installed Framework compiler, existing local solver, validator and runtime are native capabilities; D1 adds a desktop bridge and package only. Supplemental active pack is operator-local at source `0d4a897c0`, separate from the project pin; CORE_ONLY activation uses pinned Core. D01/D03 prevent confusing named lots and stale data: implementation worker verifies create/save/reopen. D02 prevents fabricated successful results: worker captures real native output and validation; independent reviewer checks source and result. D04/D05 protect per-user install and offline behavior: worker documents account, paths, process cleanup and actual isolation; reviewer checks evidence and scope. D06 binds exact deliverable and unresolved limits. The development team owns usable workflow acceptance, not the operator's technical QA.

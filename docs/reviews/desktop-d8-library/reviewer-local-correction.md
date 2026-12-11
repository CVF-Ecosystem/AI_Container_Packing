# D8 library opening availability correction

Risk: R2
Worker: Local D8 library implementation and packaging workers (candidate under review)
Reviewer: Independent Local REVIEWER assigned to D8 Windows library and navigation

On the installed D8 candidate with app SHA-256 `28b5d8879e6bb40153ebb95e719586b2e3e74bb6d3ea69f4cf7e61d25088abc4`, a rapid return to the library after changing lots exposed an enabled **Mở lô** button while the editor still loaded another lot. Clicking it left the old lot open with no prompt or status change. The older exact candidate also reproduced the same rapid-navigation observation after the save had already persisted a new revision. The saved draft was present as revision 5 with payload `987.000` in SQLite. The risk concerns next navigation, rather than the persisted record.

Source tracing tied the effect to the existing `busy || cargoLoading` guard in `OpenSelectedLot` and the missing matching button/list availability rule. The reviewer applied a localized correction. The D8-only button and its list now follow the same readiness guard in `SetEnabled` and the existing `LoadCargo` completion restores availability. The list covers both Enter and double-click. The Objective, design, paths, authority, external effects and commit owner all stay within the same exact packet. All six unchanged checks and `evidenceDetermined` are YES. No worker redispatch was required for this correction. The exact new package is subject to replay before acceptance.

- Mutation paths: `desktop/d8/LibraryWorkspace.cs`, `desktop/d2/Desktop.cs` with `DESKTOP_D8` guard, and this scope record.
- Reverification: observe the opening control/list unavailable while cargo loads, ordinary same-window navigation after readiness, and prior-edition hashes. Reuse applicable earlier fixture and lifecycle checks on the successor.

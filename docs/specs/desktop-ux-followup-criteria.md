# Windows workspace redesign follow-up

This is design preparation for the owner-approved [Windows roadmap](../roadmaps/THIET_KE_LAI_UI_UX_WINDOWS.md). The active [D7 result action](../work_orders/desktop-d7-result.md) retains its exact scope. These criteria grant no current dispatch or new effects. After independent D7 review, the orchestrator selects and admits the next action. Reuse the validated D6/D7 data and release inputs, packaged native WPF runtime and installed test tools. Local development evidence uses synthetic inputs. The team owns the checks, including the baseline and recovery observations. User feedback follows internally usable delivery.

## U2 library and navigation acceptance criteria

| ID | Development-owned observable result |
| --- | --- |
| L01 | The installed app starts at **Thư viện lô**, with **Tạo lô** as the main action in an empty library. Creating a lot opens its editor. The app keeps clearly distinct empty-library and no-matching-search states. Clearing an unmatched filter returns focus to search, while refresh preserves selected lot by stored ID if it still exists. |
| L02 | Open an existing lot from the keyboard, traverse editor and a saved result inside the same window, and return to the prior lot, selected history entry and draft. When edits are unsaved, switching lots offers **Lưu**, **Bỏ thay đổi**, or **Quay lại**. Abandoning navigation leaves the draft intact, save publishes a new revision through the existing save path and failure retains the draft. |
| L03 | Find and use local transfer, backup, restore and support from the library through their current implementations. On the new edition's isolated installed library, read a preserved D6 fixture, transfer a lot and read back source-matched history from an additive recovery. Confirm that the previous D6 installation and data are unchanged. |

## U3 cargo entry acceptance criteria

| ID | Development-owned observable result |
| --- | --- |
| C01 | From a newly created lot, use only the keyboard to identify container type and payload with their units, add or paste cargo, mark required items, validate, save, calculate and inspect the exact saved result. Preserve existing supported CSV, XLSX and paste workflows and accepted decimal/dimension modes. |
| C02 | Import through a labeled **Chọn tệp** action and show the selected file's name. Feed a supported spreadsheet containing an invalid value in a middle row. Show the affected row, field, value or expected format as available, then focus the first fixable field. Keep the old dataset and revision unchanged on parse, validation and conflict errors. Validate the corrected export-free round trip from the same installed editor. |
| C03 | Use the existing validation and save path for a batch change. If implementing one-step undo for the current draft, prove correct boundaries for paste, import, manual edits and save, including failure and undo isolation across lots. Demonstrate opening an earlier D7/D6 run and verify the current editor never changes its provenance, placed values or exported workbook. |

## U4 comparison remainder acceptance criteria

| ID | Development-owned observable result |
| --- | --- |
| A01 | Within an opened lot, select two immutable runs by date and exact revision. Show each version and outcome separately, align shared UIDs exactly and distinguish a missing UID, unplaced UID and unavailable plan. Describe boolean state changes in ordinary Vietnamese. Reject cross-lot or stale responses without substituting another result. |
| A02 | In a wide window keep reference direction and view settings synchronized across two visible plans. At narrow width switch A/B within the same workspace, preserve the common camera controls and selected UID when it exists and explain when it is absent. Respect partial, timeout, no-plan and model-safety disclosure for each run. |
| A03 | From the installed app, export each side independently after switching focus and resizing. Match workbook identity, version, hash and per-UID outcome, position, dimensions and orientation against each saved source. Keep the other original workbook unchanged. |

## U5 installed readiness acceptance criteria

| ID | Development-owned observable result |
| --- | --- |
| R01 | Bind the exact Windows x64 candidate, package manifest, source inputs, Start target and actual installed app. Exercise normal fresh install and supported entry points. Reopen an earlier compatible library and verify data and exact-run workbook parity through supported transfer/recovery. Record which installation, standard-account and disconnected-network claims the evidence actually covers. |
| R02 | Independently check usability with system work area at 1366×768 and 1920×1080 across supported scaling profiles. Record actual client width and height in device-independent pixels, active DPI and taskbar constraints, layout and visible controls, keyboard order, focus restoration, high-contrast state and 2D fallback. Record and resolve skipped mandatory cases before internal readiness. |
| R03 | Measure time to usable result, selection latency and view/playback performance on a representative 100-carton saved run including packed, omitted and layered cases, with system configuration and rendering capability. Compare to D7 evidence. Set and record finite thresholds from the prototype before execution, with distinct local backend and view times. Where full free orbit was deferred, close its approved behavior and compare to projected/degraded display under the same UID, snapshot and Excel checks. |
| R04 | Replay D1–D7 routes relevant to this edition, including cancel, timeout, no-plan, compare and export. Preserve past evidence and report failures, applicability and unverified conditions. Independent reviewed installed results and acceptable remaining scope precede feedback. D1/D5/D6 historical environment criteria retain separate verdicts. |

## Planned action order and ownership

1. **Library and navigation**. L01–L03. Local Windows UI and replay workers using the current application shell, library commands, transfer/support surfaces, isolated package and synthetic evidence. Stop on draft loss, wrong lot/version or prior-release side effects. Review installed flow before moving to cargo entry.
2. **Cargo entry**. C01–C03. Local Windows editor and replay workers, existing parser/validation and workbook contracts. Stop on atomicity failure, weakened validation or data drift. Select whether undo has implementation scope in the exact cargo action.
3. **Comparison**. A01–A03. Local results worker after usable saved-result and editor flows, exact per-side snapshot and export evidence. Stop on identity confusion, status misstatement or accidental cross-lot selection.
4. **Installed verification and remaining checks**. R01–R04. Local packaging and test workers produce exact observations, with separate independent reviewer and an explicitly owned receiver when needed. Stop on release blockers. Deliver development-owned evidence before any field evaluation or user feedback.

The Local orchestrator and independent reviewer are accountable for pending work across these outcomes. Exact packets should pin no more than one selected action at a time, with separate section hashes and a reviewable budget and mutation surface. Any action to publish, deploy, move real cargo records or add a provider needs an applicable existing grant before proceeding.

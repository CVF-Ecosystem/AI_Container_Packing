# XLSX review export and Windows offline delivery

Sources: [A14–A16/A19 acceptance](../../reference/handoff-v4.3.1/02_ACCEPTANCE_AND_PILOT.md), [field review sheet §6](../../reference/handoff-v4.3.1/06_MEASUREMENT_AND_FIELD_REVIEW.md), [safe export](../../reference/handoff-v4.3.1/08_IMPORT_EXPORT_AND_UPDATE_SAFETY.md) and prior [dimension profile review](../reviews/dimension-profile/independent-review.md). Local team owns technical readiness before asking the operator to test. An operator-approved future real job, on-site observation or M3 pilot is not a prerequisite to internal readiness. No present field or certified loading claim is made.

## XLSX export and offline delivery acceptance criteria

Two independently reviewable tracks share one integrated result: a source-bound workbook for a selected validated Plan, and a local Windows x64 package that operates without this repository or ambient Python once prepared. Completion requires both tracks and the integrated extracted-package workflow. Synthetic data establishes finite internal readiness, never real equipment validation or M3 field-pilot acceptance.

| ID | Required result |
| --- | --- |
| E01 | Produce an XLSX workbook from the selected frozen Job/Run/Plan with a Summary and per-target-UID review rows. Include source refs/hash, goal/checks, units, placed/unplaced, body dimensions, orientation, coordinates, SKU/lot and mass; review status, time, note and reviewer are blank editable observations. |
| E02 | XLSX uses explicit safe literal text for identifiers, including leading zeros and formula-like labels, has no executable formulas/macros/external links, and matches JSON/CSV business data and placed/unplaced counts; review edits never mutate source snapshot. |
| E03 | A packaged local Windows x64 build includes the approved runtime and solver with traceable artifact/version/hash and licenses or explicitly discloses installed prerequisite; user starts it from an extracted non-ASCII path without repository, ambient Python, model/account, external network or administrative steps. |
| E04 | In a clean extracted package with controlled minimal PATH and network disabled, demonstrate user entry/import, validated solve, replay, JSON/CSV/XLSX export, reopen, cancel and timeout/error disclosure; record executable identity, dependencies, startup, writable persistent storage and stop/recovery. Do not imply a clean operating system or other Windows versions were tested. |
| E05 | The development team completes finite internal readiness using representative workload, exact commands/results, source/packaged hashes, honest untested items, desktop/phone same-workflow screenshots and independent review. M3 field observation remains a later separate event. |


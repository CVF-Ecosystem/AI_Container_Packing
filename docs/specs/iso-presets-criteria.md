# ISO container preset integration criteria

Finite offline extension of the prior reviewed one-container synthetic integration. Source: [ISO 668:2020, Table 3](https://cdn.standards.iteh.ai/samples/76912/7354663676144f8ab1a7b57cb573b0a6/ISO-668-2020.pdf#page=10). This reference supplies minimum internal and door sizes, not actual equipment measurement, payload capacity, or loading-path certification. The operator remains responsible for providing the payload; equipment-specific dimensions and physical acceptance remain outside this slice. Review the source and semantics before dispatch.

## ISO preset integration criteria

The inherited source is ISO 668:2020 Table 3 minimum interior dimensions, not a measured or exact carrier container. For the labels 20DC, 40DC, 40HC and 45HC respectively, the minimum interior L/W/H values in mm are 5867/2330/2350, 11998/2330/2350, 11998/2330/2655 and 13542/2330/2655. Minimum door width is 2286 mm and height is 2261 mm for DC and 2566 mm for HC. A generic size label is not an ISO equipment type code. No preset supplies a payload; the operator must enter a positive payload in kg for each new Job. Defaults must not imply verified equipment or a checked door route.

| ID | Required result |
| --- | --- |
| C01 | Offer the four named size presets with the declared minimum geometry and provenance; identify assumptions and unmeasured container status, distinguish size labels from equipment type codes, and require explicit positive per-Job payload with no value prefilled. |
| C02 | Construct a new frozen Job revision and run the actual pinned solver on one selected container and the five existing synthetic cartons; capture fresh source, dimensions, options and result. The search does not force a particular stack or reuse a previous candidate. |
| C03 | Independently validate required UID accounting, supported geometry, orientation, payload, support and strength against the frozen selected Job and final result; missing, invalid or insufficient payload must not become a successful all-fit result or an unsupported proof of infeasibility. |
| C04 | Viewer, controls, JSON and CSV use the selected run's dynamic container dimensions, count, positions and identity; switching presets or payload invalidates the active result and preserves historical snapshots. Path animation remains explicitly unverified. |
| C05 | Export, restart and reopen each new snapshot from its original recorded configuration; the reviewed earlier five-carton synthetic snapshot still opens on the same installation. Reject modified, malformed, unsupported or mismatched inputs and retain explicit failures. |
| C06 | Verify all four presets and blank, invalid and low payload cases through the real local workflow, including independent source/geometry evidence, supported orientations, exports/reopen, prior snapshot and desktop/phone visuals; record exact commands, outcomes and scope limits. |


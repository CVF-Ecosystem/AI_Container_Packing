# Independent M1 activation review

**Decision.** Accept the controls and bounded scope of the exact acquisition packet and the exact offline probe packet. The operator approved this wheel's public acquisition, hash verification, project-local installation and synthetic native run. The activation comparison and pre-dispatch checks bind these actions separately.

| Packet | Selected criteria | Raw SHA-256 |
| --- | --- | --- |
| [Acquisition](../../../work_orders/m1-wheel-acquisition.md) | A01, A02 | `81d2bf058c06128dd0e5c0027ec7e0da04c4e03a864dcb3ae40eeab6e2acea8f` |
| [Offline native probe](../../../work_orders/m1-native-probe.md) | P01, P02, P03 | `38836cddaa9cec42cbe79e171f332838f928062184245f8f9a146154f4d7bdde` |

- Acquisition is limited to the public, fixed-version metadata and selected wheel, digest comparison, local runtime paths and the isolated offline no-dependency installation. Acquisition evidence and installed native binary identity must return for independent assessment.
- Native execution is conditional on that reviewed acquisition success. The probe is limited to the immutable synthetic Job and independently checked final output. The prior reference witness remains separate.
- INST, CONT, RANGE, APPL and COV passed for the explicit packets in the [pre-assessment output](before-stdout.json). [Configured command](invocation-before.txt) and [machine receipt](before/pre-dispatch.json) are retained. ACT correctly reported ACT_ACTION_MISSING before the new entries were bound.
- ROUTE is NOT_APPLICABLE_WITH_EVIDENCE for both bounded verification packets. The trusted runner evaluated applicability and saw no dispatchKind. Neither action is a repair or return for REWORK.
- Supplemental assessment remains HELD and NOT_INSPECTED under CORE_ONLY. Acquisition uses only independently authorized upstream public wheel data and pinned Core tooling. The probe uses only the project-local fixture, the reviewed environment and pinned Core tooling. Neither action depends on an operator-local pack.
- The [previous intake activation receipt](previous-intake-receipt.json) is retained byte-for-byte with raw SHA-256 `f4e8dd500b22b072145e1e1dac7126a4bfa763fc3ce9b0589f3591dba8874d59`. The original action and its evidence remain in the extended activation receipt.

This review addresses action admission. Acquisition, native search, product behavior and field acceptance require their own observed evidence.

Signed in text, /s/ Sol, independent Local REVIEWER, 2026-12-10.

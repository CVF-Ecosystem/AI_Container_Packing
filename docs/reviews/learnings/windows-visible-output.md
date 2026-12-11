# Check the ordinary installed window when accepting desktop rendering

Status: CANDIDATE
Source project: AI_Container_Packing_MVP
Source revision: f3478328b6ea8c1e7d136786936a317a69aa6db2 plus the locally reviewed D11 sources bound in the installed manifest
Updated: 2026-12-11

## Trigger and observation

Use this finding when accepting an interactive Windows scene or investigating an empty client area. On the first D11 installation, UI Automation reported the correct selected carton, immutable run, geometry and a functioning timeline. A separate WPF raster contained moving cartons. A capture of the ordinary Start-launched window showed empty space beneath the title bar, including in the library. The same capture method rendered Windows Settings. The visual and accessibility observations measured different parts of the application.

## Evidence and action

The two diagnostic runs loaded the same installed WPF assembly and synthetic library. The default rendering path showed a white client, while process-only software rendering displayed the library. The independent reviewer applied the local startup correction. A subsequent actual high-contrast screenshot exposed a separate foreground/background mismatch. The final package pairs system colors in the result and comparison surfaces. Foreground captures from the final application show body pixels changing in both camera modes on the same saved 100-unit run. [Diagnostic window pair and correction](../desktop-d11-readiness/reviewer-local-render-repair.md) · [Contrast correction](../desktop-d11-readiness/reviewer-local-contrast-repair.md) · [Final ordinary window](../desktop-d11-readiness/D11-dense-0.png) · [Exact evidence](../desktop-d11-readiness/performance.md)

## Parent value and feedback

The existing desktop UI guidance already calls for visual review. A concrete addition would distinguish accessibility-tree assertions, offscreen model raster and the final visible client. When the last two disagree, capture an unrelated standard window to check the capture method, keep compiler and input identities fixed, and change only the rendering mode for the causal check. Repeat at least one high-contrast capture on the installed successor. The parent reviewer can assess duplication with the desktop section of the frontend UI package.

| Boundary | State |
| --- | --- |
| Project finding and application | Reproduced and corrected on the tested Windows host |
| Parent value and deduplication | Pending parent assessment |
| Parent implementation | No change submitted to Core |
| Returned change and project adoption | No returned version received |

The result establishes the visible behavior on this host. Application-specific software rendering is the local remedy. The proposed reusable guidance concerns evidence collection. [Generated local intake](../../learning_intake/windows-visible-output.intake.json)

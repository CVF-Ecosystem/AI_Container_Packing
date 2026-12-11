# D11 reviewer-local visible Windows client repair

During exact installed review, ordinary D11 Start returned a normal native title bar with a blank WPF client in the library, editor and result views. The library and editor captures were byte-identical despite different Automation elements. Windows Settings painted on the same desktop and capture route. The installed WPF assembly, exact existing app source and same synthetic library were then held constant in a foreground harness. Default rendering sampled one white client color, and process-forced software rendering sampled 589 colors and revealed the library controls. [Independent before review](pre-software-fix/independent-review.md) · [Controlled native default](window-default.png) · [Controlled native software](window-software.png) · [Comparison harness](ProbeWindowRendering.cs)

The independent reviewer made the evidence-determined correction in `desktop/d2/Desktop.cs`: only the D11 build selects `RenderOptions.ProcessRenderMode = RenderMode.SoftwareOnly` immediately before the WPF application and window start. It is a setting on that process, with no system graphics setting, driver, user setting, package scope, stored data or prior-edition program changed. No external or commit effects. The exact successor requires ordinary Start visual and timing replay before acceptance.

| Repair admission fact | Decision |
| --- | --- |
| reviewerLocalRepairBasis | The same app renders normally only with a process-scoped software setting on this host; the accepted native layout/readability goal already requires ordinary visible rendering. |
| unchangedObjective | YES |
| unchangedDesign | YES |
| unchangedPaths | YES |
| unchangedAuthority | YES |
| unchangedEffects | YES |
| unchangedCommitOwner | YES |
| evidenceDetermined | YES |

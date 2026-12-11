# D11 high-contrast and initial stacked-view correction

The first software-rendering successor `381ef89665d7e961aab034b0355398ff877b0c8e38a3959282325c3a1ebbffd7` visibly painted the real foreground result. At 1366×768 and 125% with actual Windows high contrast on, the result heading, summary, saved-source notice, scene and search captions inherited white text over the pale application background. The chart, grid and native controls had separate dark backgrounds. The normal-palette compact and 1366×768/125% result also initially scrolled to the cargo grid when selecting the last replay item, placing playback controls and their warning above the visible body. [Native high-contrast finding](pre-contrast-fix/matrix-1366x768-125-contrast-initial.png) · [Native stacked start](pre-contrast-fix/matrix-1366x768-125-initial.png)

The local reviewer paired system window background and text resources for the active D11 saved-result and comparison surfaces, applied a matching system palette to their diagram outlines and comparison cargo markers, and added a single initial scroll-to-top for stacked results. Later user scroll, selected cargo, result source and comparison return keep existing behavior. The normal palette and D10 or earlier compiled paths retain their original values. Scope remains the admitted native result readability action.

The actual WPF canvas is focusable and participates in tab navigation. It has no AutomationPeer, so a cross-process Automation lookup did not confirm canvas focus. The final replay uses actual keyboard navigation and activation of the scene's camera actions, and verifies keyboard navigation into the cargo list/search/filter as separate controls.

| Repair admission fact | Decision |
| --- | --- |
| reviewerLocalRepairBasis | Captured exact normal Start foreground pixels expose the contrast and initial stacked-scroll defects. The user-visible behavior, acceptance and location of these two corrections are already bounded. |
| unchangedObjective | YES |
| unchangedDesign | YES |
| unchangedPaths | YES |
| unchangedAuthority | YES |
| unchangedEffects | YES |
| unchangedCommitOwner | YES |
| evidenceDetermined | YES |

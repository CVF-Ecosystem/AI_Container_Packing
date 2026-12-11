# Independent local Windows handover decision

Risk: R2
Worker: Local D11 implementation, packaging and verification workers
Reviewer: Independent Local REVIEWER

**Accept local handover of the exact Windows 1.5.0-rc.2 application and its synthetic 20DC sample on the development machine.** The owner requested using the existing monitor with a window or Docker instead of sourcing a second display and then requested completion after the remaining checks were disclosed. Those directions authorize delivery on the existing machine using the measured window alternative. The exact build has independently reviewed compact first-open at 120 and 144 DPI, wide and high-contrast views, keyboard access, saved-result playback, comparison and Excel. The same build also has local recovery, cancellation and timeout evidence. [Exact package](installed-package.json) · [Compact review](independent-review.md) · [Supplemental review](supplemental-review.md) · [Local sample](mo-mau-20dc.md)

**Keep the original R02 physical profile open under the existing product-level U5 acceptance.** The 144-DPI alternative provided a 1366×662 client inside a window on the 1920×1200 display. The recorded physical 1366×768 attempts supplied 120 DPI when 144 was requested. The owner's completion instruction does not expressly revise the physical acceptance requirement. As long as the evidence stays within the measured window profile, record completion for this local handover only and leave the product and U5 conclusions pending. A future task that records a physical pass needs the actual 1366×768 mode at 144 DPI. A product acceptance change would need an affirmative scope decision and prospectively revised criteria while retaining the original open observation. [Existing U5 criteria](../../../specs/desktop-ux-followup-criteria.md#u5-installed-readiness-acceptance-criteria) · [Windows redesign roadmap](../../../roadmaps/THIET_KE_LAI_UI_UX_WINDOWS.md) · [Window sizes and DPI](installed-native.json)

The separate D6 R06 clean/offline installation, D5 B07 clean/offline receiver, D1 environment coverage and M3 field outcome keep their existing ownership and evidence requirements. The local handover grants no public release, deployment or commit. This decision records no application change.

Signed by the independent Local REVIEWER on 2026-12-11.

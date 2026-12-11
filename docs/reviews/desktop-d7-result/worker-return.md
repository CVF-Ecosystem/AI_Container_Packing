# D7 candidate return

Risk: R2
Worker: Local D7 implementation and packaging workers
Reviewer: Independent Local REVIEWER assigned to Desktop D7 saved-result workspace

The development host installed 1.1.0-rc.1. The installed executable resolved from the ASCII Start shortcut matches [build.json](build.json). The first setup attempt extracted the payload but failed to create a Vietnamese filename through WScript Shell COM. The successor uses an ASCII shortcut filename and the Vietnamese description. Setup then exited successfully. The earlier extracted payload remains outside the project under ContainerLabDesktop-D7/app/bf66be8c1e71c0df671b; the final installed payload is under ContainerLabDesktop-D7/app/9289d973856100c4d478.

Source tests ran the exact archived 20DC snapshot through the desktop import and through Excel export. Its stack support and terminal pose match the source. The five-step replay passed the reference replay schema and semantic verifier. The native development runtime regression also rejected cross-lot and cross-input-version result access and no-plan export. [Projection](source-projection.json) · [Regression](selected-run-regression.json)

The role transition hands the exact installed candidate to independent Windows verification. Neither broader roadmap completion nor the D6 second Windows installation is claimed.

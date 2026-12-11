# D7 development-machine files

The installer created the Start shortcut `%APPDATA%/Microsoft/Windows/Start Menu/Programs/Container Lab - Phuong an xep.lnk`. It remains installed.

The D7 extracted app folders under `%LOCALAPPDATA%/ContainerLabDesktop-D7/app/` are `9289d973856100c4d478` (the reviewed release candidate) and `bf66be8c1e71c0df671b` (first setup attempt before the shortcut filename fix). Both remain.

The synthetic test library folders below remain under `%LOCALAPPDATA%/ContainerLabDesktop-D7/test-libraries/`. The tests used separate libraries and closed their application windows.

- `13c96f238abc489ca9a6b6339d555134` · native cancellation
- `1a59d037b3ff449dad3be3639495ce08` · independent installed test
- `75754c8e688d48e1b7ce1ff4723028b5`, `88fbe3b61ac342cbb70603ebc594b41b`, `ba3f731618c5450688f42c638ba7c8d4` · independent harness attempts

Installed [D6 file readback](independent-d6-after.json) matched the before hashes for the Start shortcut, executable, library and installer.

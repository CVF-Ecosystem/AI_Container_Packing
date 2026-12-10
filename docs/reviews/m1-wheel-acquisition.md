# Independent M1 wheel acquisition review

**Accepted. A01 and A02 PASS.** I reviewed the [acquisition record](../../evidence/m1-native-probe/acquisition.json) at raw SHA-256 `615ed3b1792ce7ae09914b2545455aa3fe6c05eedbb6463172e5d1aa6c9c2862` and independently read the artifact and isolated installation. The approved metadata and artifact hosts match the recorded HTTPS request destinations. The digest of the actual wheel matches the digest attributed to PyPI in the saved evidence. The upstream response is represented by the worker's record.

| Criterion | Independent review |
| --- | --- |
| A01 | `packingsolver-0.1.1373-cp312-abi3-win_amd64.whl`, 4576479 bytes, raw SHA-256 `986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3`. Wheel metadata identifies packingsolver 0.1.1373, fontanf/packingsolver, and tag cp312-abi3-win_amd64. Hash reproduced from the local artifact. |
| A02 | Saved commands show project-local CPython 3.13.12 AMD64 and pip 25.3, with isolated installation of that exact local wheel under --no-index and --no-deps. All recorded subprocesses exited 0. The venv excludes system site-packages and its only installed distribution besides pip is packingsolver. Installed distribution metadata matches the wheel. The installed native binary and corresponding wheel entry both hash to `9e3162b29701f5db64cce26d293f3e2b9599d89f9c08f4cff8974ae056f7dc0d`. |

The acquisition prerequisite for the separately admitted offline five-carton probe is satisfied. The pre-dispatch rerun for that exact packet exited 0. The runtime path is `.cvf/runtime/m1-native/venv/Scripts/python.exe`. The native search and independently checked candidate remain to be observed.

Signed in text, /s/ Sol, independent Local REVIEWER, 2026-12-10.

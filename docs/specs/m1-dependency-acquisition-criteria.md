# M1 dependency acquisition

The operator authorized this specific public wheel download, local hash, isolated local installation and native probe. These criteria cover acquisition and installation only. A review and action-bound admission remain required before execution. Published metadata and downloaded bytes being consistent do not independently establish publisher trust or validate solver behavior.

## Dependency acquisition criteria

| ID | Required observation |
| --- | --- |
| A01 | Obtain the CPython 3.13 Windows x64 compatible official packingsolver 0.1.1373 wheel through the public PyPI package metadata and files.pythonhosted.org, recording source URLs, filename, metadata digest and actual local SHA-256; refuse a missing, ambiguous, incompatible or mismatched wheel. |
| A02 | Install only the verified wheel without dependency resolution into an isolated project-local virtual environment; record Python and pip identities, exact commands, exit codes and installed distribution/native binary hashes, or retain a concrete failure. No system-wide installation or solver search is included. |


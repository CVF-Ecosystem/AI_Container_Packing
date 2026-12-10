# Verification on Windows

From the project root, run `python -B docs/reviews/iso-presets/check_flow.py` using the local verification Python with Playwright and Edge installed. For interactive use, open `app/Mo-ung-dung.cmd` and close its console to stop.

Each exported positive Job uses five synthetic cartons, 54 kg total, and a declared test payload of 1000 kg. The 50 kg case has no accepted plan. Each preset supplies minimum interior and door dimensions. The model centers the reference opening laterally and aligns its bottom with the floor. Insertion paths are unverified.

The initial Knapsack trial found no incumbent for these roomy containers. The preset path uses the native BinPacking objective with one available bin and independently checks all five target UIDs. The unused infinite Knapsack bound is represented as a string in exported JSON. Original fixture jobs retain the reviewed Knapsack route.

Desktop and phone screenshots show the same 20DC Job before solving and after all five placements. Previous version screenshots are in `../m1-integration/`.

| File | SHA-256 |
| --- | --- |
| `app/container_app.py` | `f804f07846e349ffdc8a3c7a3dd2e0786e92acb573fa38763fb177d5e55349a5` |
| `app/index.html` | `809a800738a2dd97f32d1f79d34332dd43e73be8b90ebc53835bba575b2d0ab0` |
| `preview/viewer.html` | `7865aa6da59ffaee425ac4eabebc142caf858f4f89ff5566deb5b47de77ea867` |
| `probes/m1_native_probe.py` | `21ff6e09c90acddf2fd7fbc62547082914eab39660700dbf7e26ddbfa4d1aa99` |
| `reference/handoff-v4.3.1/examples/job_stacked_positive.json` | `b63f9bc0a90e30c8c27b4b5364ce8beff509ccad6d6b31a30dc70a5b4f96d338` |
| `docs/reviews/iso-presets/check_flow.py` | `212ed158f48d63d51673a86e138dff4bbde0b223971ca80ebf87a1e3359896c5` |
| `docs/reviews/iso-presets/20DC.json` | `ba6a61ab0be08f42f1b86d8acab7cf64f882afbcb892cc604df972f06e8a10cd` |
| `docs/reviews/iso-presets/40DC.json` | `b4cdf3bbcdc175483bbcb3cc25221a56a26bf8ef9d736d4309f8333c5f03ad62` |
| `docs/reviews/iso-presets/40HC.json` | `3d598205ad7409c6acf295f98178d8ee213b2a3ee55329d6fedc6bcd140e6953` |
| `docs/reviews/iso-presets/45HC.json` | `d5bd265fb8c0c868a90cff3412d30c9e7874b81e714d43b4215cd24179784b95` |

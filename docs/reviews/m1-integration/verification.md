# Local workflow verification

Run from the project root on Windows with the admitted native environment, Microsoft Edge and the local verification Python that includes Playwright.

`python -B docs/reviews/m1-integration/check_flow.py`

The test starts the local application twice per viewport. It compares native placements against the downloaded CSV and reopens exported JSON in the second process. See [run identities and payload outcomes](results.json) and the [desktop JSON export](export.json).

## Tested source files

| File | SHA-256 |
| --- | --- |
| `app/container_app.py` | `a9fcb3a752436be0aa2be79e5b6656c36c2d90d43e9ccb0adef3ab202579ccc3` |
| `app/index.html` | `fdad677a60fc8ce5af7013c8d418fc283ec47bdada69297ab896af5c4d5d6127` |
| `app/Mo-ung-dung.cmd` | `8b414ac4799fef19c93254f844fffdcacee552bcffb7b8306b2f09d4ae1b6977` |
| `preview/viewer.html` | `a5569206e8d3864fdf1718c7450ab32a68da216a010976220e0394f8481cb67a` |
| `probes/m1_native_probe.py` | `21ff6e09c90acddf2fd7fbc62547082914eab39660700dbf7e26ddbfa4d1aa99` |
| `reference/handoff-v4.3.1/qa/check_handoff.py` | `c2f0a931c409288fd1abc1860f171c1f3aa267b7ad4f081f674e76561175d5be` |
| `reference/handoff-v4.3.1/examples/job_stacked_positive.json` | `b63f9bc0a90e30c8c27b4b5364ce8beff509ccad6d6b31a30dc70a5b4f96d338` |
| `docs/reviews/m1-integration/check_flow.py` | `893eecb453aa524668aaf8e40d8ea8bfdd827ba12bcc231595e6b627475efb4e` |

# Checkpoint 222 — app source validation and limits

- App PR: [#70](https://github.com/Persie0/PhotosphereCleanroom/pull/70)
- Tested branch source SHA: `43a710430e472531b109df161eda553e4df13244`
- Squash merge on `main`: `8be4d905a0f02db5759af94122bc765e5ba6ffcf`
- Public workflow: [Playground run 40809003547](https://github.com/Persie0/Playground/actions/runs/40809003547)
- Successful attempt/job: `123235851885` (third attempt)
- Command: `cargo test --locked --lib` with Rust 1.99.1
- Result: **378 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out** (32.03s test execution).
- Token used for private checkout: `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; no private-repository workflow was run.

The first two attempts each passed 377 tests and failed one deterministic
RANSAC-support test whose expected winning mask/refit-difference assertion
belonged to the superseded basis candidate. The test was corrected to
the observed native-SVD model support and the final attempt passed.

**Scope:** Rust library tests only. No Android instrumentation, handset
photo comparison, original whole-estimator execution, full RANSAC sampler
equivalence, source-camera calibration/correction, seam provenance or
large-canvas pixel equality is established by this run.

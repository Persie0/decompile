# Checkpoint 223 — native RANSAC sampler validation

## Public Playground Rust runs

1. [Full Rust run #40810220589](https://github.com/Persie0/Playground/actions/runs/40810220589)
   - Tested source `29adfc63074a94b59b962e67da5cd529baeeadae`
   - `cargo test --locked`, Rust 1.99.1
   - **410 passed, 0 failed; 1 ignored** across library, integration and doctest targets
   - The subsequent changes to the branch were documentation formatting and
     decoupling an old sampled-pair test from its obsolete hardcoded RNG policy.
2. [Final-source library run #40810619025](https://github.com/Persie0/Playground/actions/runs/40810619025)
   - Tested source `6a0fc1c9b939e2780f6fe5e7a8ec80ad8fe2be44`
   - `cargo test --locked --lib`, Rust 1.99.1
   - **380 passed, 0 failed; 1 ignored**
   - Additional subsequent changes were documentation formatting only.

App PR [#71](https://github.com/Persie0/PhotosphereCleanroom/pull/71)
merged as `c7e895c35734cea1964c99aebfe05376f8f9f686`.
Research PR [#34](https://github.com/Persie0/decompile/pull/34)
merged as `4fc4bceb50aee537673496551d2d9178e3bee645`.

The full run and final-source run were executed entirely through the public
`Persie0/Playground` repository, using the configured private-checkout
secret fallback. The original controlled ARM sampler probe is previous
independent research and was **not** re-executed in these CI runs.

## Scope limits

These runs validate regression behavior and Rust compilation, not equality
of original Android libc RNG state, actual original estimator execution,
native refit SVD, live source-camera calibration/correction or true pixel
equality against a device running original Google Camera.

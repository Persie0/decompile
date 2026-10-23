# Photo Sphere 0.8.0 CI and evidence preparation (checkpoint 186)

Prepared local CI workflow and recorder changes only. No remote repository, release, branch, or workflow was modified or triggered. The existing workflow `SOURCE_SHA` pin remains `fd53435c233dd29dc2c3a9fc357940065c39a3fa`, pending the root freeze.

## Workflow changes

`playground/.github/workflows/photosphere-start-pose-parity.yml` now runs three fresh, independent private-wrapper commands in the checked-out engine:

- `cargo test --locked --all-targets` (default; recorder expects 277 tests)
- `cargo test --locked --no-default-features --all-targets` (portable; recorder expects 271 tests)
- `cargo test --locked --features android-jni --all-targets` (JNI; recorder expects 277 tests)

The old reusable Rust-run environment pins and the `reuse_photosphere_rust_validation.py` step were removed. The workflow deletes the three Rust log paths before starting and each wrapper writes its own log in this run's `RUNNER_TEMP`. The workflow title and private preview metadata now refer to 0.8.0. Existing private-token fallback order, Android NDK `27.2.12479018`, Maven mirror setup, both release JNI builds, 16 KB ELF check, camera UI smoke test, emulator connected-test gate, and failure-only private diagnostics remain in place. No public artifact upload step was introduced.

## Recorder changes

`playground/scripts/record_photosphere_start_pose_validation.py` now consumes only `RUNNER_TEMP/parity-rust-{default,portable,jni}.log`, written by this workflow's wrappers. It requires the current run's `GITHUB_RUN_ID`, verifies each mode's test count (277/271/277) and at least 17 successful Cargo test result groups, and checks these regressions in every mode:

- `crop_coverage_tracks_actual_uniform_jpeg_for_ordinary_and_wrapping_crops`
- `source_reducer_matches_direct_native_oracle_fixtures`
- `source_reducer_rejects_invalid_layouts_atomically`
- `partial_panorama_is_cropped_and_gpano_keeps_virtual_sphere_geometry`

It also retains the two internal crop accounting/workspace tests and the existing low-resolution seam-hole, source-pass progress and per-source gamma regressions. Rust test-name matching accepts module-qualified library test names. The unit test allowlist retains first-shutter AE/AWB supported-control and automatic-fallback coverage.

It requires all 14 current immutable-plan, `CoverageOrientationPolicyTest`, and AE/AWB policy methods, including the renamed `versionTwoOrientationOffsetStaysOwnedByTheImmutablePlanAfterFirstSource`, instead of the obsolete orientation test name. It expects 58 JVM and 25 instrumentation cases, requires the packaged UI smoke summary to record exactly two captured sources, retains existing recovery/render/notification/hash checks, and copies all three raw Rust logs into private `docs/validation/private-rust-logs/<run-id>/` alongside generated evidence. The generated report and JSON are `docs/validation/2026-10-22-coverage-workspace.md` and `docs/validation/coverage-workspace-summary.json`; they record the same workflow run as Rust evidence. Diagnostics and raw logs remain in the private source checkout.

## Checks performed

- `py_compile` passed for the recorder, private Rust wrapper, and Android wrapper.
- PyYAML parsed the workflow. Static assertions confirmed exactly three fresh Rust steps, no reuse step or stale reuse environment pins, preserved private token fallback, NDK pin and Maven mirror, and no public artifact upload action.
- Ran the recorder against isolated JVM/instrumentation XML fixtures and fresh mode logs derived from the actual root `rust-default.log`; the portable fixture count was adjusted to 271 while its test output retained the same real cases. It generated the report/JSON, copied raw logs, and recorded 17 suites per mode successfully.

These are preparation/static checks, not a live Cargo/Gradle/emulator run. The report's 277/271/277, 58 and 25 assertions are the requested CI expectations; the workflow run must produce matching evidence before the report can be published. Root owns freezing the source SHA and committing any files.

## Erratum: raw log retention

The recorder check above established that the three fresh Rust logs were read from `RUNNER_TEMP` and passed all assertions, but its statement that they were copied into private evidence was incorrect. It copied them with a `.log` suffix under the engine checkout, where `.gitignore` excludes `*.log`; the run's evidence commit `a45b69fde3d13191bd83bc61feea3877f53c4c0d` therefore contains no raw Rust logs. Run `39763937685` still passed the 277/271/277 Rust, 58 JVM, 25 instrumentation, and two-camera UI/emulator gates, with eight other evidence files retained. See [checkpoint 187 log-retention review](../checkpoint187/ci-log-retention-review.md) for the exact correction. The recorder now copies as `.txt` and checks `git check-ignore` before reporting success. No CI rerun was triggered for this correction.

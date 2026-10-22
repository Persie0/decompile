# CI Rust-evidence reuse and Maven Central retry review

## Result

No concrete blocker found in the same-source Rust reuse gate or the Maven Central init-script mirror. The previously failing public run has usable Rust evidence; its Android step failed on Maven Central HTTP 429 responses, which the new mirror/retry path specifically addresses.

## Evidence checked

- Playground run `39704390980` is workflow head `c0146c441761e51b6fcde9ebfe358b89462edc0c`, the expected `.github/workflows/photosphere-start-pose-parity.yml`, with one job. Its three named Rust steps all completed successfully. The later Android geometry/orientation/progress/lint step failed; native rebuild and downstream Android checks were skipped.
- The workflow at that exact head pins `SOURCE_SHA=fd53435c233dd29dc2c3a9fc357940065c39a3fa` and checks out `Persie0/PhotosphereCleanroom` at the same SHA.
- Private evidence commit `17406e2486f871ef54e00ff01d1db03ecfcba66c` has that exact source as its sole parent. Its changes are all under `docs/validation/runs/39704390980/` and include the three full Rust logs plus the failed Gradle diagnostics.
- I fetched and checked each recorded Rust log: all have 15 `test result: ok` records, zero failed/ignored tests, and include all three regressions named by the gate. Totals are default 272, portable 266, JNI-host 272. The current gate's expected counts match.
- The failed Gradle logs show `repo.maven.apache.org` returning HTTP 429 for Maven Central artifacts, including `com.squareup:javawriter` and `com.google.code.findbugs:jsr305`. The retry helper's `Could not GET` predicate matches these exact diagnostics. The mirror changes only repositories whose host is `repo.maven.apache.org` or `repo1.maven.org`, retaining Google Maven and other repositories.

## Review notes

`reuse_photosphere_rust_validation.py` checks the run head/path, verifies the source pin in the workflow file at that immutable head, requires the three successful Rust steps, binds the evidence branch commit to the requested source parent, limits changed files to the run evidence directory, recomputes each Git blob SHA-1, checks test totals and required regressions, and retains the full logs privately. The gate intentionally permits downstream Android failure because only the three source-pinned Rust steps are reused.

The Gradle init script registers repository rewrites for settings plugin-management repositories, settings dependency repositories, and project buildscript repositories. The Android project currently declares Maven Central in both settings repository blocks; `google()` remains unchanged. The retry helper retries only recognized dependency lookup failures, adds `--refresh-dependencies` for subsequent attempts, and does not retry compile/test failures. This matches the recorded 429 failure mode.

This is a static/read-only review. I did not rerun Gradle or change CI/source files.

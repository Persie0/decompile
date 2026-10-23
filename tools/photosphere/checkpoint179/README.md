# Independent port verification

Independent implementation source64d80e23c38361e176a818bbfa34145714d43f8a, original fixture provenance unchanged from checkpoint178. No Google source/binary is present in the independent implementation.

From PhotosphereCleanroom:

```sh
cargo test --locked --all-targets
cargo test --locked --all-targets --no-default-features
cargo test --locked --all-targets --features android-jni
PHOTOSPHERE_GUIDANCE_BENCH=3000 cargo test --locked --release --lib benchmark_cached_guidance_json_when_requested -- --nocapture
```

Local complete totals259/253/259, zero failed or ignored;45 Kotlin tests. Cache benchmark uses production coverage_guidance=true and the same handler for hits and alternating static key misses. Native signed/byte differential probes remain tools/photosphere/checkpoint178/blend/ with LIGHTCYCLE_ELF set to the verified original. They pass144cases each, scoped to reconstruction kernels.

The source-pinned public build also performs release JNI builds for arm64-v8a/x86_64,16KB checks, Android unit/lint/packaging, actual emulator drawing tests and full packaged camera/recovery/undo/stitch-progress/gallery flow. Run39616414940 passed259/253/259 Rust,45 JVM/22 Android tests, both release ABIs/16KB alignment and the actual two-photo capture/recovery/undo/notification/render/gallery flow. The new corner/edge screenshot was visually inspected; the private0.5 APK and exact digest are recorded in checkpoint179. Private screenshots/APKs/diagnostics must never be uploaded as public Actions artifacts or caches. Finalization now requires exact259/253/259 totals and at least10 Rust result suites for each mode, not merely a zero process exit.

The implementation ledger and reviewer reports are under research/photosphere/checkpoint179/. Failed/inconclusive original-flow experiments remain in checkpoint178 rather than entering production.

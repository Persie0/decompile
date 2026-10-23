# Scoped guidance cache port

Implemented the one-entry target-manager cache in `engine/src/ffi.rs`. The key is exact `to_bits()` geometry inputs, coverage policy, and the full captured-ID sequence. A miss builds and validates a fresh manager before replacing the per-thread entry; failed builds leave the prior entry untouched. Direction, speed, and gate inputs stay live and are evaluated on every call. No global mutex or map was added.

The FFI tests compare complete parsed responses to an uncached reference across stationary repeats, live direction and gate changes, append/undo/non-prefix capture sequences, both coverage policies, changed and restored pitch/FOV, and invalid requests followed by a valid request. A test-only construction count confirms reuse and one-entry replacement behavior. Existing legacy speed and pitch tests remain in the restored full source.

Files changed: `engine/src/ffi.rs`. `change.diff` is the baseline-to-final diff against the SHA-verified baseline `ffi-verified-base.rs` (baseline SHA-256 `7a37146f5122376ebf408379892d5bfc5e7d36d172582b8069564f37744a90ec`). No benchmark executable was retained; a release-only, environment-gated unit test measures the same JSON handler with cache hits and alternating intentional key misses.

Focused conformance command:

```sh
RUSTUP_HOME="$PWD/toolchain/rustup" CARGO_HOME="$PWD/toolchain/cargo" \
  "$PWD/toolchain/cargo/bin/cargo" test --manifest-path engine/Cargo.toml \
  target_guidance_compatibility_tests -- --nocapture
```

Result: **12 passed, 0 failed, 0 ignored**; 210 other library tests were filtered out.

Release benchmark command:

```sh
PHOTOSPHERE_GUIDANCE_BENCH=3000 \
RUSTUP_HOME="$PWD/toolchain/rustup" CARGO_HOME="$PWD/toolchain/cargo" \
  "$PWD/toolchain/cargo/bin/cargo" test --manifest-path engine/Cargo.toml \
  --release --lib benchmark_cached_guidance_json_when_requested -- --nocapture
```

Observed on Linux x86_64 (`rustc 1.99.1`, 9 visible CPUs). The earlier run used the legacy default policy (`coverage_guidance: false`); the refined run sets `coverage_guidance: true`, as the Android capture flow does:

| Policy and request | Cached identical input | Alternating key misses |
|---|---:|---:|
| Legacy, 60° horizontal FOV | 1.1 µs/call | 7.1 µs/call |
| Legacy, 16° horizontal FOV | 3.5 µs/call | 91.7 µs/call |
| Coverage guidance, 60° horizontal FOV | 1.2 µs/call | 11.0 µs/call |
| Coverage guidance, 16° horizontal FOV | 3.8 µs/call | 222.0 µs/call |

Each measurement includes JSON parsing and serialization through the same handler; the miss case alternates two FOV bit patterns. These are local host measurements, not phone performance claims. The narrow-FOV layout is more expensive to build, so its difference is larger.

Before adding cache logic, the new response-conformance tests passed against the uncached handler in the initial focused run. That run used the then-present, truncated source snapshot and had four tests in the module. I did not capture a pre-cache construction-counter result; the final test-only counter demonstrates repeated-request reuse and rebuilds on this implementation.

The full Rust feature matrix was not run here; root owns that verification. The original partial FFI snapshot was truncated during the existing test module, so the final diff and source preserve the SHA-verified full baseline and its original tail.

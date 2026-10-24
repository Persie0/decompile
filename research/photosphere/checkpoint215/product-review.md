# Checkpoint 215 product review

## Verdict

**Pass for the scoped serial adapter and numeric parity evidence; real camera integration remains open.** The updated adapter rejects oversized work before layout checks, grid allocation, callbacks, or output writes. Its tests compare against fixtures produced by executing the hash-pinned native warp and sampler with controlled callback/storage services. The adapter remains private and is not selected by production rendering in this checkpoint.

## Review notes

- **No blocking product defect found in the reviewed scope.** `engine215/src/native_patch_warp.rs:16-149` caps active patch area at 5,000,000 pixels, bounding the grid and per-pixel fallback work; it also rejects source dimensions above `2^24`, preserving exact binary32 maximum-coordinate clamps. Checked dimensions/strides and allocation complete before writes. The work-limit regression verifies the exact error occurs before callback or output mutation (`:262-280`).
- **Native numerical parity is evidenced at the intended boundary.** The original-entry harness in `decompile189/research/photosphere/checkpoint213/native_fast_warp_probe.py` constructs the native mapper (`0x33e930`), calls its serial warp (`0x33ea50`), records the actual point-callback coordinates/order and RGB sampler inputs at `0x116f7c`, and captures padded output. Its Unicorn runtime executes the hash-pinned ELF with only camera-point and storage services controlled. The added `checkpoint215/native_patch_warp_probe.py` extends the oracle for tiny-source clamps and the valid-zero-x, one-pixel case; the checked-in fixtures record ELF SHA-256 `878feb4a…8fd428d1` and entries `0x33e930`, `0x33ea50`, `0x33eda4`, and `0x116f7c`. Rust replays each fixture callback sequence, checks callback exhaustion (thus count/order), and compares complete active RGB output and padding (`engine215/src/native_patch_warp.rs:155-237`). This satisfies numeric grid/sampler parity review; the original ELF is not embedded or executed by the Rust unit test itself.
- **Remaining scope limit: camera identity.** The native oracle deliberately supplies a controlled point callback and storage. It proves the grid/interpolation/sampler behavior for those inputs, not that a particular live camera subtype or device capture produces the same callback values. The adapter explicitly leaves camera selection to its caller, and the live production renderer has not selected this adapter; actual camera integration remains a separate open item.
- **Other requested behavior checks out by source and fixture coverage.** Coverage repair uses longitude-wrap/pole-aware component edges, excludes areas above 1 sr, selects an uncovered max-clearance cell, and retains deterministic index-based IDs (`engine215/src/capture_coverage.rs:83-144`). Photometric work only caches the original 192 longitude `sin_cos` values in the same iteration order; no hybrid gamma gain was enabled (`engine215/src/photometric.rs:605-641`).

## Review limits

I reviewed source, native probe code, and recorded fixture provenance without rerunning tests. The root run reports 356 Rust checks passing; I did not repeat it. The separate native probe run reported exit 0 with 3 cases and 671 samples. Real camera selection and production integration remain open by design.

## Final root verification

Final exact source7de49499b8b3a50a19373c6c0757d48166471e84 passed357 Rust checks and29 Android instrumentation tests, JVM tests/lint, both release JNI builds, APK/instrumentation builds and16KiB ELF alignment. App main307a7502956daca977699de12b2467dd7b63d692 retains all141 tested product blobs withzero differences. Original camera/driver/warp and host coverage probes were rechecked by the root; imported math and controlled callback limitations remain explicit.

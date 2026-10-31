# Checkpoint 234 — native AddImage matcher-width mismatch addressed in live Rust registration

## Source provenance (no new original native execution)

GCam version 8.8.225.510547499.09, APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, ARM64 liblightcycle.so SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The existing [checkpoint 227](../checkpoint227/original-addimage-prefix.md) original-entry probe entered native `AlignmentEstimator::AddImage` and executed the real clone/width-resize methods. In a 3024×4032 portrait case it produced a camera clone of 1600×2133; the input camera was preserved. The four original-source fixture dimensions are retained in app `tests/fixtures/native_addimage_prefix.json`.

The native camera width-only resize computes binary32 `scale = target_width / existing_width` and `height = trunc(existing_height*scale + 0.5)`, except when widths are equal, in which case it preserves the dimensions/intrinsics without normalization. This is the recovered **camera copy geometry**, not a proof of feature-image pixels, corrections, or interpolation.

## Production mismatch and bounded fix

The app's compatibility profile already used `alignment_max_dimension=1600`, but registration resized its **longest image edge** to at most 1600. For the example portrait geometry the host selected 1200×1600 while GCam's AddImage camera selected 1600×2133.

A new explicit `alignment_native_matcher_width` config field now maps the GCam-compatible profile to `Some(1600)`. The app's `build_registration_image` determines the output geometry from the original image dimensions and uses the same binary32 width-to-height arithmetic. The JPEG scaled-IDCT decode budget grows to preserve the target long edge, then the host image resize produces that geometry. The default balanced profile remains unchanged. Both `PhotoSphereSession` incremental alignment and one-shot `stitch_to_jpeg` wire the setting through to feature preparation.

[App implementation branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint234-native-matcher-width) and [app checkpoint documentation](https://github.com/Persie0/PhotosphereCleanroom/blob/parity/checkpoint234-native-matcher-width/docs/validation/checkpoint234-native-matcher-geometry.md). This checkpoint adds no new Unicorn result and intentionally avoids reusing old evidence as a new native execution.

## Verification and remaining native parity dependencies

Four prior original AddImage fixture sizes (identity, 1280 match, 1280 upscale, portrait upscale) are checked in the new Rust regression, as are the no-op width branch and invalid dimensions. Run complete Rust tests only in [public Playground](https://github.com/Persie0/Playground/actions/workflows/photosphere-matcher-width-234.yml); Run [41155254930](https://github.com/Persie0/Playground/actions/runs/41155254930) completed successfully: **419 Rust tests passed, 0 failed, 1 ignored**, tested code commit `a04129d536c28d2ad82245fb0e672deb3d082d5c` under Rust 1.99.1. The subsequent app branch commits modified documentation only. No Android instrumentation or paired real-camera visual acceptance was run for this checkpoint.

Native image buffer ownership and the feature-processing parent at estimator `+0x08` are still missing, as demonstrated by [checkpoint 231](../checkpoint231/feature-entry-handoff.md). Actual decoder scaling, interpolation and returned feature rays have not been compared. The host uses a separate grayscale image resampler and pinhole/FOV projection. No full AddImage/estimator, camera correction, seam and device image parity is claimed. A paired original/host feature-image corpus and calibrated physical source sessions remain required.

**Final post-regression validation:** [public Playground run 41155482479](https://github.com/Persie0/Playground/actions/runs/41155482479) passed **420 Rust tests, 0 failed, 1 ignored** on exact code commit `89f6d149d3ea3d736cfac1f8dc98135025eb0a9d` (Rust 1.99.1). This includes direct registration-image construction and legacy balanced-profile regression. No private Actions used. This is not a paired native-image or Android instrumentation verification.

## Merge status

The matching production change was [PhotosphereCleanroom PR #80](https://github.com/Persie0/PhotosphereCleanroom/pull/80), squash-merged as `5dccadc827eaa815c111cca8cd6494af45ab5c78`. Its tested code revision `89f6d149d3ea3d736cfac1f8dc98135025eb0a9d` differs from the eventual merge commit only through documentation; the production code paths were unchanged.

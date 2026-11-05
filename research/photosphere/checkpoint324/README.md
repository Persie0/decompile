# Checkpoint 324 — original FOV retry wrapper and live Rust session application

## Source-original Google Camera 8.8.225 evidence

Original `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Existing [checkpoint81 evidence](../../../../docs/photosphere/google-camera-photosphere-checkpoint-81-fov-calibration-fallback-seeds.md)
established the fallback sequence **55° → 65° → 45°**, but
these values are *initial guesses* to the original image-pair
alignment estimator, not fixed output FOVs. The original
JNI entry returns an error when all trials fail.

Checkpoint324 independently disassembles original
`0xf1458–0xf14bc` and validates exact float32 MOV
literal encodings:

- `0xf1460` — `0x425c0000` = **55°**;
- `0xf1478` — `0x42820000` = **65°**;
- `0xf14ac` — `0x42340000` = **45°**.

The actual attempts at `0xf1470`, `0xf1488` and
tail `0xf14b8` target native `0xf0fc8`. The first
two test only **bit 0** of the result (native
`TBNZ/TBZ`), while the final attempt is a direct
tail branch to the estimator. The wrapper's full
original instructions and ELF unwind provenance are
captured in `scan_original_fov_retry.py`.

`native_original_fov_retry_wrapper.py` source-executes
the original retry wrapper with the *inner estimator
entry replaced by a RET-only synthetic helper*.
It confirms first-success, second-success,
third-success, all-failure and noncanonical return
status control flow. The original numeric estimator,
image matching, camera distortion/correction and
actual device sources are **not executed**.

## Production app integration

In the PhotosphereCleanroom production app, the
existing `PhotoSphereSession::calibrate_field_of_view`
returned a report but did not update the session.
The new opt-in API `calibrate_and_apply_field_of_view`
applies an accepted result only when the Rust
calibrator reports success. The explicit
`apply_calibrated_field_of_view` also accepts a
caller-trusted calibration.

Both rebuild actual source-camera intrinsics from
the horizontal FOV with the image's width/height,
recompute cached alignment/pyramid edges and
refined poses, and persist updated camera values
through the session manifest. Failed calibration
is a no-op. Incremental graph rebuild is now
transactional, so missing/invalid image decode
does not destroy the existing session.

**Numerical parity is not claimed.** The Rust
estimator uses source-native seed order and
adjacent-pair success gating but its optimizer
arithmetic and camera calibration producer are
not verified 1:1 with original Android GCam.
Default stitching is not changed.

Validation is exclusively through public
`Persie0/Playground` Actions with private read-only
checkouts using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

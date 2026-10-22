# Independent source-pyramid and collapse port

Private application source: `e6ae443ab86b77a5ececd6a8573c2ee0e73b0378`, parent `47ff8006ec2d8fa33f6a54afde9b796f4d0f3782`. Nine changed/new files were downloaded from that immutable commit and byte-verified by recomputing Git blob IDs; see [app-source-readback.json](app-source-readback.json).

## Ported contracts

The owned zero-origin builder keeps a copied signed-byte residual base separately from N signed-level slots, with slot zero absent. The byte-domain base predictor and later i16 reducer have identical rounded results because all positive normalized byte-domain passes remain in 0..255; this bridge is supported by checkpoint 187's 169 paired native shapes. The first prediction is Q7. Byte residuals clamp to ±127; intermediate signed levels subtract the expanded child modulo 2^16. The last signed level remains a prediction.

The raw interpolation helper preserves −32768 and independently cropped right/bottom extents. It shares a checked horizontal scratch allocator with existing inverse-add helpers, whose saturation behavior is unchanged. Full-size conversion/expansion temporaries are released before subsequent levels.

The owned collapse routine descends the signed levels. Alternate mode applies the two ordered native edge passes before every reconstruction. Signed destinations receive the recovered saturated add; the final byte destination uses signed-base/Q7 conversion. Malformed ownership, dimensions, strides, missing levels and short buffers return errors rather than indexing invalid data.

These are isolated crate-private helpers, not a production YUV renderer switch. Android remains 0.8.0. No phone-speed or live-camera improvement is claimed from this port.

## Evidence

| Check | Result |
|---|---|
| Whole original builder fixtures | 9 cases, 3,010 base bytes, 17 signed planes / 1,174 samples exact |
| Full original residual-caller extremes | 12 cases, 531 samples exact; all four right/bottom crop combinations |
| Whole original builder→collapse fixtures | 8 normal/alternate cases, 2,954 output bytes exact |
| Separate live Rust/native comparison | 24 cases over 12 shapes, N2–6; 41,028 output bytes exact |
| Local frozen all-targets matrix | 284 default / 278 portable / 284 JNI; 17 suites per mode, zero failures |
| Formatting and source integrity | Both new modules pass rustfmt; source hashes unchanged throughout final matrix |

The fixture-first builder and collapse assertions each reached an unimplemented stub and failed before implementation. Their RED logs and full local matrix logs stay private. Constant-domain invariants, padding preservation, atomic invalid-layout rejection and malformed-owner checks supplement captured native numbers.

[port-fixture-verification.py](port-fixture-verification.py) reruns eight native oracle/review commands and verifies the numerical app fixtures against whole original outputs. Its [result](port-fixture-verification.json) includes fixture SHA-256 values. [whole-pyramid-differential.py](whole-pyramid-differential.py) compiles the three independent private modules in a temporary driver and compares them directly with original whole callers; the [result](whole-pyramid-differential.json) records each output digest and source-file hashes. That driver imports application modules and does not contain their implementation bodies.

## Correction discovered by independent probing

The early 2D-expansion attribution to `0x3a32a0` alone was too broad. Direct signed-minimum execution shows a sparse horizontal intermediate: populated even rows and cleared interstitial rows. The surrounding `0x3269ac` / `0x32bf50` callers complete interpolation. [Sparse-helper probe](native_expand_extreme_probe.py) and [full residual-caller probe](native_3269ac_extreme_probe.py) preserve the distinction. The independent port implements the complete caller contract, not the sparse helper in isolation.

The original three full-caller extreme cases were expanded to 12 cases covering both axes independently. The numerical bridge still matches the original whole-builder and whole-collapse output.

## Review and retained failures

Root reviewed the final ownership/indexing, rounding/narrowing, saturation, crop extents, checked-size/allocation, byte-domain bridge and isolation boundaries. Luna investigation and the earlier native review supplied independent evidence; the final whole-branch review was completed sequentially after agent usage became unavailable. No independent final-agent approval is claimed.

The first builder-only matrix passed default281 / portable275. Its JNI compile overlapped addition of the deliberate collapse stub and correctly failed on that unimplemented test; it is retained as preliminary evidence and excluded from final-source passing counts. The final matrix reran all three modes after the full implementation was frozen and hashed.

Fresh public CI [39803603034](https://github.com/Persie0/Playground/actions/runs/39803603034), workflow commit `cdc6d5484753b98caab1d065f5abb25c39e79563`, pins the exact private source and verifies strict counts, required regressions and same-run camera evidence. The complete Android/native/camera checks passed; [final validation](validation.md) records fresh58JVM/25Android results, private full logs, unchanged source ancestry and zero public artifacts. It uses the three-secret token fallback, private full `.txt` Rust logs and no public Actions artifacts or new APK release.

## Remaining boundary

Zero-origin synthetic single-channel equality is established for the stated cases. Camera-derived origins, chroma resize footprints, full mapping/accumulation/masks, production mode/cap choices and original-device pixel/sensor/timing comparisons remain unresolved. A final panorama without its capture session cannot close those boundaries.

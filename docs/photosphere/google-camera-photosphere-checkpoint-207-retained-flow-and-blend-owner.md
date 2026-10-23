# Checkpoint 207: retained flow constraints and a complete native blend-owner call

Date:2026-10-23. Target:Google Camera8.8.225.510547499.09. Original ARM64 library SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

App baseline: merged main `a2a521fbb7b48b4038eebe7fc5bd8c378fdc7947`. This continuation restores that source after workspace maintenance, proceeds sequentially, and groups application validation at the end. Exact implementation `a27d6ab7894ff834e4360e19527244d414fecd18` merged to main `3d7e665146abfc22d6775b597b4cbfe7e2ca4e4d` through [app PR10](https://github.com/Persie0/PhotosphereCleanroom/pull/10). Readback found108 implementation blobs equal to the tested checkout.

## Ports into the live flow refinement

Original `0xffab0` copies source point triples and source gradient metadata unchanged for valid samples. Original `0xfdcc0` reads those retained x/y coordinates directly. The app had recomputed Jacobian coordinates from the transformed target ray and read target gradients each iteration. It now retains the source camera-plane point, uses y-up source coordinates, and scales derivatives with the source focal lengths. Target intensities/residuals change while those source constraints remain fixed.

The earlier label “fractional target-gradient lookup remains unknown” is corrected: no such lookup occurs in this inspected native path. Checkpoint178 already traced source coefficient retention, but its numeric experiment preceded checkpoint206's public update-frame correction and did not replace transformed-point Jacobian coordinates.

The production row now follows original separate f32 multiplications/additions instead of double/FMA evaluation. The target sampler follows original f32 bilinear order and strict `1<u<W-1`, `1<v<H-1` bounds, replacing the unnecessary2-pixel margin. This removes repeated target-gradient indexing and per-point transformed-coordinate division. Handset timing has not been measured.

The original compaction/Jacobian probe runs7 cases with14 recorded rows, including sparse/all-invalid masks, signed zero, and identical retained rows when target projections change. Only image samples/validity and storage resize are controlled. The full original ordinary sampler runs with controlled camera getters on2 tight/padded images and34 projected coordinates, including adjacent f32 boundary values and non-finite inputs. Captured IEEE bytes are used directly by Rust fixtures.

The independent f64 pose transform, normal-equation solver, regularization and large-step safety check remain. Corrected-camera sampling, native pose accumulation/caller acceptance, image decoding and full optimizer trajectory equality are not claimed.

## Corrected blend-owner failure and completed native composition

Checkpoint206's owner-reuse experiment selected the wrong address. Actual selector1 offset is `0x88 + 0x50 = 0xd8`; the probe subtracted `0xd8 + 0x50`, leaving the selected owner0x50 too early. The resulting `0x3251f0` path was a level-count assertion. It did not prove that zero region/scratch records made source-builder owners incompatible.

With the corrected pointer, two original source-builder calls, the complete `0x323f2c` accumulation, and normal `0x32b348` collapse all complete. The source owner remains unchanged; the selected parent canvas receives the contribution. This also corrects the earlier source/canvas store-direction interpretation in checkpoint201/206. Zero origin/phase records are valid in this measured zero-origin case.

Three calls capture parent+0x10 values0/2 with mask bytes1/0. Nonzero masks change62 base residuals,20 intermediate signed samples and9 coarsest samples. With value2 and zero mask, only the9 coarsest samples change; no masked signed stores execute. Thus zero masks do not suppress every tested level. The parent+0x10 field is contrast_matching_levels_, already recovered in checkpoints75/78/87; its actual session flag/cap remains unknown. Each canvas then collapses to a captured9×7 byte plane.

Larger129×97 complete calls also execute native contrast estimation. Both eligible coefficient vectors require at least256 samples; the second/first median ratio updates s9 and is clamped to[1,2.5]. Recorded cases produce2.3836476802825928 and exercise both clamps. This supersedes checkpoint206's claim that s9 remains one and that the signed path is always additive. The tiny and one-sided-mask fixtures did not reach that estimator. The existing isolated weighted primitive is retained. See [contrast findings](../../research/photosphere/checkpoint207/native-blend-contrast-findings.md) for the five complete-call cases.

Only allocator/image-storage plumbing and the known final collapse cleanup are intercepted; the builder, accumulation and inverse arithmetic execute original instructions. Real seam-mask provenance, nonzero source origins, color/chroma footprints, contrast configuration, encoding and the complete production YUV renderer remain open. Existing independent native-plane helpers are retained; this result is not used to replace the live RGB renderer prematurely.

## Final batch and evidence

The single final local `cargo test --locked --offline --all-targets` run passed315 tests across17 targets, including original row/sampling fixtures, aligned images and the expanded mixed-axis rotation case. No per-feature application suites were run. A separate self-review checked bounds, frozen-coordinate ownership, f32 order, source focal scaling and scope claims. The execution environment briefly disconnected before validation; files survived and no pass was inferred from the outage.

Public Playground PR14 builds both Android JNI ABIs/APKs, checks16KB alignment and runs emulator integration on the exact source. All Android blobs are unchanged from passing checkpoint206/run39961650052, so duplicate JVM/lint and Rust suites are skipped. Public [run39982077784](https://github.com/Persie0/Playground/actions/runs/39982077784) passed both release JNI ABIs, debug APK/instrumentation,16KB alignment and all28 Android emulator tests on source a27d6ab7894ff834e4360e19527244d414fecd18. Its9 private evidence files merge through app PR11. Final integration is app main3d7e665146abfc22d6775b597b4cbfe7e2ca4e4d via PR10. After validation, only documentation and evidence changed; all implementation blobs still equal the tested pin. No new APK release or handset image/timing comparison is implied.

The [research folder](../../research/photosphere/checkpoint207) retains all fresh original-code probes, numerical results, the implementation plan, [flow findings](../../research/photosphere/checkpoint207/native-flow-findings.md) and [blend correction](../../research/photosphere/checkpoint207/native-blend-owner-correction.md). Source binary/method dumps are not republished.

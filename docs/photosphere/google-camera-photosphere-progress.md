# Pixel Camera Photo Sphere reverse-engineering progress

**Checkpoint 241 (2026-10-31):** Original GCam ARM64 matcher-created detector `0x39f0d8` was dynamically executed and fixes the old constructor-only radius=-1 inference: **actual live detector radius=5, eigenvalue ratio limit=2, point target=3000**. The 64 original overlapping FAST tile crops (per-tile point cap=46), brightness-scaled thresholds, original 5×5 integer covariance/eigenvalue score and conditional radius3 / global radius5 reductions are now captured for square 96×72, noise 96×72 and odd-size noise 103×79. The GCam opt-in Rust path reconstructs **all 4088 original scored pre-NMS records and 297 exact native final scored keypoints (as multisets)**, and its actual first-level converter matches **nine ordered features and 576/576 original descriptor bytes**. Default/balanced profile unchanged. [Original dynamic report](../../research/photosphere/checkpoint241/native-fast-tile-score-selection.md) · [native original run #41220883918](https://github.com/Persie0/Playground/actions/runs/41220883918) · [public full Rust #41221247012](https://github.com/Persie0/Playground/actions/runs/41221247012): 430 passed, 1 ignored. Other levels, tie ordering and device panorama output remain unverified.

**Checkpoint 240 (2026-10-31):** Original ARM64 `0x3a2020` image selection traced dynamically: feature level L uses **`pyramid[L+2]`** for **both** its 3×3 Sobel gradient and 64-byte descriptor sampling, at integer coordinates `x>>2,y>>2`. The original 16 ordered orientation-selector vectors begin **(0,255)**, unlike the host's prior cosine table starting (255,0). The native probe preserved all 9 signed gradients, selected bins **14,13,8,6,14,1,10,11,14**, source dims 25×19 and original descriptors. Opt-in Rust now constructs all six native pyramid levels and uses these real selector vectors; the retained native test asserts **576/576 exact byte equality** and native orientation on nine source features. Balanced mode is unchanged, and original scoring/NMS, all three nonempty detector levels, calibration, seams and device output still need verification. [Research report](../../research/photosphere/checkpoint240/native-level-two-orientation.md) · [native original trace](https://github.com/Persie0/Playground/actions/runs/41217095345).

**Checkpoint 239 (2026-10-31):** First successful original pixel-backed ARM64 **native feature detector `0x39f0d8`** and **native feature converter `0x3a2020`**: five deterministic images yielded native detector counts 0/0/0/**4**/**138**, with all 142 scored 12-byte XY records archived. The converter retained **0** square features and **9** 64-byte noise feature records, with all nine 64-byte nested descriptors/directions captured. Native detector score/rank/NMS and oriented-patch bytes still diverge from Rust; no unsupported port claimed. [Reproducible research/fixtures](../../research/photosphere/checkpoint239/original-detector-and-descriptor.md) · [detector native run](https://github.com/Persie0/Playground/actions/runs/41215084577) · [converter native run](https://github.com/Persie0/Playground/actions/runs/41215755597).

**Checkpoint 238 (2026-10-31):** Original native feature-image builder `0x3a2e18` constructed all **six** image slots with five actual native `0x311740` downsamplings; **22 complete original level-image byte arrays** across four controlled runs match Rust's existing GCam-mode filter. Original `0x3a2560` with byte-backed sources calls the native detector only on **slots 0,1,2** (three iterations), with limit-setter sequence **3000 → 751 → 188**, correcting the former Rust third cap 189 only in opt-in GCam mode. Scheduling probes replace only the expensive native feature detector and `0x3a2020` converter with empty-result host stubs; no actual feature records or device parity claimed. [Research report](../../research/photosphere/checkpoint238/feature-multilevel-provenance.md) · [native full-level validation](https://github.com/Persie0/Playground/actions/runs/41211906636) · [native detector schedule](https://github.com/Persie0/Playground/actions/runs/41212924667).

**Checkpoint 237 (2026-10-31):** The pinned original ARM64 first feature-pyramid downsample routine `0x311740` now runs on byte-backed images and produces **14 complete native pixel outputs**. Twelve match the existing Rust binomial filter unchanged; 2×2 and 3×2 expose a native <=2-pixel-axis passthrough missing from the host. With a GCam-only short-axis fix all 14 native byte fixtures match Rust, and balanced mode is untouched. The native image allocation remains a host shim; full AddImage-to-feature matching is unresolved. [Original pixel-oracle report](../../research/photosphere/checkpoint237/feature-pyramid-pixel-oracle.md) · [14-case original execution](https://github.com/Persie0/Playground/actions/runs/41162067366).

**Checkpoint 236 (2026-10-31):** Original native `AddImage` now executes into the `0x3a2560` extractor, `0x3a2e18` image-pyramid preparation, and the `0x325770` original descriptor constructor. Four controlled calls establish a 56-byte image holder containing a 40-byte inline copy of the supplied descriptor, `[holder+8]=holder+16`, and the constructor's `[source+0x18] == 8` gate. The original image descriptor/providers and libm are synthetic/shimmed; there are no native pixel/feature output comparisons or production Rust changes. [Evidence/limits](../../research/photosphere/checkpoint236/extractor-image-owner.md) · [successful original-code run](https://github.com/Persie0/Playground/actions/runs/41159803699).

**Checkpoint 235 (2026-10-31):** Original ARM64 feature processor constructor `0x125998` is now joined to original `AlignmentEstimator::AddImage` and wrapper `0x126188`; four verified executions reach the original extractor entry `0x3a2560` with the real constructed parent, `w2=3` from parent `+0x134` and output vector at `+0x170`. The extractor itself was not entered, images/providers are synthetic and imported math is shimmed. [Evidence and limits](../../research/photosphere/checkpoint235/original-processor-extractor-handoff.md) · [public original-code run](https://github.com/Persie0/Playground/actions/runs/41156899101). No production port or real pixel/feature equality is claimed.

**Checkpoint 234 (2026-10-31):** Corrects the **host registration geometry** mismatch: the GCam-compatible Rust profile previously capped the long edge at 1600; original `AddImage` clone normalizes width to 1600 (3024×4032 → 1600×2133). The opt-in change now applies binary32 original-style target height to batch and incremental registration while retaining host decoding and ray math. [Research and limits](../../research/photosphere/checkpoint234/native-matcher-width.md); [app branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint234-native-matcher-width). No new original ARM execution or device pixel equality is claimed.
**Checkpoint 233 (2026-10-30):** Executed the original ARM64 oriented-patch processor parent and table constructor to recover 16×64 integer pixel-offset pairs (8×8 descriptor grid, radius 6); these differ significantly from the active Rust approximation. The exact native-generated fixture and reproducible probe are [archived here](../../research/photosphere/checkpoint233/oriented-patch-grid.md). Original `sincosf` used an injected host f32 substitute, so independent Android libm bit equality is open. App replacement/regression is in [PhotosphereCleanroom PR #79](https://github.com/Persie0/PhotosphereCleanroom/pull/79); real feature extraction and device pixel equality remain open.


**Checkpoint 230–231 (2026-10-30):** Original pinned ARM64 `AlignmentEstimator::AddImage` was executed through both post-rosette camera/feature provider count checks and its first-image registration bitset allocation (`0x11d8d8`), then (with a controlled synthetic image descriptor) up to the native feature-wrapper call `0x11d9c8 → 0x126188`. Four-case native probes passed. At the wrapper boundary `x0` is null in the synthetic estimator, identifying the missing feature processor at estimator `+0x08`. The wrapper/extractor were **not** executed in checkpoint231. [Count/bitset original evidence](../../research/photosphere/checkpoint230/post-rosette-invariants.md) and [feature call boundary](../../research/photosphere/checkpoint231/feature-entry-handoff.md). The test-only Rust bitset fixture passed **416 tests** in public Playground.


**Checkpoint 227 (2026-10-29):** Executed the **original native `AlignmentEstimator::AddImage` entry** through the camera clone and width-normalization branch (four cases, original camera vtable calls; only Android logging formatting bypassed). 3024×4032 portrait normalizes to 1600×2133. [Native execution evidence](../../research/photosphere/checkpoint227/original-addimage-prefix.md). The explicit Rust helper matched the original-entry corpus, and the [complete public Rust suite](../../research/photosphere/checkpoint227/validation.md) passed 413 tests (0 failures, 1 ignored). Feature extraction and original full-session/device parity remain open.


**Checkpoint 226 (2026-10-29):** The original camera constructor/clone/resize/pixel methods were executed in the statically recovered fresh-session order for six controlled decoded image sizes (59 camera states). The Rust null-correction lineage helper matches all retained native camera words/projections; [full Rust CI](../../research/photosphere/checkpoint226/validation.md) passed 412 tests. It is not selected without verified camera provenance. [Native evidence and remaining gaps](../../research/photosphere/checkpoint226/live-camera-lineage.md).


**Checkpoint 225 (2026-10-29):** Repaired two stale Android coverage/guidance instrumentation assertions without changing runtime behavior; the corrected combined app passed all 35 API35 emulator instrumentation tests, JVM/lint, APK/JNI builds and 16 KiB ELF alignment in [public Playground CI](https://github.com/Persie0/Playground/actions/runs/40812700397). [Reproduced failures and fix](../../research/photosphere/checkpoint225/android-instrumentation.md) · [Final verification](../../research/photosphere/checkpoint225/validation.md). Original physical-device image equality remains unverified.


**Checkpoint 224 (2026-10-29):** Executed original ARM64 complete RANSAC refit on five controlled ray sets and preserved 45 output float32 words; the app's native-SVD refit matched all 45 bits and is connected to production. [Source evidence, native oracle and limits](../../research/photosphere/checkpoint224/full-refit.md). The RNG stream and physical-device parity remain unresolved.


**Checkpoint 223 (2026-10-29):** Integrated the recovered original RANSAC two-index retry and 50-failure fallback behavior into the [app branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint223-native-ransac-sampler). [Detailed native evidence and RNG parity limits](../../research/photosphere/checkpoint223/native-ransac-sampler.md). Process-global Bionic RNG state, native refit and device output still differ or are unverified.


**Checkpoint 222 (2026-10-29):** The recovered finite-input f32 SVD and two-pair RANSAC rotation model is now connected to the [app parity branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/native-two-pair-svd-model). [Native evidence, implementation scope and unresolved sampler/refit/camera/seam limits](../../research/photosphere/checkpoint222/native-two-pair-svd-integration.md). Full native estimator and device parity are not claimed.


This file is the running work log for the Google/Pixel Camera 8.8.225.510547499.09 Photo Sphere reverse-engineering effort.

Consolidated, reviewed findings belong in [google-camera-photosphere-implementation.md](../google-camera-photosphere-implementation.md). This file intentionally records intermediate milestones, hypotheses, failed approaches, and the next targets.

## Audited binary

- Package: `com.google.android.GoogleCamera`
- Version: `8.8.225.510547499.09`
- Version code: `66251366`
- APK SHA-256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
- `liblightcycle.so` SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

## 2026-10-07 — checkpoint 1

### Completed

- Java/JNI Photo Sphere control flow mapped end-to-end.
- Exact Java-side camera size, sensor, target-hit, autofocus, exposure/movement and GPano constants recovered.
- Native library strings/symbols inspected.
- Headless Ghidra decompilation completed for the major JNI entry points.
- Focused Ghidra decompilation of Photo Sphere target generation completed successfully.

### New target-generator findings

The focused native decompilation shows that Photo Sphere target placement is generated as latitude bands/rings, not a fixed Java list.

Recovered behavior:

- The generator derives horizontal and vertical camera FOV from the active camera dimensions and focal parameter.
- A latitude band is collapsed to a single pole target when `cos(latitude)` becomes too small relative to the horizontal FOV.
- Otherwise, the ring count is proportional to `cos(latitude)`, inverse horizontal FOV, and inverse desired-overlap factor.
- Ring counts are forced odd with `2*n + 1`.
- Adjacent latitude rings are explicitly connected as a graph by nearest azimuth, while targets inside a ring connect to their immediate left/right neighbors.
- Rings are generated in both positive and negative latitude directions, with a bounded number of bands.
- An optional mode-dependent post-rotation is applied to every generated target.

The exact formulas/constants are being resolved by reading the referenced rodata values and decompiling the helper that populates each latitude band.

### Native capture setup already recovered

- Native capture mode IDs:
  - 0 = Photo Sphere
  - 1 = Horizontal panorama
  - 2 = Vertical panorama
  - 3 = Wide angle
  - 4 = Fisheye
  - 5 = Calibration
- Shared native reset path uses an internal processing/matching width of **1600**.
- Photo Sphere and calibration activate a special shared boolean path.
- `RenderNextSession()` forwards fixed float parameters **0.2** and **0.95** into the render/session path.

### Active next work

1. Resolve target-generator rodata constants and turn the target layout into exact pseudocode.
2. Recover `ProcessFrame()` state updates and the exact `TakeNewPhoto` gating logic.
3. Recover image preprocessing/alignment parameters behind `AddImage(`` and `AlignNextImage(``.
4. Recover final renderer options, seam/blend levels and output-size formula.
5. Promote verified results into the consolidated implementation document.

### Relevant analysis runs

- Main native Ghidra pass: Playground run `37491930779` — success.
- Exact LightCycle binary extraction: Playground run `37600105501` — success.
- Focused target-generator pass: Playground run `37601412924` — success.


## 2026-10-07 — checkpoint 2: exact capture gating and target parameters

### Exact native ProcessFrame flag logic

The Ghidra capture-state pass resolved the four JNI status flags to concrete global bytes and showed that they are written by `LightCycleNative.ProcessFrame()`.

Equivalent control flow:

```text
target_hit = session_builder->TargetHit(frame_state)
TargetHit = target_hit
TakeNewPhoto = false
PhotoSkippedTooFast = false

if (capture_gate_enabled && target_hit) {
    if (SensorMovementTooFast || session_builder->ShouldSkipTarget(frame_state)) {
        PhotoSkippedTooFast = true
    } else {
        TakeNewPhoto = true
    }
}
```

The JNI getters `TargetHit(``, `TakeNewPhoto(``, `MovingTooFast(``, and `PhotoSkippedTooFast(`` are simple reads of those state bytes.

`SetSensorMovementTooFast(boolean`` writes the same backing byte returned by `MovingTooFast(``. Therefore the main "moving too fast" state is not estimated independently in C++; Java computes it from gyro magnitude and current exposure time and supplies it to native.

### Internal target-hit rejection gate

The second gate called after a target hit is the `CaptureSessionBuilderImpl` virtual method at vtable offset `+0x78`.

Its recovered behavior:

1. Derive camera pitch from the current 3x3 pose.
2. If absolute pitch is greater than **40°**, do not reject.
3. Normalize the pose and derive an orientation angle in degrees.
4. Apply a mode/orientation-dependent 90° correction in one branch.
5. Reject capture for orientation sectors approximately:
   - **20° < angle < 160°**
   - **200° < angle < 340°**
6. Allow capture in the complementary sectors around 0°/180°.

This gate returns only a boolean/nonzero rejection decision to `ProcessFrame()`. Its precise semantic name is still unknown; it appears to be an orientation/session-validity gate, despite the Java-visible rejected-hit state being exposed as `PhotoSkippedTooFast`.

### Capture-session target generator parameters

The native `SessionManager` creates capture-mode target generators with these exact float parameters:

- Photo Sphere: **0.4, 0.325, 0.4**
- Horizontal panorama: **0.65**
- Vertical panorama: **0.65**
- Fisheye: **0.4, 0.325, 0.4**
- Wide angle: parameterized separately from the capture configuration
- Calibration: separate generator

The shared reset path also passes **1600** as the alignment/image-match width.

### Exact target math constants

The prior Ghidra labels were rebased by +0x100000; resolving them against the ELF recovered the constants correctly:

- `DAT_00161a10` = **π/2**
- `DAT_00161b48` = **2π**
- `DAT_00161b40` = **70° in radians**
- `DAT_001618d0` = **180/π**
- `DAT_001617a8` = **π**
- `DAT_00161ae0` = **π/180**

### Full-360 latitude-ring target formula

For the full-ring generator helper, at latitude `lat`:

```text
c = cos(lat)

if c < -0.25 * fov:
    no ring

else if c < 0.05 * fov:
    count = 1
    lat = sign(lat) * π/2
    azimuth = π

else:
    count = floor((2π / horizontal_fov) / (1 - overlap) * c)
    azimuth_step = 2π / count
```

The generated targets are rotation matrices for each azimuth at that latitude. Adjacent targets inside each ring are explicitly connected.

A second helper generates an **odd-numbered half-ring**:

```text
n = floor((π/2 / horizontal_fov) / (1 - overlap) * cos(lat))
count = 2*n + 1
azimuth_step = (π/2) / n
azimuths = -π/2 ... +π/2
```

This helper is selected by a generator configuration flag; the full Photo Sphere setup can therefore switch between full rings and constrained/half-ring layouts according to capture configuration.

### Evidence added in this checkpoint

- Capture-state Ghidra run: `37494547323`
- Capture-builder Ghidra run: `37520661659`
- Focused target-generator Ghidra run: `37601412924`


## 2026-10-07 — checkpoint 3: output sizing, matching thresholds and bundle robust losses

### Output-resolution presets

The JNI resolution setters are simple enum writes:

- `SetOutputResolutionSmall()` -> preset **1**
- `SetOutputResolutionMedium()` -> preset **2**
- `SetOutputResolutionLarge()` -> preset **3**

`photosphere_parameters.cc` maps these presets to target rendered-pixel budgets:

| Preset | nominal rendered pixel budget |
| --- | ---: |
| Small | **8,000,000 px** |
| Medium | **26,000,000 px** |
| Large | **70,000,000 px** |

The Java Photo Sphere completion path always selects **Large** before `FinishCapture()`.

### Memory-dependent output cap

The fourth argument passed into the native finalization parameters is not a timestamp. Tracing the Java provider resolves it to LightCycle's configured memory budget:

```text
budget_bytes = min(300, configured_lightcycle_MB) * 1,000,000
budget_MB = budget_bytes / 1,000,000
```

The config wrapper's default is **420 MB**, but the LightCycle resource manager clamps it to **300 MB**.

The native output pixel cap is:

```text
memory_pixel_cap =
    ((budget_MB - 30) / 6.5) * 1,000,000

render_pixel_budget =
    min(resolution_preset_pixels, memory_pixel_cap)
```

At the 300 MB internal cap:

```text
memory_pixel_cap ≈ 41.538 million pixels
```

Therefore the Java call to "Large" requests 70 MP, but on the normal capped budget this build renders at most about **41.5 MP of actual cropped panorama content**.

Approximate memory thresholds for the nominal presets are:

- 8 MP: ~82 MB
- 26 MP: ~199 MB
- 70 MP: ~485 MB, which is above this build's 300 MB internal resource cap.

### Exact final panorama scaling

The final Stitcher computes geometry first in a reference equirectangular projection whose width is **2400 px**.

It determines the valid/rendered crop in that reference projection, then computes:

```text
reference_crop_pixels =
    crop_width_2400 * crop_height_2400

scale =
    sqrt(render_pixel_budget / reference_crop_pixels)

full_width =
    round_to_even(2400 * scale)

full_height =
    projection_aspect_height * full_width

scaled_crop_bounds =
    reference_crop_bounds * (full_width / 2400)
```

There are additional corrections for per-source resolution limits and blender alignment. In particular, if required, the mosaic width is rounded down to a multiple of the blender's `BlendDistance()` to prevent a seam at the left/right wrap boundary.

Important consequence: the budget applies to **rendered/cropped content**, so a partial sphere may have a virtual `full_pano_width/full_pano_height` substantially larger than the actual rendered JPEG pixel count.

### Patch matcher acceptance constants

The recovered `PatchPairwiseMatcher` uses two notable exact tests:

1. Feature-direction/orientation compatibility requires a dot product of at least:

   ```text
   0.9396926 = cos(20°)
   ```

   so the compared feature directions must differ by no more than approximately **20°**.

2. The nearest/second-nearest descriptor-distance test uses:

   ```text
   best_distance / second_best_distance <= 0.64000005
   ```

   on squared distances, equivalent to the familiar **0.8 ratio test** before squaring.

The best descriptor distance must also be below a configurable maximum-distance threshold stored in the matcher object.

### Bundle-adjustment robust-loss enum

Static Ceres RTTI + the exact native factory resolve the bundle-adjustment robust-loss enum:

| enum | Ceres loss |
| ---: | --- |
| 0 | `TrivialLoss` |
| 1 | `HuberLoss(35)` |
| 2 | `SoftLOneLoss(35)` |

For Huber, the native object stores **35** and **35² = 1225**. For Soft-L1 it stores **1225** and **1/1225**, matching Ceres' internal parameterization.

Invalid enum values log:

`Invalid Robust type - using Trivial loss function.`

### Seam graph-cut cost details

The graph-cut seam path computes image-difference costs from color differences and also builds an exposure/unary penalty.

Recovered luminance conversion is:

```text
Y = 0.2989 R + 0.5871 G + 0.114 B
```

One unary term uses distance from mid-luma 128, with a dead/threshold region of **78** and a configurable multiplier. This biases seam placement away from problematic exposure/extreme-intensity areas rather than using RGB difference alone.

The graph-cut implementation is backed by Google's IBFS max-flow code (`research/bigml/mrf/maxflow/ibfs.cc`.

### Evidence

- Output sizing: `FUN_0021874c`, `FUN_0041c5e0`, `FUN_0041df08`, `FUN_0041d3dc`.
- Java memory budget: `gqm.mo9646a()`, `lbn(dhv)`, `foa.handleMessage()`.
- Patch matching: `FUN_00226614`.
- Robust losses: `FUN_00229e80` plus Ceres RTTI/vtables.
- Seam costs: `FUN_004390a8`, `FUN_00439600`.
- Analysis artifacts: runs `37518942026`, `37519726361`, `37491930779`.


## 2026-10-07 — checkpoint 4: blender and line alignment

Recovered from the existing native-analysis artifacts:

- Final rendering uses a multiband-blender options field at offset `+0x30` as the actual pyramid depth. A value <= 0 selects the preview blender instead.
- Multiband padding is derived as `1 << blend_levels` in the relevant mode, and output wrap/bounds logic uses the resulting blend distance.
- The final blending path creates exactly `blend_levels` pyramid entries and reconstructs the mosaic from them.
- Line alignment has separate direct solvers for one and two line pairs; more than two pairs use robust/RANSAC rotation estimation.
- The line RANSAC angular inlier threshold is exactly **0.04363323 rad = 2.5 degrees**.
- The same options block contains integers **550, 5000, 2, 150**. The value 2 is consumed as the minimum sample/model size; names for the other three values are not yet proven and are intentionally left unlabeled.
- `RenderNextSession()` stores/clamps the JNI floats **0.2** and **0.95** as request parameters. Current evidence is consistent with progress/range parameters, not seam-energy weights, so the documentation no longer treats them as rendering-quality constants.

Next targets: recover the upstream assignment of the final blend-level count, bundle-adjustment residual weights, optical-flow parameters, seam-cost defaults, and per-source output-resolution limiter.

## 2026-10-07 — checkpoint 17: FAST thresholds and brightness adaptation

The corrected extraction artifact contains an integer threshold table at rodata VA `0x625a0`: **[90, 55, 20, 15]**. The FAST detector driver at `0x39e9dc` samples grayscale values on a grid with approximately one sample per 100 image pixels, then scales the table by:

```text
mean >= 50: 1.0
mean < 50: 0.1 + 0.9 * mean / 50
```

Each scaled value is truncated to an integer and passed to FAST-9. The first three thresholds are skipped when they exceed either twice the sampled mean or the sampled intensity range; the final 15 threshold is the fallback. FAST-9 core use is confirmed at `0x39f560`.

The wrapper at `0x39f0d8` reads object field `+0x14` as its non-max radius and calls suppression only when the field is at least 2. In the traced matcher construction path, that field starts at `-1`, while the detector point cap is set to 3000 and scaled across the three levels to `[3000, 751, 189]`. See [checkpoint 17](../google-camera-photosphere-checkpoint-17-fast-threshold-schedule.md) and [checkpoint 19](../google-camera-photosphere-checkpoint-19-matcher-limits-and-pyramid.md).

## 2026-10-07 — checkpoint 18: rotation RANSAC configuration

The rotation-estimation call near `0x3074e4` passes a five-field options record into the `compute_rotation.cc` RANSAC path:

| Field | Value |
| --- | ---: |
| iteration boundary | 550 |
| hard iteration cap | 5000 |
| minimum support | 2 |
| early support threshold | 150 |
| angular inlier threshold | 0.04363323 rad = 2.5° |

The estimator draws two distinct correspondence samples to form a candidate rotation, scores ray correspondences using the cosine-form angular gate, and returns the support count. Its control flow can stop early at 150 support; otherwise it checks for at least 2 supported matches at the 550-trial boundary and keeps searching without support up to 5000. This resolves the pairwise-rotation RANSAC threshold and control values for this call path; it does not imply every RANSAC use shares them.

Full trace: [checkpoint 18](../google-camera-photosphere-checkpoint-18-rotation-ransac.md).

## 2026-10-07 — checkpoint 19: matcher limits and three-level pyramid

The traced `PatchPairwiseMatcher` setup writes a 375.0 maximum patch-distance value, a 3000-point FAST detector cap, and 30 latitude-bin boundaries per level. **[Checkpoint 220](google-camera-photosphere-checkpoint-220-native-patch-selection.md) corrects this entry's former 30-match-cap interpretation and conventional second-best label.** The constructor leaves the matcher pyramid count at 3. Its matching path squares 375.0 to a maximum squared distance of 140625 and applies the binary32 ratio gate against the previous record minimum.

The detector cap decreases by `ceil(previous / 4) + 1` across the three levels, producing `[3000, 751, 189]`. The traced detector constructor sets its non-max-radius field `+0x14` to `-1`; the matcher setup does not override it, and the detector wrapper only runs radius suppression for values at least 2. Per-level coordinate back-projection uses factors `[1, 2, 4]`. This establishes the matcher level count and coordinate scales, not every pixel-pyramid generation detail.

Full trace: [checkpoint 19](../google-camera-photosphere-checkpoint-19-matcher-limits-and-pyramid.md).

## 2026-10-07 — checkpoint 20: global focal-length bundle loss selection

One traced BundleAdjusterGlobalFocalLength path initializes the robust-loss selector at options offset +0x20 to 1. Both match-loss construction sites read this field, and the native factory maps selector 1 to HuberLoss(35). RTTI confirms the AutoDiffCostFunction dimensions for line matches, point matches, roll/pitch sensor terms, and sensor terms. Checkpoint 23 recovers their direct residual equations and scale placement for this path; settings for other bundle-adjuster paths remain unverified. The embedded build fingerprint identifies Ceres 2.2.0 with Eigen 3.4.90, no LAPACK, SuiteSparse 4.5.4, and METIS 5.1.0.

Full trace: [checkpoint 20](../google-camera-photosphere-checkpoint-20-global-focal-loss-selection.md).

## 2026-10-07 — checkpoint 21: Ceres solver-option handoff and ABI correction

The call through `0x129564` and thunk `0x153900` passes the local record at `sp+0x2b0` to the Ceres solve target, which saves it as `x23`. Reads through +280 align with the Ceres 2.2.0 public prefix and a 40-byte Android libc++ subset container. Later reads at +304, +312 and +436/+440 do not follow the pinned upstream member sequence. In particular, the callee treats +312 as a pointer-backed ordering source, not as the public header's scalar max-SPSE field.

Full trace: [checkpoint 21](../google-camera-photosphere-checkpoint-21-ceres-solver-options-handoff.md).

## 2026-10-07 — checkpoint 22: caller-written Ceres settings

The caller's stack writes recover a strong core configuration for this GlobalFocalLength path: DENSE_SCHUR, DOGLEG with SUBSPACE_DOGLEG, one solver thread, trust-region radii `1e4 / 1e16 / 1e-8`, function/gradient/parameter tolerances `1e-6 / 1e-10 / 1e-8`, and a 50-iteration limit copied from input-record `+0x2c`. The user ordering is null; dense algebra is EIGEN and the sparse-library enum is SUITE_SPARSE. The gradient-check flag is false.

Input-record +0x2c resolves to max_num_iterations=50. Input-record +0x30=1 selects the one-scalar pitch or two-scalar pitch/roll prior using a cos(10°) direction test, a count threshold of 7, and an asin-derived 10° pitch-like test. Input-record +0x34=1 allows NO_CONVERGENCE through the first post-solve status gate; FAILURE remains rejected. The qword at +64/+68 is now resolved as the line-search integer pair 20/5; +312 and +336 and later vendor-tail fields remain raw. See [checkpoint 27](../google-camera-photosphere-checkpoint-27-ceres-line-search-integer-pair.md) and [checkpoint 24](../google-camera-photosphere-checkpoint-24-sensor-prior-selection-and-termination.md).


## 2026-10-07 — checkpoint 23: GlobalFocalLength residual equations

The shared quaternion projection helper transfers 2D points between views using the image-center and focal blocks. Point matches use two weighted reprojection errors; line matches use four weighted, bidirectional line-incidence residuals. The sensor terms use pitch and roll differences, with an 81° gate for the roll residual. Point and line blocks use HuberLoss(35); sensor blocks use TrivialLoss.

Full trace: [checkpoint 23](../google-camera-photosphere-checkpoint-23-global-focal-residual-equations.md).


## 2026-10-07 — checkpoint 24: sensor-prior selection and solve termination

Input-record `+0x30 = 1` selects between the one-scalar pitch prior and two-scalar pitch/roll prior using the 10° sample-spread predicates and a count threshold of 7; both branches add sensor residuals. Input-record `+0x34 = 1` lets Ceres `NO_CONVERGENCE` pass the first status gate, while `FAILURE` remains rejected. Full trace: [checkpoint 24](../google-camera-photosphere-checkpoint-24-sensor-prior-selection-and-termination.md).

## 2026-10-07 — checkpoint 25: post-solve output validation

After that first gate, the optimized focal must be positive and the center pair must be within the checked image dimensions. For a nonzero input-object count, a separate nested-object scalar must be in `[10, 150]`; a view-angle/FOV interpretation is plausible but unverified. Passing results normalize and write back the per-image rotations. The traced return bit is 1 for accepted paths and 0 for rejection. Full trace: [checkpoint 25](../google-camera-photosphere-checkpoint-25-post-solve-output-validation.md).

## 2026-10-07 — checkpoint 26: Ceres option-tail copy layout correction

The copy helper at `0x153094` confirms the integer vector at candidate options offset `+384..+407` and the dump-directory string at `+408..+431`, correcting the earlier checkpoint 22 table. It copies vector elements with a 4-byte stride and invokes the string copy constructor with source `+408`. The callback vector at `+464..+487` uses 8-byte elements.

The field at `+436` is the gradient-check flag; the doubles at `+440` and `+448` are each `0.1`. The caller stores 1 at `+432`, matching public Ceres 2.2.0 `TEXTFILE` at the dump-format position. Register-order tracing shows the `0x3f800000` constant is stored at options `+256`, inside the subset-preconditioner hash container at +224. The capacity helper reads it as the container's float load factor, set to 1.0. The caller also stores 1 at `+368` and `+372`. The traced integer vector is empty, so the conditional dump path is bypassed. The caller writes zero at `+376`, and the copy helper copies this byte separately before the vector at `+384`; it is likely a boolean-like field, but its name and meaning remain unknown. Full trace: [checkpoint 26](../google-camera-photosphere-checkpoint-26-ceres-option-tail-copy-layout.md).

## 2026-10-07 — checkpoint 27: Ceres line-search integer pair

The caller's 8-byte store at candidate options `+64` preserves two little-endian integers, 20 at `+64` and 5 at `+68`. Their positions and values match the pinned Ceres 2.2.0 line-search trial-limit and restart fields. This corrects the earlier interpretation of the qword as a double. The same review corrects `+336`: it receives raw qword `0x000001f400000000`, words 0 and 500 at `+336/+340`, with no source-level mapping established. The `+312/+320` null pair remains a pointer-backed field in the observed build. Full trace: [checkpoint 27](../google-camera-photosphere-checkpoint-27-ceres-line-search-integer-pair.md).


## 2026-10-07 — checkpoint 28: Ceres trust-region mode and dispatch

The caller initializes solver options `+0..+12` from rodata as `[1, 2, 1, 0]`. Against pinned Ceres 2.2.0 enums, this is `TRUST_REGION`, `LBFGS`, `WOLFE`, and `FLETCHER_REEVES`. The options copy helper preserves the prefix, and the solver's factory dispatches `minimizer_type=1` to the RTTI-identified `TrustRegionPreprocessor` (`0x1ad7f4`). This confirms trust-region mode for the path that explicitly selects `DOGLEG` / `SUBSPACE_DOGLEG`. The raw fields at +312/+320, +336/+340, and +376 remain unresolved; see [checkpoint 28](../google-camera-photosphere-checkpoint-28-ceres-trust-region-dispatch.md).


## 2026-10-07 — checkpoint 29: Ceres linear-solver iteration limits

The caller's qword at candidate options `+336/+340` is `[0, 500]`. The options validator labels these positions `min_linear_solver_iterations` and `max_linear_solver_iterations`, checks each is nonnegative, and enforces minimum <= maximum. That validation sequence matches pinned Ceres 2.2.0 `TrustRegionOptionsAreValid`; the values also match its public defaults. The Google build uses different member offsets, so the field names are grounded in its diagnostics and checks rather than upstream offsets. The pointer-backed pair at +312/+320 and byte at +376 remain unresolved. See [checkpoint 29](../google-camera-photosphere-checkpoint-29-ceres-linear-solver-iteration-limits.md).


## 2026-10-07 — checkpoint 30: Ceres inner-iteration ordering and logging fields

Candidate `+312/+320` is a null `inner_iteration_ordering` shared pointer. The options validator ties the surrounding fields together: `+304` is the `use_inner_iterations` gate, and when true it checks `+328` as `inner_iteration_tolerance`; the copied 16-byte pair at `+312/+320` is the `ParameterBlockOrdering` pointer between them. The caller sets the gate false, pointer null, and tolerance to `0.001`. The byte at `+376` is `minimizer_progress_to_stdout=false`; neighboring int `+372=1` is `logging_type=PER_MINIMIZER_ITERATION`, immediately before the previously mapped dump vector at `+384`. See [checkpoint 30](../google-camera-photosphere-checkpoint-30-ceres-inner-iteration-and-logging-fields.md).


### Targets listed after checkpoint 30

- Trace upstream assignments and units for point and line residual scales; compare all bundle-adjuster consumers and option constructors.
- Trace other RANSAC paths and graph-component pruning.
- Continue renderer work on blend-level count, seam costs, exposure coefficients, and source-resolution limits.
- Continue reviewing remaining feature, pyramid, and low-level processing helpers.


## 2026-10-07 — checkpoint 31: camera-model field of view

The post-solve scalar read through CameraModel vtable slot `+0x40` is the camera's horizontal field of view in degrees. Linear and fisheye models read the stored radian value and convert it by 180/π; equirectangular models return 360°. Construction and the LinearCamera degree setter convert public degree inputs to internal radians. The solve's earlier slot `+0x58` call updates focal X/Y from the optimized focal scalar but leaves the FOV field unchanged, so the [10°, 150°] gate validates the camera model's own FOV. See [checkpoint 31](../google-camera-photosphere-checkpoint-31-camera-model-field-of-view.md).


## 2026-10-07 — checkpoint 32: Ceres SPSE and Jacobi options

The Ceres option tail after `min_linear_solver_iterations=0` and `max_linear_solver_iterations=500` now maps through candidate `+368`: `+344=5` is the maximum SPSE iteration count, `+348=false` disables SPSE initialization, `+352=0.1` is the SPSE tolerance, `+360=0.1` is eta, and `+368=true` enables Jacobi scaling. The target validator names the SPSE and eta fields; member order and bool consumption identify Jacobi scaling. These are the pinned Ceres 2.2.0 defaults. Checkpoint 30 already mapped `+372` and `+376` to logging type and progress-to-stdout. See [checkpoint 32](../google-camera-photosphere-checkpoint-32-ceres-spse-and-jacobi-options.md).


## 2026-10-07 — checkpoint 33: GlobalFocalLength match records and scale aggregation

The traced GlobalFocalLength path reads point observations at a 28-byte stride: two 2D endpoints at offsets `+0..+12`, image-index fields at `+16/+20` (not read by this cost builder), and the residual multiplier at `+24`. Line observations use a 36-byte stride with four 2D endpoints at `+0..+28` and the multiplier at `+32`. The `0x318990` helper also sums each point record's `+24` value into per-image totals for both endpoints of its pairwise edge; its caller uses those totals in thresholded image bookkeeping. See [checkpoint 33](../google-camera-photosphere-checkpoint-33-global-focal-match-record-layouts.md).

## 2026-10-07 — checkpoint 34: point-record multiplier source

In one pair-grid matching path, a normalized angle-derived score below `0.9` selects point multiplier `0.25`; scores at or above the threshold (and unordered comparisons) select `0.125`. Successful matches append a 28-byte record with two coordinate pairs, the two image indices at `+16/+20`, and the selected multiplier at `+24`. A separate post-estimator pass supplies `0.125` to `0x316420`, which multiplies `+24` for point observations on type-5 graph edges that match type-9 edges by unordered image pair. The line-record multiplier reaches `+32` from the caller object's `+44` field through the line-aligner utility; that field's source-level name, derivation, and units remain unresolved. The score's class-level inputs also remain unresolved. See [checkpoint 34](../google-camera-photosphere-checkpoint-34-point-record-weight-source.md).

## 2026-10-07 — checkpoint 35: line-record multiplier handoff

The line-aligner utility now closes the immediate source of line-record `+32` for the traced path. Ghidra places helper `FUN_00416154` in `line_aligner_utils.cc` and caller `FUN_00403cf8` in `line_aligner.cc`; ELF RTTI identifies the caller as a `LineAlignerImpl` vtable method. The caller passes `*(undefined4 *)(param_4 + 0x2c)` into the helper; it copies that float unchanged into record `+32` for each line pair, alongside the two endpoint-pair payloads at `+0..+31`, at a 36-byte stride. The source-level name, writer, value, and units of input-object `+0x2c` remain unknown. Full trace: [checkpoint 35](../google-camera-photosphere-checkpoint-35-line-record-multiplier-handoff.md).

### Next targets

- Compare other line-record producers, rescalers, and GlobalFocalLength consumers.
- Compare remaining point-record producers and consumers.
- Continue reviewing feature, pyramid, and low-level processing helpers.

## 2026-10-07 — checkpoint 36: line-record scalar initializer

The caller object's `+44` field from checkpoint 35 is part of the `LineAlignerImpl` instance. Its allocation/initialization sequence at raw VA `0x303b08` writes a 16-byte constant from rodata VA `0x62260` to object offset `+32`. The four floats are `[0.25, 0.15, 1.5, 25.0]`, making the scalar read from `+44` equal to **25.0** in this path. The line-aligner method reads `this+44` immediately before calling `line_aligner_utils.cc`; that helper copies the value unchanged to each 36-byte record's `+32`. The source-level field name and units remain unknown, and this does not establish that other line-record producers use the same value. Full trace: [checkpoint 36](../google-camera-photosphere-checkpoint-36-line-record-scale-initializer.md).

### Next targets

- Compare other line-record producers, rescalers, and GlobalFocalLength consumers.
- Compare remaining point-record producers and consumers.
- Continue reviewing feature, pyramid, and low-level processing helpers.


## 2026-10-07 — checkpoint 37: line-record helper call-site audit

The Ghidra call-reference listing shows one direct caller of the line-record utility at raw VA `0x316154`: the `LineAlignerImpl` method at raw VA `0x303cf8`. Its first float argument comes from instance offset `+44`, initialized to **25.0** in checkpoint 36. This rules out another direct caller supplying a different scalar to this helper in the analyzed binary. It does not rule out other code constructing or editing 36-byte records independently, so 25.0 remains scoped to this producer. The field's name, units, and semantic role remain unknown. See [checkpoint 37](../google-camera-photosphere-checkpoint-37-line-record-helper-callsite-audit.md).

### Status

The line-record producer and rescaling checks are continued in checkpoint 38 below. Remaining work includes the point-record audit and the other listed processing targets.

## 2026-10-07 — checkpoint 38: line-record candidate audit

A broad non-stack `+32`-store scan retained 99 functions that also contain a literal `#0x24` or `#36`. The audit confirmed `FUN_00416154` as the only likely line-record producer among the candidates: it consumes paired 16-byte line inputs, writes a 36-byte record, and copies the caller's **25.0** scalar unchanged to `+32`. The only direct caller remains `LineAlignerImpl` at `FUN_00403cf8`.

The strongest same-layout false positives are 3×3 rosette/camera matrices; other candidates are larger ImagePair records, nested containers, or SIMD array outputs. No additional line-domain rescaler was found in the audited path. The scan is heuristic and does not prove that every possible indirect or computed-address write has been ruled out. The field name and units remain unknown. The focused follow-up Ghidra run [37689989604](https://github.com/Persie0/Playground/actions/runs/37689989604) completed successfully and decompiled the remaining candidates near the target-generator and GlobalFocalLength paths; those were matrix or SIMD array outputs. See [checkpoint 38](../google-camera-photosphere-checkpoint-38-line-record-candidate-audit.md).

### Next targets

- Compare remaining point-record producers and consumers.
- Continue reviewing feature, pyramid, and low-level processing helpers.


## 2026-10-07 — checkpoint 39: native backlog audit

The parallel native audit resolved the Photo Sphere full-ring target formula and bounded evidence across features, optical flow, graph filtering, bundle adjustment, rendering, preview input, and session failure handling. It left native descriptor generation, graph adjacency insertion, line-RANSAC tuning, and selected rendering coefficients unresolved. Checkpoint 40 later recovered Java source, found no explicit AlignNextImage retry/backoff, and left exact worker cadence/repeat-after-false behavior unresolved.

## 2026-10-07 — checkpoint 40: Java preview and session artifacts

The 26-chunk source archive reconstructs to a valid 12,693,580-byte ZIP (SHA-256 e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65). The Camera1 callback array reaches ProcessFrame(bytes, width, height, boolean) unchanged; Java supplies the configured preview dimensions and makes no stride, crop, rotation, or byte-format conversion. The callback format remains the Camera parameter for that device and only affects preview-buffer sizing.

The orientations.txt line is nine selected sensor rotation-matrix floats plus their sum, newline-terminated and flushed per still. session.meta is read as comma-separated key/value rows, with panorama dimensions/crop, timestamps, photo count, pose heading, and yaw correction consumed for EXIF/GPano XMP. The writer is not present in Java. LocalSessionStorage implements Serializable, but no serialization use was found.

The feature-gated autofocus path allows up to three trials after a pitch change greater than 8° or a forced retry; this is a camera autofocus loop, not a stitch retry/backoff. No Java retry around AlignNextImage was found.

## 2026-10-07 — checkpoint 41: native input, graph, renderer and metadata

Focused Ghidra runs [37693894574](https://github.com/Persie0/Playground/actions/runs/37693894574) and [37694151104](https://github.com/Persie0/Playground/actions/runs/37694151104) completed successfully. ProcessFrame passes selector 1 to frame processor slot +0x20; implementation raw 0x0f24b4 calls converter raw 0x3a779c, which consumes Y plus interleaved VU chroma and emits width × height × 3 RGB bytes with limited-range BT.601-like fixed-point coefficients. The layout is NV21-compatible, but JNI does not receive Android's preview-format enum, so actual device input remains unverified.

Alignment graph nodes and symmetric pair adjacency are confirmed, as are the lazy largest-component cache and tied-largest acceptance. CaptureSessionBuilderImpl attaches AlignmentEstimator to SessionImpl, and a successful queued-file read dispatches to AlignmentEstimator::AddImage through vtable slot +0x28. AlignmentEstimator's +0xf8 vector is passed by the same base pointer to BundleAdjusterGlobalFocalLength through vtable slot +24. Its 0x80-byte records contain nested 28-byte point rows at +0x50/+0x58; the kind-5 helper scales each point-row +0x18 by 0.125. Its association tree reaches same-layout record pointers, but exact pointer aliasing is not established. Per-image width normalization compares image width to `image_match_width_` at estimator +0x88 and calls image vcall +0x68 on mismatch; the shared PhotoSphere reset/AddExistingSession paths initialize the target to 1600, though other constructor callers may differ; the resampling formula remains unknown. Point rows are base-image-grid pixel coordinates; exact pixel-center semantics remain open. Line-row units/calibration remain unresolved.

Optical-flow fields are mapped: the tracker uses +0x50 times 16.0 as a gradient gate and +0x54 as a sample cap; GlobalFlowSolver reads solver type at +8 and iteration controls at +0x0c/+0x10. The checkpoint41 scan did not find constructor writers; checkpoint44 later recovers native defaults 20.0/300 and 0/50/3. The 0.03-radian gate is separate. GammaAdjuster applies trunc(pow(i/255, gamma)*255) to each byte of 3-byte pixels. Its separate image-analysis input via 0x341dc0 → 0x340994 is sampled along 39 angular directions. For ordered image pairs with overlap count C_ij>5 it builds logged normalized means L_ij and accumulates M_ii += C_ij + 2C_ij·L_ji², M_ij -= 2C_ij·L_ji·L_ij, b_i += C_ij; the reversed pair adds the symmetric counterpart. The resulting linear-system outputs are clamped to [1/1.75,1.75], but the higher-level loss interpretation and whether the values are semantically gamma remain unproven. SessionRendererImpl receives blend context from queue entry +0x80; producer lane at +0x88 is 10, adjacent lane +0x8c is 2, and the renderer reads the first as blend_levels_=10. The generic LightCycle render queue is reachable for Photo Sphere sessions but not mode-exclusive. Graphcut unary/pairwise formulas are resolved at raw 0x339600/0x3390a8. Its slot+88 (decimal; +0x58) calls receive two runtime image objects sourced via vcall +0x70; their vtables and the meaning of argument 100 remain unresolved. Final seam weighting remains open. The JNI ProcessFrame path does not name an input format; NV21 remains an inference, and AddImage is a separate metadata-record path.

The native session.meta writer appends nine rows, while its parser recognizes source_photos_count in addition. Java also expects timestamps and pose_heading; no Java preseed/write was found. The resulting key-set mismatch is bounded to the inspected paths, and a second dynamic-path append is not ruled out. See [checkpoint 41](../google-camera-photosphere-checkpoint-41-native-input-graph-renderer-and-metadata.md).



## 2026-10-07 — checkpoint 42: oriented-patch feature records

The traced extractor setup at raw 0x125ae4 initializes 16 rotated patterns from a centered 8×8 grid; each pattern has 64 integer coordinate pairs. Builder raw 0x3a2020 consumes 12-byte {score,x,y} detector records and writes 64-byte feature records containing position at +8, optional gradient orientation at +0x10, and a 64-byte descriptor vector at +0x28/+0x30 for the observed configuration. Its sampler mean-centers each 64-byte patch, scales by 64/sample-standard-deviation, adds 128, and clamps to [0,255]. The AddImage path calls the extractor wrapper before passing the feature collection and image entries to the matcher. The exact settings behind alternate descriptor/orientation modes remain unknown.

The same follow-up mapped optical-flow point pixels into normalized camera-plane coordinates, while leaving bundle-adjustment units separate. Graph-cut code makes two +0x58 receiver calls with argument 100, then two +0x50 calls with mask pointers after labels are applied. The +0x50 callsites do not load a literal 80; checkpoint45 later maps the receivers to SimpleRunLengthImage methods. The available session artifacts still do not identify an extra session.meta writer or queued-file read-failure outcome. Full trace: [checkpoint 42](../google-camera-photosphere-checkpoint-42-oriented-patch-feature-records.md).


## 2026-10-07 — checkpoint 43: queue failures, residual inputs and render system

The queue audit separates missing-file failure from processing failure. SessionImpl queue method raw 0x11b18c (Ghidra 0x21b18c) logs and returns 0 without advancing the head/count when the path is absent, so the entry remains queued. If the path exists, the entry is advanced and removed before file processing; a read failure returns 0 after consumption. The separate batch drain raw 0x11b5f4 also advances before processing and stops on failure. JNI AlignNextImage raw 0x0ef830 dispatches through manager vtable slot +0x20; the caller's repeat/retry policy is not established. The Java source audit found no explicit retry/backoff around AlignNextImage.

Bundle-adjustment setup walks 0x80-byte records, selecting seven-float point rows (0x1c bytes) at +0x50/+0x58 and nine-float line rows (0x24 bytes) at +0x68/+0x70. Point setup forwards fields 0–3 as two double pairs and field 6 as a float, skipping fields 4–5 in this path; the point evaluator uses perspective division and scales two reprojection differences by the stored scalar. Line setup forms segment differences and scales line coefficients by field 8 divided by segment length; the line evaluator projects four endpoints by depth and combines them with those coefficients. No fixed pixel-size or degree/radian conversion appears in these stages. Whether upstream rows are already calibrated and the point scalar's units remain unknown. RTTI gives two point residuals and four line residuals with parameter blocks [4,4,2,1].

The image-analysis loop's explicit matrix assembly is confirmed at raw 0x3416b0–0x341780. For each ordered pair with overlap count n_ij > 5, it reads logged normalized means L_ji and L_ij and a call-supplied scalar g=1.0. For i≠j, it adds M_ii += n_ij + 2g n_ij L_ji², M_ij += −2g n_ij L_ji L_ij, and b_i += n_ij. The q/r inputs use transposed flattened indices; the reversed traversal supplies the counterpart. This confirms the system terms but does not identify a unique higher-level loss interpretation or prove the solved parameters are gamma values.

The descriptor initializer's object+32 is a vector of 16 records at a 24-byte stride; each holds a nested rotated coordinate pattern. The traced 8×8 construction supplies 64 coordinate pairs per pattern, and builder raw 0x3a2020 appends 64-byte feature records with 64-byte descriptors. This resolves the 48-vs-64 stride confusion: the 24-byte entries are pattern headers, not output records or sample bytes.

The initial checkpoint43 scan did not locate constructor writers for tracker +0x50/+0x54 or GlobalFlowSolver +0x08/+0x0c/+0x10. Checkpoint44 later finds the native initializer and recovers those defaults; whether external callers overwrite them remains unobserved. Checkpoint 45 later proves that the four receivers use SimpleRunLengthImage vptr 0x50ed00: +0x58 fills active runs with 100 and +0x50 ingests dense masks. The earlier ExposureUnaryCostComputer address-point candidate 0x50d8c8 was incorrect for these calls. The following helper scales signed scores by ±1,000,000 for integer graph updates and extracts 0/1 labels; no later feathering or normalized blend-weight stage is identified. Checkpoint44 later recovers AlignmentTracker +0x50/+0x54 = 20.0/300 and embedded solver +0x08/+0x0c/+0x10 = 0/50/3; whether external callers overwrite those native constructor defaults remains unobserved. The additional session.meta writer, target-device preview format, and upstream bundle-adjustment row units are also unresolved. Full trace: [checkpoint 43](../google-camera-photosphere-checkpoint-43-queue-residual-and-render-follow-up.md).

## 2026-10-07 — checkpoint 44: match-row producers and native flow defaults

The AddImage feature path is connected end to end: raw 0x11d570 calls wrapper 0x126188, which calls extractor 0x3a2560; the extractor restores each feature position to the base-image grid before matching at raw 0x120600. Checkpoint 46 traces the stored point rows to float pixel-coordinate units (medium confidence; exact pixel-center semantics remain unproven). The +0x18 scalar is sqrt(num_inliers / point_cap): *param_3 is the maximum point-row count, while param_3[3] is a separate minimum raw-match threshold. The count comes from the out-parameter passed to raw 0x30f860; Ghidra's apparent zero numerator is a recovery artifact. Camera +0x88 conversion is used on temporary robust-fit records, not on stored rows. A second AddImage branch writes the same stride with 0.25 or 0.125 after a 0.9 metric test.

LineAlignerImpl's raw writer 0x316154 copies prepared endpoint floats and its +0x2c field into each 0x24-byte row. Constructor raw 0x303b08 initializes 25.0 at that field for the traced path. Endpoint preparation includes a positive feature-scale branch followed by camera-model dispatch; the helper/virtual target bodies are absent, so final coordinate units and calibration remain unresolved.

The native constructor path recovers AlignmentTracker +0x50=20.0f and +0x54=300, with embedded GlobalFlowSolver at tracker +0x78 set to +0x08=0, +0x0c=50, and +0x10=3. The focused scan confirms constructor defaults only, not a whole-image writer inventory: Ghidra VA `0x001ed94c` lies inside `FUN_001ed84c`, and `0x001edb58` has no containing function in this analysis. Later native, indirect, or external writes remain possible. Full trace: [checkpoint 44](../google-camera-photosphere-checkpoint-44-match-row-producers-and-flow-defaults.md).

## 2026-10-07 — checkpoint 45: seam receiver vtables and mask operations

The four SeamFinderGraphcut receivers are SimpleRunLengthImage objects. Incoming x2/x3 call vtable +0x58 with value 100; that entry maps to raw 0x39ce64 and fills active runs into a dense byte image. Incoming x6/x7 call +0x50 with dense-mask pointers; that entry maps to raw 0x39ca90 and ingests the dense image into run-length form. Their vptr raw 0x40ed00 (Ghidra 0x50ed00) is set by constructor raw 0x39c5d8. The former ExposureUnaryCostComputer candidate at 0x50d8c8 was the wrong vtable for these calls; its unary compute method is at +0x10 (raw 0x339600).

The outer path crops and updates run-length maps, dilates/clips bounds, and generates per-image projection masks. Checkpoint 46 traces optimal-seam mask preparation into full and low-resolution mask pyramids handed to blender machinery, but the exports still show no explicit feather ramp or normalized-weight equation. Full trace: [checkpoint 45](../google-camera-photosphere-checkpoint-45-seam-receiver-vtables-and-mask-ops.md); follow-up: [checkpoint 46](../google-camera-photosphere-checkpoint-46-point-rows-target-rings-and-runtime-leads.md).

## 2026-10-08 — checkpoint 46: point rows, target rings, and runtime leads

The matcher input field *param_3 is the point-row cap, and param_3[3] is a separate minimum raw-match threshold. Raw instructions establish the stored scalar as sqrt(num_inliers / point_cap). Point-row coordinates are matcher-emitted float base-image-grid values; camera conversion at vtable +0x88 applies only to temporary robust-fit records. Checkpoint 23 shows the scalar multiplies both point residuals; its source-level meaning remains unknown. Exact pixel-center semantics are unproven. Checkpoint 23 also gives the four line-incidence equations and HuberLoss(35); final line-row units/calibration remain unresolved. The alternate AddImage writer still stores 0.25 or 0.125 after a 0.9 metric test; its source-level weight meaning remains unknown.

Target branch Ghidra `FUN_002159fc` (raw ELF `0x1159fc`) reads generic config `+0x10` as overlap and `+0x14` as mode. Mode 0 calls `FUN_002147c4`, which produces complete azimuth rings with cosine-scaled counts and one target near each pole. The Java `InitTargets(float[])` call/reset/return bridge is known; native keyed target records are 0x28 bytes (key + nine orientation floats), and `FUN_0020f448` merges them. This does not link the Photo Sphere constructor's `0.40/0.325/0.40` arguments to the same config instance; concrete totals still require device intrinsics/FOV.

The seam xref follow-up reaches mask_generator_optimal_seam.cc mask preparation and low-resolution mask pyramids. RTTI confirms multiband blender classes, and a YUV mask consumer zeros chroma where all four mask bytes are zero; neither exposes final feathering or normalized-weight equations. The line trace finds 16-byte paired features and bilateral pruning before BA; checkpoint 23 recovers its four bidirectional line-incidence equations and HuberLoss(35). Final line-row units/calibration and point-scalar source meaning remain open. The native corpus has no Java/DEX, preview-format setup, or session.meta xref. Checkpoint 40 found no explicit Java retry/backoff, while exact worker cadence remains unresolved.

### Remaining targets

- Determine the exact `exf` call cadence and what happens after `AlignNextImage()` returns false. Checkpoint 40 found no explicit Java retry/backoff; checkpoints 5/43 show a missing-path item remains at the queue head.
- Locate any final seam feathering or normalized-weight stage after the SimpleRunLengthImage operations mapped in checkpoint 45.
- Determine whether any caller overwrites the recovered native AlignmentTracker/GlobalFlowSolver constructor defaults.
- Point rows are matcher-emitted float base-image-grid coordinates; exact pixel-center semantics and the scalar's source-level meaning remain open. Resolve line-row units/calibration; checkpoint 23 already documents the point/line equations and match losses.
- Verify the target device's preview byte format; the native JNI call omits Android's format enum.
- Check for additional session.meta writers and capture a runtime metadata file.
- Compute target totals from concrete camera intrinsics/FOV and verify which runtime config instance receives the Photo Sphere constructor overlaps (checkpoint 46).


## 2026-10-08 — checkpoint 47: residual equations and session/index invariants

The older row notes are reconciled against checkpoints 20 and 23: the observed GlobalFocalLength path uses HuberLoss(35) for point/line blocks and TrivialLoss for sensor blocks. Point-row scalars multiply both point residuals; their source-level meaning remains unknown. The four line residuals evaluate normalized, scale-weighted line triples in both view directions; final line-row units/calibration remain unknown.

The Java audit found no explicit retry/backoff around `AlignNextImage`. `p000.exf` drains currently queued paths into a batch and calls the void native method once per item. A missing-path item retained at the native queue head can be encountered again by later items in that same batch; this is queued work, not an explicit retry. The worker blocks when the queue is empty and has no autonomous timer/polling; existing-file processing failure consumes that entry. JADX's 41 reconstruction errors qualify exact local assignment ordering.

The native queue is FIFO, and the same decoded per-file image/path/camera/pose record goes to thumbnail creation and AlignmentEstimator. Finalization checks camera/thumbnail counts, uses index 0 for image-size setup, then passes two ordered pointer ranges through raw `0x3440ec` (Ghidra `0x004440ec`). AArch64 shows the helper collecting pointers in index order via vtable `+0x10`; raw `0x343e74` (Ghidra `0x00443e74`) copies both ranges into a 0x40-byte wrapper. The caller uses the result as `preview_rosette_`, but pointer-to-image identity remains unproven. Count and undo checks show synchronized bookkeeping, and the renderer/LineAligner expect matching cardinalities/shared indices. Target-generator indexing is traced for generic mode-1 rings and a fixed nine-target 3×3 wide-angle grid. The Java `InitTargets(float[])` bridge and 0x28-byte target record merge are known, but the generic config's origin and connection to constructor overlaps remain open; no runtime capture trace was found.

The blender follow-up recovered the full 972-line `FUN_00423f2c` decompile. It derives a contrast ratio from selected signed-short values, clips it to [1, 2.5], applies the magnitude-dependent gain `x * (r + k*x^2) / (1 + k*x^2)` to gated pyramid coefficients, then adds and saturates them. The byte path uses `k = 0.04`; higher short levels use `k = 2.4414062e-6`. This is contrast matching inside pyramid accumulation, not final per-pixel seam-weight normalization.

Full trace: [checkpoint 47](../google-camera-photosphere-checkpoint-47-residual-and-session-index-follow-up.md).

## 2026-10-08 — source and runtime follow-up

The reconstructed source-only JADX tree contains the Camera1 and worker sources; the native export archive itself does not. `p000.exf` batches currently queued paths and calls `AlignNextImage()` once per item. A missing-path item still at the native queue head can be retried indirectly by later entries in that same batch; no explicit retry/backoff, Java success result, timer, or autonomous empty-queue polling is present. The worker blocks on an empty queue; an existing-file processing failure consumes the item. JADX reports 41 reconstruction errors, so exact local assignment order is qualified.

Preview bytes reach `ProcessFrame` unchanged. Java reads active `Camera.Parameters.getPreviewFormat()` and uses it for callback-buffer sizing. The native conversion is NV21-compatible; the actual device format ID remains unknown.

The known native writer at raw `0x319b74` appends nine rows in order: version, filepath, full panorama width/height, cropped width/height, cropped left/top, and yaw correction. The parser also recognizes `source_photos_count`; Java reads additional timestamp/count/heading fields but has no writer or preseed. No second writer vtable slot was found in the inspected group, while indirect/runtime appends remain possible.

The main point scalar is `sqrt(num_inliers / point_cap)` and multiplies both point residuals; it is a residual scale with no recovered source field name. A second branch stores `0.25/0.125` after a `0.9` test. Camera ray triples are temporary outputs and separate from row `+24`. Line endpoint floats are scaled by camera-model dimension / feature dimension; physical calibration remains unresolved.

Target-generation notes separate JNI capture selector `0`, PhotoSphereTargetGenerator constructor selector `0` (fisheye selector `1`), and generic config mode `+0x14`. The constructor switch and overlap triplet `0.40/0.325/0.40` support the Photo Sphere ring layout. The Java `InitTargets(float[])` path and native keyed 9-float target records are traced, but the generic config linkage remains unresolved. Mode 0 uses nested truncation before cosine; mode 1 uses `int(2π / ((1-overlap) * FOV))`; 3×3 neighbor mapping is recovered.

Focused Ghidra run [37715269158](https://github.com/Persie0/Playground/actions/runs/37715269158) completed successfully. The latest source/native readback is [reader run 37715715351](https://github.com/Persie0/Playground/actions/runs/37715715351). The accumulator exposes a contrast-matching coefficient update but no final per-pixel seam weights/normalization. FIFO and same-record thumbnail/alignment inputs are supported; the preview helper's pointer collection and wrapper copying preserve order, but pointer-to-image identity remains unproven. The focused flow scan confirms constructor defaults only and does not exclude later native, indirect, or external writes.

## 2026-10-08 — checkpoint 48: rosette decompiler allocator error

A new instruction-level verification resolves the misleading `FUN_004440ec` decompile. Ghidra marked allocator `FUN_004f19f4` as non-returning even though its exported body returns after successful `malloc`. At raw ELF `0x344138`, the rosette helper calls that allocator; at `0x34413c` it immediately reads the returned `x0` to compute an end pointer, then initializes the pointer range with `memset`. Hence the earlier apparent early termination in the helper was a **decompiler prototype/control-flow error**, not evidence that construction is absent. This advances the preview-rosette problem but does not yet prove all image pointer identities.

The companion constructor `FUN_00443e74` verifies image/camera/orientation cardinality and copies the ordered pointer and orientation ranges. The exact index-to-source correspondence and helper return contract still require the corrected complete decompile.

A four-track Ghidra matrix was started in the **public Playground** repository (run [37771126182](https://github.com/Persie0/Playground/actions/runs/37771126182)): rosette retyping, seam/blender, flow/line matching, and targets/metadata. Results must be reviewed before promoting further algorithmic claims.

Full detail: [checkpoint 48](../google-camera-photosphere-checkpoint-48-rosette-allocator-boundary.md).

## 2026-10-08 — checkpoint 49: raw ARM64 closes preview-rosette construction

The previous helper boundary `FUN_004440ec` is **now recovered from raw AArch64**: Ghidra's original function body omitted two normal-path ranges as well as misclassifying returning allocator `FUN_004f19f4`. Full raw extraction [37771553339](https://github.com/Persie0/Playground/actions/runs/37771553339) establishes the count check, `8 * count` camera-model pointer array allocation, per-element provider vcall `+0x10`, `0x40`-byte rosette allocation, `FUN_00443e74` construction with model pointers/orientations/image accessor, cleanup, and return. **Those are camera-model pointers, not JPEG/image pointers**; downstream source-image identity/order remains unresolved.

The four-track [public Playground run 37771126182](https://github.com/Persie0/Playground/actions/runs/37771126182) finished with four successful jobs (rosette, seams, flow-line, targets-meta). The existing seam pyramid update is not a final seam-weight formula. The line-processing path newly establishes a `NEON_scvtf(...,4)` fixed-point-to-float intermediate (divide by 16), followed by per-feature coordinate mapper processing; bundle-adjustment row calibration remains unknown. Metadata xrefs distinguish a known native writer, parser, and path consumer without proving dynamic runtime appends. Runtime camera format/FOV, actual `session.meta` values, and autonomous retry behavior remain device/session questions.

Full detail: [checkpoint 49](../google-camera-photosphere-checkpoint-49-rosette-raw-and-gap-sweep.md).

## 2026-10-08 — checkpoint 50: graph-cut costs and target/flow branches

Readback of the successful seam/flow/target native artifacts (public [reader run 37771812144](https://github.com/Persie0/Playground/actions/runs/37771812144)) recovers **two exact scalar seam-cost kernels**: selected-span color differences `abs(d0) + sqrt(d1²+d2²)` in `FUN_004390a8`, and luminance-driven unary cost `scale * max(abs(min(L, 255-L) - 128) - 78, 0), where L = 0.2989*c0 + 0.5871*c1 + 0.114*c2` in `FUN_00439600`. Both have NEON paths. `FUN_00421718` confirms three-channel output packing; a final seam-label selection and multiband normalization are still unproven. `InitTargets` forwards a native config struct and `FUN_002159fc` branches on selector `config+0x14` (0 or 1); runtime choice/FOV remain unknown. The optical-flow iteration count is read from mutable solver struct `+0x0c`, so constructor defaults alone cannot establish runtime iteration count. Details: [checkpoint 50](../google-camera-photosphere-checkpoint-50-seam-cost-and-flow-targets.md).

**2026-10-08 scalar unary correction:** The seam-cost function first transforms luminance `L` to `B = min(L,255-L)` before applying `scale * max(abs(B-128)-78,0)`; for `L` within `[0,255]`, this is `scale * max(50-B,0)`. The earlier shortcut using `abs(L-128)` directly was not exact. See the amended checkpoint 50.


## 2026-10-08 — checkpoint 51: rosette, seam and flow follow-up

A second four-track parallel native investigation completed successfully in **public Playground**, [sweep 37774014407](https://github.com/Persie0/Playground/actions/runs/37774014407) and [readback 37774402113](https://github.com/Persie0/Playground/actions/runs/37774402113). The Ghidra rosette function body was repaired to a contiguous address range and its allocator marked returning; the call graph now includes `FUN_00443e74`, `memset`, `free`, but **C output remains truncated**. Full raw ARM64 remains authoritative. Separate `session_storage.cc` callsite `FUN_0041a6bc` constructs a rosette through the same helper.

`FUN_00421fb0` provides explicit three-channel (0/1/2) blender passes. `FUN_0042a24c` and `FUN_0042a3d8` are cleanup/destructor paths, **not** final weight normalization; `FUN_00423bc4` merges sparse boundary-map coordinates/coefficient integers. `FUN_00423310` clips and dispatches the actual cropped output blend through an unresolved virtual method. The graph-cut image cost/unary stage includes separable odd-window local max filtering via `FUN_0049c2bc`/`FUN_0049bca4`.

`FUN_001f327c` writes little-endian `0x0000000f00000003` at solver offset `+0x0c`: default `+0x0c=3` (used as the global-flow iteration limit) and `+0x10=15`. The defaults are proven, but overrides remain unexcluded. Target geometry upstream `FUN_002158fc` calculates angular FOV from image dimensions and focal parameters; JNI `FUN_001ef8f8` emits `NewTarget(int,float[9])` from native 0x28-byte rows. Runtime target mode, counts and source-file identity remain unknown.

Full analysis: [checkpoint 51](../google-camera-photosphere-checkpoint-51-native-gaps-and-dispatch.md).


## 2026-10-08 — checkpoint 52: downstream JPEG paths and session size

The [third parallel public Playground sweep #37774803025](https://github.com/Persie0/Playground/actions/runs/37774803025) completed all three jobs successfully, and [readback #37775166760](https://github.com/Persie0/Playground/actions/runs/37775166760) printed the source/target/blend evidence. Native `CreateThumbnailImage` (`0x001f002c`) consumes source and output paths, prepares a thumbnail and passes JPEG quality `0x5a = 90` to `FUN_00447c9c`. That is thumbnail encoding quality, **not a verified capture photo or final panorama quality**. `FUN_00447a54` reads binary files fully into memory and verifies fread/fclose; `FUN_00447884` separately checks `stat`.

Session parameter function `FUN_0021874c` recognizes three size codes, applies preset pixel budgets, and defaults to 8,000,000 for unrecognized codes. The target-generator-type switch `FUN_002189d8` remains decompiler-truncated by the allocator issue. `FUN_00425770` wraps an **8-bit** source image; `FUN_004252b0` traverses mask boundaries but its missing normal allocator branches prevent a verified complete algorithm. The final virtual blend pixel kernel/weight normalization and index-to-source photo identity remain open.

Full analysis: [checkpoint 52](../google-camera-photosphere-checkpoint-52-thumbnail-io-and-session-size.md).

## 2026-10-08 — checkpoint 52: blender virtual dispatch and thumbnail source path

[Checkpoint 52](../google-camera-photosphere-checkpoint-52-downstream-dispatch.md) reviews the successful [Playground downstream native sweep](https://github.com/Persie0/Playground/actions/runs/37774803025) and [readback](https://github.com/Persie0/Playground/actions/runs/37775166760). The final cropped three-channel 8-bit blender output at `FUN_00423310` uses an object from `FUN_0043e930` and a virtual `+0x10` method; the implementation and final seam weights remain unresolved. `FUN_0042b114` zeroes 16-bit samples wherever its byte mask is zero, not a normalized-weight operation. `FUN_004252b0` appears to gather edge coordinates but its allocator-dependent decompile is incomplete. The JNI thumbnail path `0x001f002c` decodes an input image, transforms it, and encodes an output at quality **90**; no rosette-to-JPEG index identity is yet proved. The source-index sweep also identifies a `ground_truth.txt` auxiliary path, not evidence that camera frames use that filename.

A new [public Playground allocator-retyping sweep](https://github.com/Persie0/Playground/actions/runs/37775776268) examines the factory, virtual dispatch, and the malformed boundary-copy routines against the verified native binary. Results are provisional until the run finishes and raw ARM64 is reviewed. No private-repository Actions runs were used.

## 2026-10-08 — checkpoint 53: native blender factory and exact vtable address

[Checkpoint 53](../google-camera-photosphere-checkpoint-53-blender-factory-vtable.md) follows [Playground factory-repair run 37776195257](https://github.com/Persie0/Playground/actions/runs/37776195257). The raw ARM64 body of `FUN_0043e930` is now recovered: it allocates a 0x48-byte object, writes vptr `0x0050da08`, stores its incoming parameter at `+0x08`, initializes two pointer slots at `+0x10/+0x20`, and zeroes several bookkeeping fields. The `FUN_00423310` final output crop calls the vtable's `+0x10` slot, whose **pointer is stored at `0x0050da18`**. This locates the dispatch data, not the concrete native method yet. Ghidra C still truncates after malloc even when its function body and allocator return flag are repaired; raw ARM64 is definitive. A targeted dereference/decompile was launched in the public Playground workflow. Actual weighting/normalization remains unproven.

## 2026-10-08 — checkpoint 54: resolved blender virtual target and sampling-grid build

[Checkpoint 54](../google-camera-photosphere-checkpoint-54-blend-sampling-grid.md) and successful [public Playground run 37776718323](https://github.com/Persie0/Playground/actions/runs/37776718323) resolve the blender factory's `0x0050da08` vtable entries: `+0x00 -> FUN_0043e970`, `+0x08 -> FUN_0043e9e0`, and **`+0x10 -> FUN_0043ea50`**. The concrete method accepts **10-pixel grid spacing** on the crop path, allocates two single-channel 32-bit sampled grids, invokes an input-accessor virtual method for 2D float results, and stores `-1.0f` to both grid planes on failure. For a mode below 2, it calls **`FUN_0043eda4`** once per output grid-row band. This proves a concrete sampling-grid stage, not normalized color/seam weights. The alternate mode >=2 branch is partially truncated in Ghidra due a later allocator call; runtime projection identity and exact output interpolation remain unresolved.


## 2026-10-08 — checkpoint 53: concrete blend virtual mapping + projection factory

Successful [public Playground allocator repair 37776472158](https://github.com/Persie0/Playground/actions/runs/37776472158), [vtable trace 37776718323](https://github.com/Persie0/Playground/actions/runs/37776718323), and [independent raw ARM64 objdump 37776902153](https://github.com/Persie0/Playground/actions/runs/37776902153) now resolve `FUN_00423310`'s virtual `+0x10` blender dispatch: `FUN_0043e930` allocates a 72-byte object, sets vtable `0x0050da08`, and slot `+0x10` points to **`FUN_0043ea50`**. This method builds two single-channel float32 mapping grids with `ceil(width/10)+1 × ceil(height/10)+1` vertices, samples a source virtual mapping function at each vertex, assigns **-1.0** to failed mapping coordinates, then calls `FUN_0043eda4` per grid-row interval in the simple path. It is a **spatial resampling/warp stage**, not the final normalized blend-weight formula.

The previously truncated session-type switch `FUN_002189d8` is conclusively the **output projection-camera factory**, not a target-orientation generator. Standard Photo Sphere/horizontal/calibration use the equirectangular camera constructor `FUN_004305bc(512)`; vertical uses the rotated version `FUN_0041b154(512)`; wide-angle passes dimensions `512`, `682/384` and a `120/160` float to `FUN_00431344`; fisheye passes `512,512,180.0` to `FUN_00430978`. Mode-to-camera mapping is consistent with previously recovered capture types. Preset pixel budgets of **8/26/70 MP** had already been established; the invalid-size fallback is 8 MP.

Remaining: internal warp interpolation `FUN_0043eda4`, virtual source-camera mapper, parallel mapping branch, seam labels and normalized blending, runtime source-to-target/metadata.

Full detail: [checkpoint 53](../google-camera-photosphere-checkpoint-53-concrete-blend-mapper.md).

## 2026-10-08 — checkpoint 55: fast pixel mapper bilinear warp and parallelism

[Checkpoint 55](../google-camera-photosphere-checkpoint-55-fast-pixel-mapper.md) follows the successful [public Playground interpolation run 37777415222](https://github.com/Persie0/Playground/actions/runs/37777415222). The grid-band worker **`FUN_0043eda4`** references `cityblock/portable/imaging/fast_pixel_mapper.cc`, checks four warp-grid corners, and applies an explicit **bilinear interpolation of two source-coordinate float planes** for cells with valid corners; mixed-validity cells fall back to **per-pixel virtual reprojection** and cells without valid corners zero their outputs. Each resulting coordinate pair is clamped and passed to **`FUN_00216f7c`** (`WImageUtil::BilinearInterpolate(image,x_f,y_f,dest)`), advancing a three-byte output pixel pointer. This establishes a fast sparse-grid **image warp**, not seam alpha normalization.

The alternative `FUN_0043ea50` branch for worker argument **>=2** constructs a threadpool using `FUN_004482f0` and starts workers with `FUN_004488d8`; its actual task partitioning is obscured by another allocator-induced C truncation. Its caller sources this value from blender object `+0x200`. Next: low-level sample rounding/channel order in `FUN_00216f7c`, source projection accessor implementation, and threaded job construction after raw ARM64 `0x0043ecdc`. Runtime thread count and full seam/multiband normalization remain unresolved.


## 2026-10-08 — checkpoint 54: fast pixel mapper's bilinear grid and three validity paths

The [public Playground two-track Ghidra sweep 37777470805](https://github.com/Persie0/Playground/actions/runs/37777470805) finished with **two successful jobs**. Independent [ARM64 objdump 37777618476](https://github.com/Persie0/Playground/actions/runs/37777618476) also passed. `FUN_0043eda4` in `cityblock/portable/imaging/fast_pixel_mapper.cc` is now decompiled. Its caller `FUN_0043ea50` creates x/y float-coordinate grids with **10-pixel step**, yielding `ceil(W/10)+1` by `ceil(H/10)+1` vertices.

Per tile: if all four mapped x corners are **strictly positive**, bilinearly interpolate source x/y coordinates across interior pixels with weights `(1-u)(1-v),u(1-v),(1-u)v,uv`; then clamp to source image bounds and call `FUN_00216f7c` (`WImageUtil::BilinearInterpolate`) for 3-byte RGB output. If some but not all corners are positive, compute full source mapping independently for each pixel before sampling. If none are positive, zero-fill that tile. This is the key high-throughput warp/edge fallback pattern, **not final seam blending**.

`FUN_00431344` in the separate projection track initializes a camera model and tail-calls `FUN_00431118`; the wide-angle `512,682/384,120/160` factory arguments remain instruction-confirmed but not fully semantically named.

Next: exact sampler `FUN_00216f7c`, camera-mapper virtual callback, threaded branch, then final seam/weight normalization. Full proof: [checkpoint 54](../google-camera-photosphere-checkpoint-54-fast-pixel-mapper.md).

## 2026-10-08 — checkpoint 56: exact three-channel bilinear sampling

[Checkpoint 56](../google-camera-photosphere-checkpoint-56-bilinear-sample-kernel.md) documents successful [public Playground sampler run 37778098025](https://github.com/Persie0/Playground/actions/runs/37778098025). **`FUN_00216f7c`** checks `0<=x<=width-1` and `0<=y<=height-1`, uses the input image's row byte stride, samples three adjacent 8-bit channels independently with four-pixel bilinear interpolation, uses replicated last-column/last-row neighbors at boundaries, and writes each channel as **`trunc(interpolated+0.5)`**. Out-of-bounds calls return false without writing destination pixels. Channel ordering (RGB/BGR) is not established.

Threadpool constructor **`FUN_00448048`** receives requested worker count and queue capacity `0x7fffffff`; zero requested threads warns and falls back to one. Worker start **`FUN_0044b2ec`** configures POSIX pthread attributes and stack size (constructor default `0x1e8000`). Exact task distribution inside the fast mapper's parallel branch remains unrecovered. The traced fast warp sample is now implementable accurately; the whole panorama pipeline, camera projection source, seam selection, and final multiband weight normalization are **not** completely reconstructed.


## 2026-10-08 — checkpoint 55: exact 8-bit bilinear source sampling + linear-camera geometry

The [public Playground three-track sweep 37778110601](https://github.com/Persie0/Playground/actions/runs/37778110601) passed all three jobs. `FUN_00216f7c` implements `WImageUtil::BilinearInterpolate` for interleaved three-channel uint8 samples: accept inclusive `0..width-1` / `0..height-1` coordinates, choose source neighbors with row stride and repeated right/bottom edge pixel, horizontally lerp each pair, then vertically lerp, finally convert with `uint8(int(value+0.5f))`. Out-of-range positions return false. This provides exact recovered scalar rounding semantics for the source-color sampler, **separate from** checkpoint 54's bilinear source-*coordinate* tile mapper and **not** the final panorama mask normalization.

The `linear_camera.cc` initializer `FUN_00431118` writes width/height, principal point `((width-1)/2,(height-1)/2)` and field-of-view times the native conversion factor `DAT_00161ae0`, then calls `FUN_00431954`. Therefore the wide-angle mode's `120/160` constants are field-of-view inputs and `512,682/384` are camera dimensions. Exact conversion-factor bits and downstream focal normalization remain to be established. The third callback trace reiterates an allocator-truncated factory; input source context/vtable remains unresolved.

Complete reference and pseudocode: [checkpoint 55](../google-camera-photosphere-checkpoint-55-rgb-sampling-and-camera-fov.md).


## 2026-10-08 — checkpoint 56: exact FOV radians constant and calibrated pinhole focal length

The [public Playground focal trace 37778822211](https://github.com/Persie0/Playground/actions/runs/37778822211) **passed**. Ghidra memory read confirms `DAT_00161ae0` at `0x00161ae0` contains IEEE-754 double **`0x3f91df46a2529d39` = `0.017453292519943295`**, exactly `π/180`. Linear camera `FUN_00431118` multiplies FOV **degrees** by that factor and stores radians as float at camera offset `+8`. `FUN_00431954` then computes `f = (image_width*0.5f) / tanf(fov_radians*0.5f)`, storing `fx=fy=f` at `+0x0c/+0x10` and `1/f` at `+0x14/+0x18`. The optical center is `((W-1)/2,(H-1)/2)` at `+0x1c/+0x20`, image dimensions at `+0x24/+0x28`.

This fully resolves the linear output-camera model for wide-angle mode 3. Variant 0 uses `512×682, 120°`; variant 1 uses `512×384,160°`. This is **not** a physical device lens calibration or standard Photo Sphere target FOV. Full detail: [checkpoint 56](../google-camera-photosphere-checkpoint-56-exact-fov-focal-calibration.md).


## 2026-10-08 — checkpoint 58: four-way seam/blend/source/thread result

All four public [Playground Ghidra jobs #37781846431](https://github.com/Persie0/Playground/actions/runs/37781846431) passed, as did the [independent AArch64 run #37781880248](https://github.com/Persie0/Playground/actions/runs/37781880248). Threadpool `FUN_004482f0` constructs a requested-count pool, `FUN_004488d8` starts worker slots once (`thread/threadpool.cc`, `!started_` check), and `FUN_0044834c` shuts down and tears down queues/workers after row-band jobs, calling `FUN_0044b6b0` for every worker (join/wait behavior not yet platform-verified). Task descriptors are 48 bytes per interval as in checkpoint 57.

Recovered two related blender dispatch vtables: `0x0050d010` with `+0x38→FUN_0042114c` and `0x0050d0c8` with `+0x38→FUN_00421fb0`; both process the three image channels through `FUN_00423f2c`. `FUN_0042a474` returns fixed-point pyramid level image dimensions; `FUN_0042a3f0` counts levels, neither normalizes blend weights.

Seam mask `FUN_004380dc` constructs an RLE receiver `FUN_0049c5d8`, sets mosaic dimensions through vcall `+0x68`, adds per-image masks via `+0x80`, returns receiver `+0x70`; a negative left image-bound results in a **second mask submitted with horizontal shift +mosaic width**. The actual graph cut and final per-pixel weight normalization are **still unresolved**.

Source image geometric mapping is virtual `[param_4→vtable+0x10]` where `FUN_00423310` passes `param_4` to factory `FUN_0043e930`, stored at mapper `+0x08`. No constructor provenance yet confirms the concrete image-coordinate callback. Full detailed evidence: [checkpoint 58](../google-camera-photosphere-checkpoint-58-four-way-gap-results.md).

## 2026-10-08 — checkpoint 58: seam mask generator wraparound and dispatch

[Checkpoint 58](../google-camera-photosphere-checkpoint-58-seam-wraparound-mask-generator.md) reviews [public four-gap Ghidra sweep 37781846431](https://github.com/Persie0/Playground/actions/runs/37781846431). `FUN_004380dc` checks equal counts of mask pointers and 16-byte bounds rectangles, initializes a polymorphic mask generator for positive mosaic width/height (virtual `+0x68`), submits each mask+rectangle (virtual `+0x80`), and duplicates entries with **left<0** after shifting the rectangle horizontally by **+mosaic width**. The generator finalizes over the full mosaic rectangle (virtual `+0x70`) before destruction (virtual `+0x08`). This establishes a concrete **horizontal seam-wraparound input path**, not the graph-cut optimizer's label assignment. The next key gap is factory `FUN_0049c5d8` and the concrete generator vtable. `FUN_00437958` also combines bounds from a mapper and applies a four-pixel margin; exact clipping remains partly ambiguous in current C output.

## 2026-10-08 — checkpoint 59: resolved run-length mask aggregator vtable

[Checkpoint 59](../google-camera-photosphere-checkpoint-59-mask-generator-run-length-merge.md) uses successful [public Playground vtable sweep 37782849675](https://github.com/Persie0/Playground/actions/runs/37782849675) and [factory ARM64 run 37782641221](https://github.com/Persie0/Playground/actions/runs/37782641221). The seam-mask factory `FUN_0049c5d8` allocates a **40-byte** zero-initialized receiver with vtable `0x0050ed00`. Its **`+0x08 -> FUN_0049c6d0`** destructor, **`+0x68 -> FUN_0049d07c`** row-storage initializer, **`+0x70 -> FUN_0049d170`** result finalizer, and **`+0x80 -> FUN_0049d824`** per-row run-length mask insertion are resolved. It maintains 24-byte per-row containers of 8-byte horizontal spans, translates source spans by mask rectangle offsets, sorts and merges overlapping/adjacent runs, and supports negative-X panorama wrap via the caller's second +width submission. The finalizer's output construction remains truncated after `FUN_004f19f4` despite allocator return retyping; raw instructions after that call and precise run-end semantics are the next checks. This is a mask-composition utility, **not** proof of graph-cut seam-label selection or normalized multiband alpha weights.


## 2026-10-08 — checkpoint 59: IBFS max-flow, pthread join, and exact RLE virtual dispatch

[Public Playground five-track sweep 37782634803](https://github.com/Persie0/Playground/actions/runs/37782634803) passed **5/5** native jobs. `FUN_0043d52c` and `FUN_0043d6f8` store IBFS graph terminal/edge capacity data; `FUN_0043df98` grows/augments alternating IBFS trees and calls `FUN_0043dc58` when complete (`research/bigml/mrf/maxflow/ibfs.cc`). Therefore **vtable `0x0050d988`/`0x0050d9b8` belong to IBFS graph-cut machinery, not source camera coordinate mapping** (correcting prior candidate assumption). `FUN_00439b0c` delegates its cut/cost computation to `FUN_0043ad54`, a direct next lead. Final seam-mask node-to-pixel label readback still needs linking to caller.

`FUN_0044b6b0` calls **`pthread_join`** and `FUN_0044b2ec` starts pthread workers, resolving checkpoint 57's thread-pool cleanup semantics. Worker count zero explicitly falls back to one in `FUN_00448048` (positive queue capacity enforced); row-task queue submission is `FUN_00448978`.

Native `FUN_0049ce64` expands inclusive run ranges into uint8 mask pixels; `FUN_0049c5d8` allocates 40-byte mask receiver and sets vptr `0x0050ed00`, validated by [raw ARM64 #37782641221](https://github.com/Persie0/Playground/actions/runs/37782641221). A separate successful [vtable run #37782949059](https://github.com/Persie0/Playground/actions/runs/37782949059) resolves the dynamic seam-mask methods to `+0x68→FUN_0049d07c` (set width/height), `+0x70→FUN_0049d170` (extract cropped output, decompiler truncated by allocator), and `+0x80→FUN_0049d824` (merge shifted RLE runs with sorted coalescing). This confirms the horizontal wrap-merge path; the graph-cut optimal labels and final multiband weights remain open.

YUV output `FUN_00420998` writes neutral `0x80` U/V chroma when all four source texels of a 2×2 tile are zero and falls back from failed YUV JPEG writing to RGB JPEG. Complete analysis: [checkpoint 59](../google-camera-photosphere-checkpoint-59-ibfs-graphcut-and-joined-workers.md).

## 2026-10-08 — checkpoint 60: run-length image crop finalizer fully traced at instruction level

[Checkpoint 60](../google-camera-photosphere-checkpoint-60-rle-finalizer-crop.md) reconstructs the missing `FUN_0049d170` output path from [successful raw ARM64 run 37783500177](https://github.com/Persie0/Playground/actions/runs/37783500177). Despite Ghidra C truncation at malloc, the native function allocates another **40-byte run-length object** with the **same vtable `0x0050ed00`**, initializes its dimensions to inclusive requested rectangle width/height, intersects each stored per-row run with `[crop.left,crop.right]`, translates endpoints into crop-local coordinates, and invokes the output object's virtual `+0x38` row setter. It restricts Y iteration to source rows intersecting the crop. The run-order comparator `FUN_0049e5b4` is exactly signed `start_a < start_b`, with no second tie-break. This is run-length mask clipping, not color blending. The setter method `FUN_0049c8e8` still requires confirmation; the project now has an actionable portable algorithm for this crop stage.

### Checkpoint 60 row-setter verification

The successful [public row-setter disassembly 37783652564](https://github.com/Persie0/Playground/actions/runs/37783652564) resolves the finalizer's virtual `+0x38 -> FUN_0049c8e8`: it computes the destination row container as `rows+index*24`, checks self-assignment, and tail-calls `FUN_001374e4` with the temporary source run-vector `[begin,end)`. [Checkpoint 60](../google-camera-photosphere-checkpoint-60-rle-finalizer-crop.md) now includes the exact ARM64 trace. The remaining helper controls vector capacity/ownership; its allocation mechanics do not change the proven crop-and-assign semantics.


## 2026-10-08 — checkpoint 60: graph-cut labels written back into final two seam masks

The successful [raw seam-selection disassembly #37783771481](https://github.com/Persie0/Playground/actions/runs/37783771481) and [complete-range public artifact readback #37784083006](https://github.com/Persie0/Playground/actions/runs/37784083006) recover the executable **post-allocator** portion of `FUN_0043ad54` (`seam_selection.cc`), previously lost by Ghidra's false allocator `noReturn`. The native path indexes active RLE pixels with sequential **32-bit node IDs**, sets graph terminal costs with `FUN_0043bd4c`, neighbor costs with `FUN_0043bd68`, calls `FUN_0043bd94` before label reads, and tests each result against **zero** to clear the corresponding pixel in **one of two 100-valued dense seam masks**. Finally each mask is encoded into RLE by receiver vtable `0x0050ed00+0x50 → FUN_0049ca90`.

Two directly confirmed graph values: strong terminal penalty **10,000,000.0** (AArch64 double `0x416312d000000000`) and a positive neighbor-cost additive float **~0.01f** (`0x3c23d70a`). The exact edge/node helper semantics are under targeted Ghidra investigation, and the final multiband blend mask normalization is **not** yet proved.

See [checkpoint 60](../google-camera-photosphere-checkpoint-60-graphcut-labels-to-seam-masks.md); concurrent public [helper matrix #37784150244](https://github.com/Persie0/Playground/actions/runs/37784150244) traces graph helper implementations, IBFS readback and blend accumulation.


## 2026-10-08 — checkpoint 61: signed graph unary, exact capacity scale, fixed-point pyramid state

All three public [helper jobs #37784150244](https://github.com/Persie0/Playground/actions/runs/37784150244) passed. `FUN_0043bcd8` creates the node/unary array (8 bytes per node); `FUN_0043bd4c` performs **`unary[node] += cost_a - cost_b`** in double precision; `FUN_0043bd68` dispatches neighbor edges via graph vtable `+0x18`; `FUN_0043bd94` converts positive/negative accumulated unary to **signed-choice int64 capacity magnitudes by multiplying 1,000,000.0 and truncating**, feeds opposite source/sink terminals using vtable `+0x20/+0x28`, invokes graph solve vcall `+0x30`, then allocates the label array. The final result's 0-vs-nonzero comparison and per-pixel choice between two 100-valued seam masks is already confirmed by checkpoint 60.

`FUN_00422ffc` seeds the first image section's bytes to `0x80`, subsequent levels' 16-bit elements to `0x8000`. `FUN_0042a6a4` applies masks to the multi-level sections, zeroing coefficients where masks are zero; `FUN_00423f2c` contains contrast matching but not yet a proven universal final normalized blend-weight formula. The Ghidra allocator branch and portions of the large image accumulator remain decompiler-truncated.

Full verified interpretation: [checkpoint 61](../google-camera-photosphere-checkpoint-61-signed-unary-and-pyramid-initialization.md).


## 2026-10-08 — checkpoint 62: exact post-solve cut labels recovered

The independent public [AArch64 extraction #37785008166](https://github.com/Persie0/Playground/actions/runs/37785008166) passed and recovered `FUN_0043bd94` **after** the allocator where Ghidra cut off its C. Graph solver virtual **`+0x30`** executes the cut. The function allocates a zeroed int32 label array of length `num_nodes` and for each node invokes solver virtual **`+0x40`**, storing **1 exactly when the native class result equals 1, otherwise 0** (`cmp w0,#1; cset w9,eq; str w9`). Native terminal double capacity multipliers `±1,000,000` are verified from bits `0xc12e848000000000`/`0x412e848000000000` and `fcvtzs` integer truncation at `0x33bdf8`. This completes the **graph solver → binary pixel labels → two seam masks** handoff together with checkpoint 60's mask writeback.

Remaining: concrete solver class slot meanings/source-sink orientation, edge capacity conventions, and **final normalized multiband color blending** and runtime lens/photo metadata. [Checkpoint 62](../google-camera-photosphere-checkpoint-62-exact-cut-label-readback.md).

## 2026-10-08 — checkpoint 63: concrete IBFS instance, source/sink capacities, cut-array accessor

[Checkpoint 63](../google-camera-photosphere-checkpoint-63-concrete-ibfs-vtable.md) uses successful public Playground [IBFS constructor trace 37785874847](https://github.com/Persie0/Playground/actions/runs/37785874847) and [GOT relocation/label getter 37786084672](https://github.com/Persie0/Playground/actions/runs/37786084672). `FUN_0043bef0` allocates a **456-byte** solver then initializes it via `FUN_0043c160`; native GOT relocation `raw 0x414470 -> 0x40d978` and constructor's **+0x10** select the concrete vtable at **Ghidra 0x50d988**. The solver's virtual **+0x20** gets **source** index from `solver+0x0c`; **+0x28** gets **sink** index from `solver+0x10`; +0x10 adds terminal capacity; +0x18 adds graph edge; +0x30 solves IBFS; +0x40 returns `int32` label from `solver+0x158`. This resolves graph wrapper unary sign direction: `unary<0` gives **source → pixel node** with `trunc(-unary*1e6)` capacity, `unary>=0` gives **pixel node → sink** with `trunc(unary*1e6)`. The wrapper maps exactly native label `1` to binary seam-label `1`; what that internal label means relative to source/sink is the remaining IBFS partition-state question. Graph mask values remain **0/100**, distinct from final multiband weights. No private Actions were used.

## 2026-10-08 — checkpoint 64: sink-side IBFS labels proven via positive residual flood

[Checkpoint 64](../google-camera-photosphere-checkpoint-64-sink-reachable-labels.md) follows successful public raw AArch64 runs [37786412996](https://github.com/Persie0/Playground/actions/runs/37786412996) and [37786537007](https://github.com/Persie0/Playground/actions/runs/37786537007). After solve, `FUN_0043dc58` reserves/uses the same `int32` label array at **`solver+0x158`** read through IBFS vtable **`+0x40`**. It explicitly sets **`label[sink_id]=1`** using the sink index from solver **`+0x10`**, then traverses graph adjacency and writes **`label[neighbor]=1`** only if not already visited and a corresponding signed 64-bit residual capacity is **>=1**. The solver's returned label **1 therefore denotes its sink-reachable partition**, resolving checkpoint 63's naming uncertainty. Photo Sphere wraps this as `==1 → binary 1` and clears one of the two prefilled 100-valued seam masks; exactly which image's mask is cleared still requires source argument tracing. Final multiband weight normalization and runtime source-camera mapping remain separate open areas.

## 2026-10-08 — checkpoint 65: exact cut partition to first/second input-mask selection

[Checkpoint 65](../google-camera-photosphere-checkpoint-65-label-to-mask-inputs.md) is derived from the successful [public raw AArch64 mask-register trace 37786923444](https://github.com/Persie0/Playground/actions/runs/37786923444), checked against [seam selection 37783771481](https://github.com/Persie0/Playground/actions/runs/37783771481) and the sink-labeled IBFS flood in checkpoint 64. In `FUN_0043ad54`, input RLE **arg x2** fills first dense mask at `sp+0x78` with **100**; input RLE **arg x3** fills second at `sp+0x68` with **100**. The pixel cut selector uses `x23=&second_image.slot+8`, `x24=&first_image.slot+8`, then `cmp label,0; csel x10,x23,x24,eq; strb 0`. Therefore **label 0 (not sink-reachable) clears second mask and preserves first**; **label 1 (sink-reachable) clears first and preserves second**, for graph-covered pixels originally active. It then converts the two dense byte masks to RLE through vtable `+0x50`. This closes the cut side → input-mask identity gap without identifying which upstream captured JPEG is `x0` or `x1`. Source-camera mapping and multiband normalized weights are still open.


## 2026-10-08 — checkpoint 66: shared blender x3 mapper provenance and final pyramid collapse dispatch

Successful public Playground [three-track Ghidra run #37786965639](https://github.com/Persie0/Playground/actions/runs/37786965639), [ARM64 blender callsite run #37787419121](https://github.com/Persie0/Playground/actions/runs/37787419121), and [finalizer raw run #37787019646](https://github.com/Persie0/Playground/actions/runs/37787019646) established that **both** blender vtable `+0x38` methods (`FUN_0042114c`, `FUN_00421fb0`) pass their original argument register **`x3` unchanged** into `FUN_00423310`, which constructs fast pixel mapper `FUN_0043e930(x3)`. This is the immediate native source-coordinate callback pointer provenance, not yet the concrete source mapping class/vtable from its outer caller.

Shared blender virtual `+0x40`, **`FUN_0042169c`**, performs three pyramid output stages at object offsets `+0x50,+0xd8,+0x160`: it calls **`FUN_0042cb18(pyramid,object+0x14)`** if both `object[0x0a] != 0` and `mode&1`, otherwise **`FUN_0042b348(pyramid)`**. `FUN_00421718` interleaves three single-channel byte images, and `FUN_00420dec` returns a minimum-4-level `1<<(N-1)` alignment scale. The mathematical output kernels remain to be examined; **no final normalized blend equation claimed**. Full [checkpoint 66](../google-camera-photosphere-checkpoint-66-blender-collapse-and-source-registers.md), with concurrent [pyramid-collapse Ghidra run #37787296307](https://github.com/Persie0/Playground/actions/runs/37787296307).


## 2026-10-08 — checkpoint 67: fixed-point inverse pyramid and actual byte quantization recovered

All public [inverse-reconstruction Ghidra #37787899926](https://github.com/Persie0/Playground/actions/runs/37787899926) and independent [native AArch64 #37788219715](https://github.com/Persie0/Playground/actions/runs/37788219715) jobs passed against the verified LightCycle binary. The three final channel pyramid collapses use **`FUN_0042bf50`** to upsample and accumulate coarser signed 16-bit coefficients into a finer signed 16-bit image, with **signed saturation [-32767,32767]**. Spatial integer interpolation includes **`0x7333/0x0ccd` (~0.9/~0.1)** and **`0x6666` (~0.8)**, with two 0.1 neighbors, and half interpolants via **`0x8000`**; the general scalar weighting is `((a*0x7333 + b*0x0ccd)*2+0x8000)>>16`. Border phases and strides are handled separately, NEON-accelerated.

The final **`FUN_0042b438`** converts signed 16-bit pyramid coefficients into byte increments via **`(coefficient+0x7f)>>7`**, adds these to an existing **signed 8-bit** base accumulator and clamps output **0..255**. The alternate-collapse helper **`FUN_0042cc34`** smooths **only the first/last few pixels per 16-bit row** with integer **three-sample averages `/3`**, clamps to **[-32767,32767]**, and is called **twice per level**. Earlier checkpoint 66's two alternative finalization methods are therefore numerically characterized much more closely; these are spatial reconstruction weights, **not a proven separate normalized seam alpha**. Full technical report: [checkpoint 67](../google-camera-photosphere-checkpoint-67-fixed-point-inverse-pyramid.md).

Still open: potential separate feather/normalization stage in mask→pyramid construction and obscured `FUN_00423f2c` arithmetic, concrete camera-mapper implementation and photo-to-target provenance, and native-versus-clean-room pixel fixture parity.


## 2026-10-08 — checkpoint 68: exact mask-zero gate and composite rendering factory

Both jobs in public [mask-pyramid/render-source sweep #37788942658](https://github.com/Persie0/Playground/actions/runs/37788942658) passed. `FUN_0042b114` is a stride-aware per-pixel **8-bit mask-zero → clear corresponding signed 16-bit coefficient**, leaving nonzero-mask destination samples intact. This is **not weighted alpha multiplication or normalization**. `FUN_0042a6a4` calls it in its multilevel mask assembly; `FUN_0042a4fc` checks level0 mask dimensions and initializes per-level records, but Ghidra truncates after the allocator. `FUN_004297ec` enforces an **even top-left section origin**. `FUN_004286e0` is bounds verification and `FUN_00428800` is signed-short sorting, not normalization.

The upstream `render_util.cc` factory `FUN_0041c618` checks **aligned and thumbnail image camera counts agree**, selects exposure/adjuster and render objects through `FUN_0043f3e0`, `FUN_00431d28/00431cbc`, `FUN_00433294` and `FUN_0041f140/0041f118`, then passes them to **`FUN_0041cc5c`**. The concrete camera mapping callback and possible separate feathering formula remain unconfirmed. [Checkpoint 68](../google-camera-photosphere-checkpoint-68-mask-gating-and-renderer-factory.md). A separate [two-track follow-on sweep](https://github.com/Persie0/Playground/actions/workflows/photosphere-mask-render-deep.yml) was started for those callees.


## 2026-10-08 — checkpoint 69: **true 3×3 seam-boundary feather**, signed integer /9, concrete mapper adapter

The successful [public 2-track Ghidra #37789899858](https://github.com/Persie0/Playground/actions/runs/37789899858), [ARM64 mask feather #37790554099](https://github.com/Persie0/Playground/actions/runs/37790554099), [ARM64 factory #37790182843](https://github.com/Persie0/Playground/actions/runs/37790182843) and [vtable relocation #37790347903](https://github.com/Persie0/Playground/actions/runs/37790347903) resolve two major gaps. **`FUN_0049b77c`** collects 12-byte `{x,y,sum_of_3x3_mask_bytes}` boundary records when the local sum is neither 0 nor 9. On pyramid levels **`level >= blender+0x10`**, **`FUN_0042a6a4`** temporarily increments boundary mask bytes by 2 before the strict zero gate, restores those mask bytes afterward, then changes the corresponding signed 16-bit coefficient to **`trunc_toward_zero(old_coeff * neighborhood_sum / 9)`**. Native compiler's exact integer divisor is reciprocal **`0x38e38e39`** with signed shift/correction. Finer levels `level < threshold` use only zero-mask gating; level 0 is gated separately. This is an **actual 3×3 occupancy feather** distinct from the zeroing-only helpers. Input mask is expected unit-binary (0/1), since an all-on 3×3 region compares exactly to 9; the earlier 0/100 seam mask conversion still needs tracing.

The upstream `FUN_0041cc5c` creates **80-byte** composite stitcher with concrete vptr **raw 0x40cf18** (Ghidra 0x50cf18) and retains the per-image order vector. `FUN_0043f3e0` creates **32-byte** pixel-mapper adapter with concrete vptr **raw 0x40da58**, and forwards camera dimensions; **adapter +0x10 → `FUN_0043f544`** is the next concrete mapping callback lead. Further details [checkpoint 69](../google-camera-photosphere-checkpoint-69-boundary-feather-and-concrete-render-adapter.md). Real camera capture metadata and end-to-end pixel fixtures remain unresolved.


## 2026-10-08 — checkpoint 70: source mapper X wrap, rosette-to-camera projection and level-mask byte sampling

The [three-way public Ghidra #37791069196](https://github.com/Persie0/Playground/actions/runs/37791069196) passed all jobs. Independent [raw mask allocator #37791108472](https://github.com/Persie0/Playground/actions/runs/37791108472) and [per-level masks #37791443147](https://github.com/Persie0/Playground/actions/runs/37791443147) both passed.

The concrete source adapter `FUN_0043f544` (vtable raw **0x40da58+0x10**) implements two **sequential horizontal float-X wrap loops**: add output width until nonnegative, then subtract output width until `X<=width-1`; it leaves panorama Y unchanged, calls the **mosaic-camera virtual +0x88** panorama-ray transform, then **rosette virtual +0x98** rotation and selected source camera model projection for the source-image index. Reverse mapping `FUN_0043f600` uses **rosette +0xa0 → mosaic-camera +0x80**. Fractional near-edge behavior differs from blanket floor-modulo because the loops are not iterated jointly.

The prior allocator-truncated per-level mask initializer `FUN_0042a4fc` does in fact call **`FUN_0042d224`** per level. Its raw ARM64 creates a **single-channel uint8** level mask, copies the source byte unchanged from shifted coordinate (power-of-two level scale), and pads missing pixels/rows with **zero**. It copies its input mask bytes unchanged. Checkpoint 71 proves graph-cut's temporary nonzero byte 100 is discarded when converted into coverage-only RLE runs, which can subsequently be expanded with any chosen fill byte; the actual blender fill byte remains unverified. The composite stitcher vtable raw `0x40cf18` has rendering methods `FUN_0041d0cc`, JPEG `FUN_0041d150`, and `FUN_0041d330`; the JPEG method falls back to full mosaic render then save for multi-chunk cases. [Checkpoint 70](../google-camera-photosphere-checkpoint-70-source-mapping-and-unit-mask-provenance.md).


## 2026-10-08 — checkpoint 71: corrected rosette object ABI and true per-photo 3×3 ray projection

All **10 jobs across six public Playground workflow runs** succeeded: [rosette/RLE/feather #37792740008](https://github.com/Persie0/Playground/actions/runs/37792740008), [rosette ELF vtable #37792804239](https://github.com/Persie0/Playground/actions/runs/37792804239), [forward/reverse Ghidra #37793030862](https://github.com/Persie0/Playground/actions/runs/37793030862), [RLE byte Ghidra #37793263393](https://github.com/Persie0/Playground/actions/runs/37793263393), [ray ARM64 #37793376710](https://github.com/Persie0/Playground/actions/runs/37793376710), [adapter and rosette ARM64 #37793821310](https://github.com/Persie0/Playground/actions/runs/37793821310). The rosette constructor `FUN_00443e74` installs concrete vptr **raw 0x40dc10**; rosette `+0x80→FUN_00445514` **multiplies 3×3 orientation matrices**, `+0x88→FUN_0044565c` **sets a 36-byte 3×3 matrix by camera index**, **`+0x98→FUN_00445798`** rotates a panorama/world ray by `R[image_index]` then calls selected source camera model **`+0x80`** to project its pixel, and **`+0xa0→FUN_0044587c`** unprojects through selected camera model **`+0x88`** then rotates by `R[image_index]^T`.

**Correction of checkpoint 70:** `FUN_0043f3e0(mosaic_camera,rosette)` stores **rosette at adapter+0x08**, **mosaic_camera at adapter+0x10**. Thus the real source-image mapping is `panorama XY → mosaic camera+0x88 (3D ray) → rosette+0x98 (R_k·ray + source model+0x80)`; reverse is `rosette+0xa0 → mosaic camera+0x80`. Prior reversed role labels were incorrect and have been amended.

The 100-vs-1 mask gap is narrowed: `FUN_0049ca90` re-encodes dense masks into **nonzero occupancy intervals only**, discarding their original nonzero byte magnitude, while `FUN_0049ce64` reconstructs 8-bit dense masks using a **caller-provided fill value**. Thus graph cut's transient 100 need **not** reach blender mask pyramids; RLE decode could produce unit-binary 1. The exact **blender-side fill byte remains to be traced**, so 0/1 everywhere is not yet proven. Mosaic panorama XY↔ray and camera model lens-distortion functions are also still open. [Checkpoint 71](../google-camera-photosphere-checkpoint-71-rosette-3d-projection-and-rle-format.md).


## 2026-10-08 — checkpoint 72: linear camera focal fields, projected RLE mask bounds, seven clean-room fixtures

[Three-track public Ghidra #37794642499](https://github.com/Persie0/Playground/actions/runs/37794642499) passed **3/3**. `FUN_00430978` initializes a **fisheye camera** model (corrected in checkpoint 73) with `angle = field_of_view * DAT_00161ae0`, `focal = width/angle`, principal center `((width-1)/2,(height-1)/2)`, and two `focal` plus two `1/focal` fields. `FUN_00431118` is the separate **linear camera** initializer; it also initializes width/height/center/field-of-view, calling `FUN_00431954`. The FOV scale constant is independently confirmed as π/180 in checkpoint 74; which model is used for each captured photo still needs checking; no universal pinhole distortion model inferred.

`FUN_004380dc` merges per-image RLE **coverage masks** with their rectangles, including wraparound for negative-left rectangles, then clips to mosaic dimensions. `FUN_00437e68` constructs per-image projection-mask RLE objects using `FUN_004364fc`; `FUN_00437ab8` computes dilated/rectified bounds with even coordinate alignment. They are coverage constructors, not a proven 100→1 alpha conversion; blender decoder fill byte remains unresolved.

Created [clean-room stage fixtures](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_stage_fixtures.py) plus [public CI](https://github.com/Persie0/Playground/blob/main/.github/workflows/photosphere-stage-fixtures.yml); [run #37794870468](https://github.com/Persie0/Playground/actions/runs/37794870468) confirms **all seven Python reference tests passed**: 3×3 forward/transpose transforms, RLE nonzero-coverage roundtrip with caller-defined fill=1 vs 100, signed truncating S/9 feather, and sequential float-X panorama wrap. These **are not native parity or real Photo Sphere output tests**. Full [checkpoint 72](../google-camera-photosphere-checkpoint-72-camera-construction-mask-projection-fixtures.md).


## 2026-10-08 — checkpoint 73: actual negative-Z linear-camera project/unproject verified; fisheye vtable corrected

Public [camera model vtable #37795409381](https://github.com/Persie0/Playground/actions/runs/37795409381), [linear vtable #37795566631](https://github.com/Persie0/Playground/actions/runs/37795566631), [dual Ghidra projection #37795747004](https://github.com/Persie0/Playground/actions/runs/37795747004) and [native ARM64 projection #37795838916](https://github.com/Persie0/Playground/actions/runs/37795838916) all passed, **5 jobs** total. One concrete **linear camera vptr raw 0x40d540** (constructor `FUN_00431344`, init `FUN_00431118`) has virtual **`+0x80→FUN_00431b54`** project and **`+0x88→FUN_00431c38`** unproject. Basic project for ray `(x,y,z)` is **`px=cx-fx*x/z,  py=cy+fy*y/z`** with **negative-Z camera-facing rays**, optional correction vtable **`+0x20`** and image-bound checks. Inverse is **`ray=((px-cx)/fx, -(py-cy)/fy, -1)`** after optional undistortion vtable **`+0x28`**, with no 3D normalization.

**Correction to checkpoint 72:** `FUN_00430978` installs separate **fisheye** vptr raw **0x40d470**, as proven by member `FUN_00430c24` source path `fisheye_camera.cc`; `FUN_00430c24` and `FUN_00430ddc` are **height/FOV setter methods**, **not** rosette source pixel projection. Actual per-capture camera model identity, fisheye distortion and mosaic pano XY↔ray remain unknown.

Updated [public fixture tests](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_stage_fixtures.py) for negative-Z camera forward/inverse, center and invalid Z: **10/10 passed** in [public CI #37796120534](https://github.com/Persie0/Playground/actions/runs/37796120534). No native pixel-parity comparison yet. Full [checkpoint 73](../google-camera-photosphere-checkpoint-73-linear-projection-fisheye-distinction.md).


## 2026-10-08 — checkpoint 74: exact equirectangular Photo Sphere panorama XY ↔ 3D ray

Public [3-way equirectangular Ghidra run #37807744614](https://github.com/Persie0/Playground/actions/runs/37807744614) passed all **3 tracks**; [3-way camera object and mask provenance run #37807552369](https://github.com/Persie0/Playground/actions/runs/37807552369) passed all **3 tracks**. For Photo Sphere output mode `FUN_002189d8` constructs `FUN_004305bc(obj,512)` with equirectangular vptr **raw `0x40d3c8`**. `FUN_00430668` sets **W** and cached **H=W>>1**. Its concrete virtual **`+0x80=FUN_00430800`** maps 3D ray `(x,y,z)` to pixel, while **`+0x88=FUN_004308c0`** maps pixel to ray. From Ghidra:

```text
longitude = atan2f(x,-z)
latitude  = atan2f(y,hypotf(x,-z))
u = (longitude/π+1)*H-0.5
v = ((π/2-latitude)/π)*H-0.5

theta = (u+0.5)/H*π
phi   = (1-2*(v+0.5)/H)*π/2
world_ray = (-sin(theta)*cos(phi), sin(phi), cos(theta)*cos(phi))
```

Actual native code uses float32 transcendental functions, double intermediate angular factors, and final float32 values; the formulas above represent its math rather than guaranteeing bitwise float parity. Native ELF [constant reader #37808273452](https://github.com/Persie0/Playground/actions/runs/37808273452) independently verifies `DAT_001617a8=π`, `DAT_00161a10=π/2`, `DAT_00161ae0=π/180`, `DAT_00161b48=2π` with exact 64-bit values.

The **full panorama-to-source coordinate dispatch** is now `mosaic XY → equirect +0x88 → R_k·ray → source camera model +0x80`. Reverse is `source model +0x88 → R_k^T·ray → equirect +0x80`. This resolves the *output panorama* mapping gap but not source lens distortion or per-capture model selection. Projection-mask provenance `FUN_004364fc` additionally shows bounds sampling through `FUN_00436a40` and interior probes through `FUN_004371a8`; RLE-to-blender **fill byte** still not proved.

After correcting a pole-longitude test that incorrectly imposed unique X at ±Y poles (longitude geometrically undefined), [public clean-room tests #37808507523](https://github.com/Persie0/Playground/actions/runs/37808507523) passed **14/14**: previous rosette/feather/mask tests plus equirectangular center, cardinals/poles, nonunit ray and seam equivalence. These are **reference tests**, not native image parity. [Full checkpoint 74](../google-camera-photosphere-checkpoint-74-equirectangular-pixel-ray-equations.md).

**Independent ARM64 cross-check (checkpoint 74):** [public Capstone run #37809146580](https://github.com/Persie0/Playground/actions/runs/37809146580) **passed**. It confirms native `hypotf` and two `atan2f` calls for ray→panorama, π and π/2 loaded as binary64, the `-0.5` pixel-center offsets, and inverse `sincosf` calls with the exact intermediate float32 divide/subtract sequence at raw addresses `0x330800..0x33096c`. The previous slower binutils job is not needed for this verification.


## 2026-10-08 — checkpoint 75: shared contrast-matching/feather level, half-pixel camera resize, fisheye slots

All public [3-way Ghidra #37809821461](https://github.com/Persie0/Playground/actions/runs/37809821461), [ARM64 mask/lens #37809964403](https://github.com/Persie0/Playground/actions/runs/37809964403), [ARM64 feather-field #37810135950](https://github.com/Persie0/Playground/actions/runs/37810135950), and [fisheye vtable #37810361153](https://github.com/Persie0/Playground/actions/runs/37810361153) succeeded (**6 jobs across four runs**). The blender's **`+0x10` field is explicitly `contrast_matching_levels_`**, as proved by the assertion in `FUN_00423f2c`; **both** `FUN_0042114c` and `FUN_00421fb0` pass the same field to `FUN_0042a6a4` as its mask-feather start threshold for every channel. The field is not an independent feather configuration. Its native default remains unknown.

`FUN_00431690` (linear camera width resize) preserves the pixel-center grid via **`(center+0.5)*scale-0.5`**, rescales fx/fy and rounded image height, updates inverse focal factors, and forwards resize to optional 2D correction interface `+0x18`. `FUN_004317bc` handles height changes. `FUN_0041a6bc`, native session_storage.cc, directly constructs a **linear camera** from stored image dimensions to create a rosette; actual captured lens correction remains unverified.

The fisheye vptr raw **0x40d470** has distinct **`+0x90=FUN_00430ec4`** forward projection and **`+0x98=FUN_00431030`** unprojection (its `+0x80/+0x88` methods are setters, not this projection interface). Fisheye inverse subtracts center, divides radial distance by focal to produce a **field angle**, requires angle **below half-FOV**, applies `tan(angle)` and outputs negative-Z ray `(tan(a)*dx/r,-tan(a)*dy/r,-1)`; correction is optional at vtable `+0x28`. This is not evidence of using fisheye for all phone captures. Full [checkpoint 75](../google-camera-photosphere-checkpoint-75-mask-threshold-camera-resize-and-source-models.md).

The final blender's `FUN_0041fb10` only **crops an already decoded mask**; the RLE conversion, if used, is upstream. Neither `FUN_0042114c` nor `FUN_00421fb0` directly calls the RLE decoder `FUN_0049ce64`, so the final fill byte is not yet established.


## 2026-10-08 — checkpoint 76: complete fisheye forward/inverse angular model; 18 reference tests passing

Public [fisheye ELF relocation / Capstone #37810361153](https://github.com/Persie0/Playground/actions/runs/37810361153) and [dedicated fisheye Ghidra #37810472550](https://github.com/Persie0/Playground/actions/runs/37810472550) both passed. Concrete fisheye camera vptr raw **0x40d470** has actual **`+0x90=FUN_00430ec4`** ray→pixel and **`+0x98=FUN_00431030`** pixel→ray, distinct from the linear-source-model project/unproject `+0x80/+0x88`. Forward model for camera-facing negative-Z ray `(x,y,z)` computes `alpha=acosf(-z/sqrtf(x²+y²+z²))`, lateral radius `r=sqrtf(x²+y²)`, and pixel `(cx+f*alpha*x/r, cy-f*alpha*y/r)` with lateral=0 mapped to center. It rejects `z>0`, requires `alpha<=FOV_rad/2` when no distortion callback, and then checks pixel bounds; correction object virtual **`+0x20`** is optional.

Inverse `FUN_00431030` optionally undistorts using correction virtual **`+0x28`**, computes `r=sqrtf((u-cx)²+(v-cy)²)`, `alpha=r/f`, rejects when **`alpha>=FOV_rad/2`**, otherwise returns **`(tanf(alpha)*(u-cx)/r,-tanf(alpha)*(v-cy)/r,-1)`**, with r=0 handled separately. Note forward/inverse FOV boundary asymmetry and negative-Z output convention. This is **fisheye output-mode geometry, not proof of actual phone source lens calibration**.

Extended the public [clean-room stage fixtures](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_stage_fixtures.py) with center, horizontal 45°, vertical sign, and FOV boundary cases: **18/18 passed** in [public CI #37810926191](https://github.com/Persie0/Playground/actions/runs/37810926191). These are independent algebraic tests, not native pixel parity. [Full checkpoint 76](../google-camera-photosphere-checkpoint-76-exact-fisheye-angular-projection.md).


## 2026-10-08 — checkpoint 77: two real RLE decode fill magnitudes and camera resize validation

Parallel [public native call-site scan #37811332911](https://github.com/Persie0/Playground/actions/runs/37811332911) passed **2/2**, and [Ghidra caller #37811528782](https://github.com/Persie0/Playground/actions/runs/37811528782) passed. Virtual RLE decoder `+0x58` (`FUN_0049ce64`) **uses its caller-supplied byte**: native projected-coverage call sites **ELF 0x3360d8, 0x3373c0, 0x3376ac pass `1`**, whereas graph-cut dense mask sites **0x33b80c, 0x33b824 pass `100`**, and render-bounds analysis 0x31e1e8 passes 100. The specific projected-coverage path `FUN_0043605c` first decodes with fill 1, then remaps and zero-fills a target rectangle, publishing through coverage-object vtable `+0x50/+0x88`; its known caller is `FUN_00433478`. This explains a legitimate representation transition **without inventing a bytewise `100→1` conversion**, but the final multiband blender's producer is still not fully traced.

The shared `blender+0x10` field remains **`contrast_matching_levels_`** and controls **all three channels'** calls to mask feathering `FUN_0042a6a4`. Its actual Photo Sphere initialization/default is not yet verified. Added **three exact half-pixel source-camera resize reference fixtures** for `cx'=(cx+0.5)*s-0.5`, `cy'=(cy+0.5)*s-0.5`, focal scale and repeated resize; [public CI #37811960598](https://github.com/Persie0/Playground/actions/runs/37811960598) passed **21/21**. These are clean-room algebraic fixtures, not differential native output tests. [Checkpoint 77](../google-camera-photosphere-checkpoint-77-dual-mask-fill-and-camera-resize-tests.md).


## 2026-10-08 — checkpoint 78: final stitcher mask expansion and source-derived contrast/feather threshold

Public Ghidra [unit-mask stitcher #37812104961](https://github.com/Persie0/Playground/actions/runs/37812104961) and [mask/level factory #37811862397](https://github.com/Persie0/Playground/actions/runs/37811862397) succeeded. Independent ELF [mask vtable #37812555312](https://github.com/Persie0/Playground/actions/runs/37812555312) and [ARM64 blender constructor #37812443503](https://github.com/Persie0/Playground/actions/runs/37812443503) also succeeded. The final stitcher `FUN_0041e8ac` calls **mask_generator virtual +0x28** to obtain per-image dense mask and bounds, then passes that mask unchanged to **blender virtual +0x20** with mapped source image. Two concrete generator vtables from exact ELF relocations **raw 0x40d5f8→FUN_0043262c** and **raw 0x40d6f0→FUN_0043317c**, both at slot `+0x28`, call `FUN_00437378` or `FUN_00437498`, which both decode per-image RLE masks using **fill=1**. This **confirms actual unit-binary final blender mask input for these two generator classes**, rather than an unrelated projected-coverage mask. A separate third graph-cut object candidate still requires exact mode/interface validation before universal parity claims.

The `FUN_0041f140` constructor stores `pyramid_levels` at `blender+0x0c` and **its fourth arg at `blender+0x10`**. The **`FUN_0041c618` render factory computes `contrast_matching_levels = contrast_enabled ? min(pyramid_levels-1, configured_cap) : 0`**, then passes the same threshold to both the 3×3 mask feather (`FUN_0042a6a4`) and coefficient contrast matcher (`FUN_00423f2c`). The actual capture config remains an input—not a proven universal default of 2. All details, direct addresses and cautions: [checkpoint 78](../google-camera-photosphere-checkpoint-78-final-mask-vtables-and-contrast-threshold.md).


## 2026-10-08 — checkpoint 79: optimal seam / graph-cut final 0/1 mask verified for third native provider

The [dedicated public Ghidra #37813021815](https://github.com/Persie0/Playground/actions/runs/37813021815) succeeded and directly decompiled **`FUN_00434f20`** from `mask_generator_optimal_seam.cc`. Its third concrete generator **vptr raw 0x40d760, slot+0x28 → FUN_00434f20** (independent relocation [#37812555312](https://github.com/Persie0/Playground/actions/runs/37812555312)) dispatches to `FUN_00437498` for padded masks or `FUN_00437378` otherwise. **Both expand RLE with fill byte exactly 1**. The graph-cut generator is thus proved to supply dense **unit-binary 0/1 foreground masks** through the same `stitcher.cc` method `FUN_0041e8ac` that calls mask-generator `+0x28` and feeds the result to blender `+0x20`. Together with two earlier concrete vptrs **0x40d5f8/+0x28→FUN_0043262c** and **0x40d6f0/+0x28→FUN_0043317c**, this establishes fill=1 for **all three known native mask-generator implementations**. It resolves the longstanding graph-cut temporary 100 vs blender feather binary 1 mismatch for these variants; RLE stores coverage only and decoding determines pixel magnitude.

Renderer `contrast_matching_levels_` still derives from the actual runtime options; formula in checkpoint 78. Added three deterministic threshold tests; [public CI #37812820833](https://github.com/Persie0/Playground/actions/runs/37812820833) passes **24/24** reference cases. Native session config, capture-camera optional lens correction, and actual output pixel differential validation remain open. [Checkpoint 79](../google-camera-photosphere-checkpoint-79-optimal-seam-unit-mask-handoff.md).


## 2026-10-08 — checkpoint 80: JNI FOV calibration native entry, source camera model and Rust ray-frame reflection

The [public JNI export reader #37813962811](https://github.com/Persie0/Playground/actions/runs/37813962811) found native `LightCycleNative_CalibrateFieldOfViewDeg` at **ELF 0x000f0784** (396-byte function), gyro calibration start **0x000efe10**, end **0x000efe60**, reset **0x000edca8**. The independent [AArch64 JNI #37814122505](https://github.com/Persie0/Playground/actions/runs/37814122505) passed: `CalibrateFieldOfViewDeg` borrows Java string bytes, creates a **0x1c0-byte native `FUN_001f0e48` FOV-calibrator object**, then invokes `FUN_001f1458`, returning computed **float32** or **-1.0f** on failure. The internal calibrator path `FUN_001f0fc8` initializes a linear camera using `FUN_00431344` before additional solver calls. Exact solver objective and session input format remain open.

Compared recovered native panorama XYZ against current Rust `stitch.rs` XYZ conventions, **`native_world=(rust_x,rust_y,-rust_z)`** for the same equirectangular pixel, i.e. `D=diag(1,1,-1)`, **det(D)=-1**. This is a **coordinate handedness reflection**, not a normal rotation. Candidate full basis conversion **`R_rust=D R_native D`** must be validated with real capture orientations before integration. Two new reference fixtures passed; [public CI #37813728522](https://github.com/Persie0/Playground/actions/runs/37813728522) confirms **26/26** tests. Lens/source strings and model analysis [public #37813333060](https://github.com/Persie0/Playground/actions/runs/37813333060) passed both jobs, but do not prove absence or identity of runtime correction coefficients. [Checkpoint 80](../google-camera-photosphere-checkpoint-80-fov-jni-and-rust-frame-reflection.md).


## 2026-10-08 — checkpoint 81: concrete 55°→65°→45° FOV solver fallback and image-pair acceptance

Successful independent [Capstone/ARM64 #37815303390](https://github.com/Persie0/Playground/actions/runs/37815303390) resolves JNI `FUN_001f1458` retry order: call `FUN_001f0fc8` with **55.0° (`0x425c0000`)**; if unsuccessful **65.0° (`0x42820000`)**; if again unsuccessful **45.0° (`0x42340000`)**. These are **initial candidate fields of view for optimization**, not fixed output degrees. If all fail, JNI returns **-1.0f** (checkpoint 80). Re-run [Ghidra #37813916368](https://github.com/Persie0/Playground/actions/runs/37813916368) passed after retrying a transient GitHub Ghidra download 500; its `FUN_001f0fc8` decompile confirms camera initialized with source dimensions, photo registration via `FUN_001f1d48`, subsequent 128-byte pair alignment-status record validation (`+0x40`), and final fitted focal/FOV queried from camera virtual `+0x40`. Exact numerical solver residual and persisted input format still pending. [Checkpoint 81](../google-camera-photosphere-checkpoint-81-fov-calibration-fallback-seeds.md).


## 2026-10-08 — checkpoint 82: exact FOV gradient filter taps and actual session alignment

All **3/3 public headless-Ghidra jobs [#37822740695](https://github.com/Persie0/Playground/actions/runs/37822740695)** passed, as did independent **[Capstone/AArch64 #37822795685](https://github.com/Persie0/Playground/actions/runs/37822795685)** and exact **[ELF filter-constant readback #37823212140](https://github.com/Persie0/Playground/actions/runs/37823212140)**. The FOV registration's `FUN_001f1d48` in `panorama_aligner.cc` obtains session image data through storage `+0x10`, counts images via accessor `+0x20`, retrieves each image path through `+0x40`, decodes via `FUN_00447b0c`, creates camera models and adds frames through alignment controller `+0x28`; it reports optional progress and finishes via `+0x40/+0x50` into a rosette. Empty storage/image lists fail.

The gradient preprocess `FUN_001f3848` runs two separable 3-tap filters. **Exact signed int32 native coefficients** read from the pinned ELF: `DAT_00162854=[-1,0,1]` derivative and `DAT_00162860=[3,10,3]` smoothing. **Gx**: horizontal derivative then vertical smoothing; **Gy**: horizontal smoothing then vertical derivative. `FUN_001f5564` computes signed int32 horizontal convolutions, and `FUN_001f5710(...,32.0f,mode=0)` produces **unnormalized float32** sums in the observed FOV path: **mode=0 does not divide by 32**. `FUN_001ff1c8` in `optical_flow/flow_constraints.cc` later uses its separately passed **16.0f** to threshold `|Gx|+|Gy|>limit*16`, subsample points, and scale stored gradients by `1/16`. `FUN_001f3d64` builds the coarse-to-fine image pyramid; `FUN_001f40f0` checks `coarsest>=finest>=0` and processes 3×3 pose updates. Several previously targeted FOV methods (`001f1344/153c/1638/1764/17b0`) are destructors, not optimizer kernels.

Added eight deterministic tests (four FOV 55°/65°/45° retry policy and four gradient ramp/zero cases); [public CI #37823389214](https://github.com/Persie0/Playground/actions/runs/37823389214) passes **34/34**, without a native image parity claim. Full [checkpoint 82](../google-camera-photosphere-checkpoint-82-fov-gradient-kernels-and-pair-alignment.md). Next: concrete `FUN_001fefdc` flow-constraint builder and `FUN_001f3e34`/model residual solver, plus real captured session fixtures.


## 2026-10-08 — checkpoint 83: FOV flow rays and min-angle SO(3) initial pose

All [3/3 Ghidra jobs #37823769869](https://github.com/Persie0/Playground/actions/runs/37823769869), independent [Capstone #37823824000](https://github.com/Persie0/Playground/actions/runs/37823824000), and [39 clean-room fixtures #37824337262](https://github.com/Persie0/Playground/actions/runs/37824337262) **passed** in public Playground. `FUN_001fefdc` converts each retained 2D image feature to a 3-float **camera-space ray**, either by direct normalized XY with **Z=−1** (flag zero) or by calling the selected camera's virtual **`+0x88`** (flag set, respecting the concrete correction model). It allocates a 3×N array and retains selected point order.

`FUN_001f3e34` iterates **64-byte candidate rotation records**, composes each with a reference 3×3 orientation, invokes `FUN_001f2e54` to compute a three-component **SO(3) logarithmic rotation vector**, and selects the **smallest squared vector magnitude**. `FUN_001f2e54` uses `theta=acos((trace(R)-1)/2)` and `theta/(2 sin(theta))*(R21−R12,R02−R20,R10−R01)` away from 0° and 180°; native near-π fallback uses square roots of matrix diagonals. `FUN_001f40f0` uses this seed for its coarse-to-fine 3×3 pose refinement, but robust residual and convergence remain unrecovered.

Session file-name conversion `FUN_00447b0c` forwards native string to `FUN_00450b9c` (actual image loading), so should not itself be mistaken for JPEG decoding. Five reference tests (strict gradient `|Gx|+|Gy|>threshold*16`, SO(3) logs and separate π branch) increase public CI to **39/39**. Full report: [checkpoint 83](../google-camera-photosphere-checkpoint-83-fov-flow-ray-and-so3-rotation-selection.md). Captured-session camera distortion and full native numerical FOV fitter remain open.


**Checkpoint 83 precise SO(3) singular cutoff, independently verified:** [Public ELF reader #37824606693](https://github.com/Persie0/Playground/actions/runs/37824606693) succeeded: `DAT_00161a78 = 1.00000000000000008e-5` as native binary64 bits `0x3ee4f8b588e368f1`. `FUN_001f2e54` uses the general SO(3) logarithm only when `double(sinf(theta)) >= 1e-5`; otherwise the near-zero/near-π exceptional path is chosen. Two new near-zero and above-threshold deterministic rotations passed, raising the public [stage fixture CI #37824736569](https://github.com/Persie0/Playground/actions/runs/37824736569) to **41/41 passing**. This does not prove bytewise native parity. [Checkpoint 83](../google-camera-photosphere-checkpoint-83-fov-flow-ray-and-so3-rotation-selection.md).


## 2026-10-08 — checkpoint 87: concrete nine-line native session metadata writer and render/correction boundaries

Public [three-job native Ghidra sweep #37826213082](https://github.com/Persie0/Playground/actions/runs/37826213082) passed **3/3** in parallel, and [independent ELF metadata/lens string audit #37826270256](https://github.com/Persie0/Playground/actions/runs/37826270256) passed. **`FUN_00419b74`** opens the destination path obtained from provider vtable **`+0x50`** with **`fopen(path,"a")`**, writes `version,%s`, `filepath,%s`, `full_pano_width,%d`, `full_pano_height,%d`, `cropped_area_width,%d`, `cropped_area_height,%d`, **`cropped_area_left,%d`** then **`cropped_area_top,%d`**, and `yaw_correction_deg,%d`, each followed by newline, and closes the file. Source packed metadata values: strings at **+0x00/+0x18**, full width/height **+0x30/+0x34**, crop width/height **+0x38/+0x3c**, crop **top +0x40/left +0x44** (written left first), yaw **+0x48**. It returns false if `fopen` fails. The native binary also contains string `session.meta` and `source_photos_count`, but **`source_photos_count` is not emitted by this writer**, and the exact metadata destination getter +0x50 still needs tracing.

The parallel render job independently reconfirms `FUN_0041c618` derives `contrast_matching_levels = enabled ? min(levels-1,configured_cap) : 0` and that `FUN_0041d3dc` can reduce panorama width to a blender-compatible multiple for left/right seam avoidance. The third job confirms newly constructed **linear cameras initialize optional lens correction pointer +0x30 to null**, while projection/unprojection call an installed correction via vtable +0x20/+0x28 if non-null. This does **not** rule out later installed distortion models. The independent metadata string Xref pilot [#37826470642](https://github.com/Persie0/Playground/actions/runs/37826470642) returned no direct ADRP+ADD hits; not proof of unused symbols. Full details: [checkpoint 87](../google-camera-photosphere-checkpoint-87-session-metadata-native-writer.md).


## 2026-10-08 — checkpoint 88: actual `session.meta` path builder and native `source_photos_count` reader

Public [three-job Ghidra audit #37827728437](https://github.com/Persie0/Playground/actions/runs/37827728437) **passed 3/3**, plus [independent ARM64 metadata writer callsite check #37827827177](https://github.com/Persie0/Playground/actions/runs/37827827177) and [original artifact pseudocode readback #37828238529](https://github.com/Persie0/Playground/actions/runs/37828238529) **passed**. Ghidra string xrefs lead to **`FUN_0041aa40`**, which constructs **`session.meta`** and invokes `FUN_004478b8(storage+8, "session.meta")` to derive a path. Separately **`FUN_00419d40`** from `session_storage.cc` uses provider virtual `+0x50` for the metadata destination and parses comma-separated records. **`source_photos_count` is accepted here at metadata struct `+0x4c`**, using **`(int)atof(value)`**, while yaw correction at `+0x48` also uses `(int)atof`; all eight other numeric width/crop fields use `atoi`. It reads `version` and `filepath` strings at `+0/+0x18`; it warns about lines without commas and lines with extra commas, and logs unknown fields. The nine-line writer `FUN_00419b74` still **does not emit source_photos_count**.

The raw ELF executable scan found **zero direct BL calls** to writer `FUN_00419b74`; virtual/indirect call remains possible. The concrete vtable path and whether it always selects the same `session.meta` are not proven. Render option and lens audit reconfirmed `contrast_matching_levels = enabled ? min(levels-1,cap) : 0`, optional camera correction pointer default null, and mode-dependent output-width alignment.

The Rust source audit also confirms `PhotosphereRust/src/projection.rs` intentionally maps native −Z-forward to Rust +Z-forward via reflection `D=diag(1,1,-1)` and transforms rotations as `D R D`; no orientation correction should be applied blindly. Parallel public [Rust validation #37827903568](https://github.com/Persie0/Playground/actions/runs/37827903568) evaluates four jobs against a pinned revision; results must be checked when complete. Details [checkpoint 88](../google-camera-photosphere-checkpoint-88-session-meta-reader-source-count.md).


## 2026-10-08 — checkpoint 89: concrete session-storage method relocations, path joins, passing Rust validation

Public [3-track Ghidra #37828613346](https://github.com/Persie0/Playground/actions/runs/37828613346) **3/3 passed**, and independent [ELF relative-relocation scan #37828994332](https://github.com/Persie0/Playground/actions/runs/37828994332) **passed**. The contiguous session-storage method region has **raw `0x40cc68→FUN_00419b74`** (nine-field metadata writer), **`0x40cc70→FUN_00419d40`** (CSV reader incl. `source_photos_count`), **`0x40cc78→FUN_0041a6bc`** (rosette restoration) and **`0x40cca0→FUN_0041aa40`** (`session.meta` path builder). These are real `R_AARCH64_RELATIVE` function-pointer relocations, not inferred source names. Exact vptr base and provider `+0x50` dispatch still need confirmation; independent [vtable-neighbor audit](https://github.com/Persie0/Playground/actions/runs/37829228766) is checking that.

`FUN_004478b8(dest,root,leaf)` implements three joined-path cases: empty root copies leaf; root ending with '/' concatenates directly; otherwise inserts '/' between root and leaf. Thus `FUN_0041aa40` forms `session.meta` from storage root `+8` and literal filename; `FUN_0041a84c` similarly constructs `ground_truth.txt`. `FUN_0041a9a8` builds a numbered dynamic leaf under that root (specific template still unverified). The `source_photos_count` writer and session path truncation/reset remain unknown.

**All five** public [PhotosphereRust CI jobs #37827903568](https://github.com/Persie0/Playground/actions/runs/37827903568) passed: pinned revision, feature tests, render-stress, Android/iOS cross-target, release benchmarks. On GitHub runner, 64 MiB cache budget yielded **2856.7 ms, 40.5 MiB peak** vs minimal-cache **6715.7 ms, 6.8 MiB peak**; warp-only fast-10 approximation **129.7 ms with max channel delta 7** vs exact **116.0 ms**. These are not phone measurements. A separate [5/5 public metadata fixture suite #37828848009](https://github.com/Persie0/Playground/actions/runs/37828848009) passed key-order, typed-field and append-format checks. [Checkpoint 89](../google-camera-photosphere-checkpoint-89-storage-vtable-and-validation.md).


**Checkpoint 89 exact vtable resolution:** independent public [ELF neighbor run #37829653792](https://github.com/Persie0/Playground/actions/runs/37829653792) passed and identifies **raw storage-instance vptr = 0x40cc50** (Ghidra `0x50cc50`) immediately after typeinfo pointer `0x40cc48→0x40ccb8`. Methods from this base: `+0x18→FUN_00419b74` metadata writer, `+0x20→FUN_00419d40` reader (incl. source-photo-count), `+0x28→FUN_0041a6bc` rosette helper, `+0x30→FUN_0041a84c` ground-truth helper, `+0x40→FUN_0041a9a8` generated filename and **`+0x50→FUN_0041aa40` session.meta filename builder**. Consequently the writer and reader's virtual **`+0x50` call is exactly the `session.meta` getter for this class**, closing their path linkage. Runtime class constructor and file reset/truncate behavior remain separate unresolved issues; see updated [checkpoint 89](../google-camera-photosphere-checkpoint-89-storage-vtable-and-validation.md).


## 2026-10-08 — checkpoint 90: instantiated storage class and three direct callers

[Public three-track Ghidra #37830973943](https://github.com/Persie0/Playground/actions/runs/37830973943) **passed 3/3**, and independent [Capstone #37831066747](https://github.com/Persie0/Playground/actions/runs/37831066747) and [exhaustive BL/vptr scan #37831263553](https://github.com/Persie0/Playground/actions/runs/37831263553) both passed. Native constructor **`FUN_004195c8`** (raw 0x3195c8) allocates session storage, installs the **raw vptr 0x40cc50**, and initializes its tagged root string at object+8. Concrete vtable methods **`+0x00 FUN_00419694`** and **`+0x08 FUN_004196d4`** destroy it; **`+0x10 FUN_00419714`** validates rosette/orientation and image accessor. Four locations materialize the class vptr (constructor, two destructors and storage helper `FUN_0041a8c4`).

Exhaustive direct ARM64 BL scanning found **three constructor callsites**: raw **0x0f0858** (Ghidra 0x001f0858), raw **0x11a2b0** (Ghidra 0x0021a2b0), and raw **0x11a394** (Ghidra 0x0021a394). This proves multiple actual native construction paths; enclosing caller semantics are being analyzed in a public [follow-on run #37831421857](https://github.com/Persie0/Playground/actions/runs/37831421857). Metadata writer +0x18, reader +0x20 and `session.meta` path getter +0x50 belong to this constructed class. Writer still appends nine records with `fopen("a")`; **no native emitter of `source_photos_count`** or metadata truncate/reset has yet been proved. The `source_photos_count` literal has a single recovered string Xref in reader `FUN_00419d40`. [Checkpoint 90](../google-camera-photosphere-checkpoint-90-storage-constructor-and-runtime-calls.md).


## 2026-10-08 — checkpoint 91: actual AddExistingSession reconstruction, 36-byte rotation records, and storage copy ctor

Independent [public ARM64 restoration #37832012101](https://github.com/Persie0/Playground/actions/runs/37832012101) **passed**, as did prior [JNI caller identity #37831421857](https://github.com/Persie0/Playground/actions/runs/37831421857) and [full constructor arguments #37831742140](https://github.com/Persie0/Playground/actions/runs/37831742140). Native `FUN_004195c8` allocates a **56-byte** tagged-string session-storage object with raw vptr `0x40cc50`; `FUN_0041a8c4` is a second **56-byte storage copy constructor** (same vptr, copies root), not a metadata writer. The Ghidra-truncated virtual `+0x10 FUN_00419714` has now been disassembled **through its success path**: validates rosette and image accessor pointers, constructs a 32-byte accessor via `FUN_00445b14`, joins/read-checks saved session paths, computes count using **9 floats per 3×3 rotation record (36 bytes)**, advances orientation records by **0x24 bytes**, performs consistency checks and returns success/failure after replacing the image-accessor output.

JNI `AddExistingSession → FUN_0021a34c` calls storage ctor at raw `0x11a394`, then immediately calls its `+0x10` restore; on success it queries image dimensions from accessor virtual `+0x28`, allocates and initializes a linear camera via `FUN_00431344`, and uses `FUN_0021a204` plus per-image virtual dispatch to rebuild a captured session. Failure goes to a native error/assert path, not blank-session fallback. JNI `CalibrateFieldOfViewDeg` also constructs storage through a separate path (raw `0x0f0858`). This closes an important session-import control-flow gap; **saved filenames/record encoding and real-device Rust parity** remain unknown. [Checkpoint 91](../google-camera-photosphere-checkpoint-91-session-restoration-and-image-accessor.md); additional public [Ghidra three-track #37831980692](https://github.com/Persie0/Playground/actions/runs/37831980692) was launched for higher-level caller reconstruction.


**Checkpoint 91 JNI completion:** [three-lane public Ghidra #37831980692](https://github.com/Persie0/Playground/actions/runs/37831980692) now **passed 3/3**. `AddExistingSession` JNI (`0x001ee5d4`) extracts three UTF strings, calls `FUN_0021a34c` to reconstruct saved session state, selects output-camera factory `FUN_002189d8(...,1)` and dispatches renderer virtual `+0x18`. The session restore helper `FUN_0021a34c` uses storage vptr `+0x10` as expected and asserts if native `GetSessionData(&rosette_T_cams,&image_accessor)` fails; independent ARM64 covers the allocator-truncated reconstruction and 36-byte rotation entries. A separate `FUN_0021a0e8` function builds and invokes a renderer through `thunk_FUN_0041c618`, but must not be confused with the unseparated constructor call site at 0x11a2b0. See updated [checkpoint 91](../google-camera-photosphere-checkpoint-91-session-restoration-and-image-accessor.md).


## 2026-10-08 — checkpoint 92: exact `orientations.txt` file, checksum and indexed JPG accessor

All **six public Playground native-workflow runs** completed successfully: [three Ghidra lanes #37833372182](https://github.com/Persie0/Playground/actions/runs/37833372182), [restoration ARM64 #37833429979](https://github.com/Persie0/Playground/actions/runs/37833429979), [accessor vtable #37833534510](https://github.com/Persie0/Playground/actions/runs/37833534510), [JPEG suffix #37833620269](https://github.com/Persie0/Playground/actions/runs/37833620269), [accessor methods #37833776227](https://github.com/Persie0/Playground/actions/runs/37833776227), [exact orientation leaf #37834013241](https://github.com/Persie0/Playground/actions/runs/37834013241).

`FUN_004195c8` stores a constant 16-byte tagged filename **`orientations.txt`** at storage object+0x20, proved by ELF string at raw **0x4bedf**. `FUN_00419714` joins the session root and reads this file via **`FUN_0041b58c`**, which extracts **nine float32 matrix entries plus a tenth additive checksum** using C++ stream operations, validates **`abs(checksum - sum(9 floats)) <= 0.001`**, and appends each accepted **36-byte** orientation matrix. A mismatch is a native failure, not an ignored warning.

`FUN_00447708` uses **`opendir/readdir`** to enumerate 24-byte filename strings, skipping directory entries. For each orientation index the restoration path computes an index-derived name using `FUN_0041a9a8 → FUN_0022148c` plus verified literal **`.jpg`**, exact-matches it among entries, and appends in **index order**, not raw readdir order. The integer formatter's precise zero-padding still needs checking. The 32-byte image accessor constructor `FUN_00445b14` installs vptr **raw 0x40dcf8**; `+0x40 → FUN_00445ecc` returns indexed tagged filename, `+0x28 → FUN_00446044` checks index and fetches source dimensions lazily through `FUN_0044753c`. Each indexed string record is **24 bytes**. [Checkpoint 92](../google-camera-photosphere-checkpoint-92-native-orientations-jpeg-import.md).

Remaining: writer number formatting and true captured format fixtures, lens/image intrinsics, native-vs-Rust import/output parity, and original `session.meta` duplicate-key reset semantics.


**Checkpoint 92 implementation complete (bounded importer, not full parity):** Implemented and exported [`PhotosphereRust/src/google_lightcycle.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/google_lightcycle.rs) directly on main. It parses verified `orientations.txt` 9-float matrix + 10th sum check (0.001 tolerance), rejects incomplete/invalid/nonfinite records and missing images, preserves native rotation matrices without guessed quaternion conversion, and resolves numbered JPEG paths without eager decoding. [Public Rust CI #37834525886](https://github.com/Persie0/Playground/actions/runs/37834525886) **passed 3/3 configurations** (default, portable, Android JNI), **8/8 importer tests per configuration plus compilation checks**. Real Google Camera session, JPEG/metadata correlation and final stitched pixel comparisons remain outstanding.


## 2026-10-08 — checkpoint 93: source image filename decimal format, lazy JPEG size probe, streaming importer

All **three** parallel public [Ghidra jobs #37835270518](https://github.com/Persie0/Playground/actions/runs/37835270518) passed, as did [independent raw AArch64 #37835308914](https://github.com/Persie0/Playground/actions/runs/37835308914). The source filename integer printer **`FUN_0022148c`** performs default integer C++ stream insertion `FUN_004d140c` with no observed padding/hex manipulators; **`FUN_0041a9a8`** concatenates the resulting ordinary decimal number with literal `.jpg`, so the Rust `N.jpg` filename assumption is now supported by both native Ghidra and raw ARM64 paths. Original saved-session fixture still outstanding.

**`FUN_0044753c`** in `portable_jpeg_dimensions.cc` resets width and height to zero, opens an indexed image in binary mode, reads only its **libjpeg JPEG header** (not full RGB decode), handles errors with a `setjmp` handler, closes the file and reports success iff **width>=1 and height>0**. Accessor `FUN_00446044` invokes it lazily after index/output-pointer validation. Note Ghidra mislabels the size routine's boolean return as `void`, despite caller/raw ABI evidence. The native `FUN_0041b58c` orientation reader may discard an EOF-truncated final 36-byte matrix and still succeed; clean-room Rust intentionally rejects incomplete trailing 10-float records for integrity, while checksum mismatches are rejected in both.

Committed a **streaming, lower-temporary-memory parser** to [`PhotosphereRust/main`](https://github.com/Persie0/PhotosphereRust/blob/main/src/google_lightcycle.rs) at `03bcf6d2`: consumes `split_whitespace()` directly instead of allocating a `Vec<&str>` of ten tokens per orientation. New 2048-record and incomplete-checksum tests plus existing eight tests: **10/10 passed in each** default, portable and Android JNI feature matrix; [public workflow #37835467535](https://github.com/Persie0/Playground/actions/runs/37835467535) **3/3 jobs passed**, including `cargo check`. This is code-level allocation improvement, not a mobile memory or native pixel benchmark. [Checkpoint 93](../google-camera-photosphere-checkpoint-93-native-jpeg-format-lazy-header-and-rust-stream.md).


## 2026-10-08 — checkpoint 94: native metadata parsing and two new verified Rust session APIs

Public [native Ghidra three-track #37837262812](https://github.com/Persie0/Playground/actions/runs/37837262812) passed **3/3**. Native `FUN_00419d40` splits `session.meta` at the **first comma**, logs an additional-comma warning but continues with **"Will try to match..."**, and recognizes optional `source_photos_count`; `FUN_00419b74` still writes nine fields using **`fopen("a")`** and **does not truncate** the file itself. The string `ground_truth.txt` reader is `FUN_0041a84c`; `FUN_0041b58c` handles orientation records, but **no original orientations.txt writer** has been identified in the inspected candidates. The JPEG dimension accessor `FUN_00446044→FUN_0044753c` lazily reads **JPEG header only**, verifies positive width/height and returns boolean success.

Committed clean-room Rust code to [`PhotosphereRust/main`](https://github.com/Persie0/PhotosphereRust/blob/main/src/google_lightcycle.rs): `lightcycle_jpeg_dimensions(path)` inspects JPEG headers without full decode; `parse_lightcycle_session_meta(text)` and `load_lightcycle_session_meta(root)` preserve unknown and duplicate ordered `key,value` records (native append policy means repeats are possible), allow comma-containing filepath values, and enforce a **clean-room 8 MiB metadata-file cap**. APIs exported through [lib.rs](https://github.com/Persie0/PhotosphereRust/blob/main/src/lib.rs) and documented in README.

Public CI [JPEG import #37837161212](https://github.com/Persie0/Playground/actions/runs/37837161212) passed **3/3 builds, 14/14 importer tests each**; [session metadata #37837573882](https://github.com/Persie0/Playground/actions/runs/37837573882) passed **3/3 builds, 18/18 importer tests each**, including compilation. Tests are synthetic; **no original captured LightCycle session or native pixel parity**. Full [checkpoint 94](../google-camera-photosphere-checkpoint-94-meta-and-lazy-jpeg-rust.md).


## 2026-10-08 — checkpoint 95: native-frame panorama↔source image map implemented and tested

Committed directly to [`PhotosphereRust/main`](https://github.com/Persie0/PhotosphereRust/blob/main/src/projection.rs) opt-in `google_panorama_to_source_pixel` / `google_source_pixel_to_panorama`, as well as the explicit `GoogleSourceCameraModel` enum and 3x3 row-major rotation helpers. These compose previously recovered **panorama X wrap → exact equirect pixel-to-world ray → indexed rosette `R_k·ray` → chosen no-distortion linear or equidistant-fisheye source lens projection**, with transpose rotation used on reverse. Input rotation stays in native **−Z-forward** frame; existing positive-Z Rust capture renderer is untouched and actual capture-specific intrinsics are not guessed.

[Public 3-way Rust workflow #37843955771](https://github.com/Persie0/Playground/actions/runs/37843955771) passed default, portable/no-default-features and Android-JNI configurations: **17 projection tests passed per configuration**, plus compilation checks. Tests exercise forward and inverse center, rotated linear mapping, fisheye center, invalid inputs, and earlier projection functions. These are **clean-room synthetic fixtures**, not native Google Camera differential image tests.

Started three native source-lens/session/correction Ghidra lanes in public [#37844041675](https://github.com/Persie0/Playground/actions/runs/37844041675), with independent 2/2 successful [Capstone constructor/correction #37844278064](https://github.com/Persie0/Playground/actions/runs/37844278064). The latter confirms the optional linear-camera correction ABI: `FUN_00431b54` invokes vtable `+0x20` project, `FUN_00431c38` vtable `+0x28` unproject, and resize setter `FUN_00431690/FUN_004317bc` informs correction `+0x18`. Original linear constructor default `camera+0x30=nullptr` was already proved in checkpoint 87; **actual live capture correction installation is not proved absent**. Full [checkpoint 95](../google-camera-photosphere-checkpoint-95-native-camera-map-rust.md).


**Checkpoint 95 camera-to-JPEG integration completed:** New [`PhotosphereRust/src/projection.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/projection.rs) exported **`google_linear_intrinsics_from_fov`**, the no-correction native linear-camera formula `f=(width/2)/tanf((FOV_deg*π/180)/2)`, `cx=(width-1)/2`, `cy=(height-1)/2`, with explicit calibrated FOV input and safe range validation. Added `LightCycleImage::panorama_pixel_to_source()` and `source_pixel_to_panorama()` in [`google_lightcycle.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/google_lightcycle.rs); each uses that numbered JPEG's **imported row-major 3×3 native orientation** without guessed quaternion/frame conversion or intrinsic defaults.

**Latest integrated 3-way [public CI #37844833962](https://github.com/Persie0/Playground/actions/runs/37844833962) passed:** default, portable and Android-JNI each ran **21/21 projection tests and 20/20 importer tests** and corresponding compilation checks. The native [three Ghidra calibration jobs #37844041675](https://github.com/Persie0/Playground/actions/runs/37844041675) all passed and [two independent ARM64 jobs #37844278064](https://github.com/Persie0/Playground/actions/runs/37844278064) passed. The FOV attempt `FUN_001f0fc8` constructs linear camera with candidate FOV and source dimensions; `FUN_001f1d48` instantiates/resizes the camera per JPEG in index order. Linear-camera correction pointer `+0x30` **starts null** and can route optional distortion through vtable `+0x20/+0x28`, but live correction installation/coefficients remain unproven. See expanded [checkpoint 95](../google-camera-photosphere-checkpoint-95-native-camera-map-rust.md).


## 2026-10-08 — checkpoint 96: legacy Java Photo Sphere capture FOV now traced

Verified in [3-way JADX #37845645444](https://github.com/Persie0/Playground/actions/runs/37845645444) and [focused readback #37845882031](https://github.com/Persie0/Playground/actions/runs/37845882031): native capture reset FOV is chosen by `exm.a()/b()`. A positive configured integer FOV in millidegrees takes priority, otherwise `exd.a(controller.K)`. DeviceManager overrides HTC m7-series to **56.69°**, Motorola ghost to **53°**, otherwise accepts reported <=**160°** or substitutes **55°**. If the first selected value is nonpositive, controller falls back to `controller.K>75° ? 55° : controller.K`; this **75-degree rule is conditional**, not a global FOV cap. Actual source of controller.K remains under investigation.

After native FinishCapture, Java `eym` in a specific controller branch invokes `LightCycleNative.CalibrateFieldOfViewDeg(sessionRoot)` and saves positive results to SharedPreferences `photoSphereCalibratedFieldOfView`. Reader path is not proven. Java `exm` opens session `orientations.txt` for writing and undo rewrites records. Do **not** conflate other GCam Camera2 LENS_DISTORTION consumers with the legacy LightCycle optional correction object.

New [checkpoint 96](../google-camera-photosphere-checkpoint-96-java-native-fov-policy.md). Rust now exposes opt-in `google_legacy_device_reported_fov` and `google_legacy_capture_fov` at [src/projection.rs](https://github.com/Persie0/PhotosphereRust/blob/main/src/projection.rs), verified [3/3 public CI #37846340176](https://github.com/Persie0/Playground/actions/runs/37846340176). A focused class reader [workflow #37846386866](https://github.com/Persie0/Playground/actions/runs/37846386866) initially failed due Python regex escaping; corrected with exact literal search in Playground/main.


**FOV input now resolved (97 follow-up):** [Public Java source readback #37846525173](https://github.com/Persie0/Playground/actions/runs/37846525173) passed and recovered the assignment `exm.g(): this.K=this.c.b.b().getHorizontalViewAngle()`. Thus the reported FOV supplied to conditional Java capture selection originates from the camera-controller's **horizontal view angle**, before device-specific `exd.a()` and configured millidegree preference handling. The same scan (11,855 generated Java files; JADX 41 individual decompilation errors) found one literal `photoSphereCalibratedFieldOfView` reference, in the postcapture **writer only**; absence of a literal-key reader in emitted classes does not establish non-use elsewhere. Full annotated source and caveat appended to [checkpoint 96](../google-camera-photosphere-checkpoint-96-java-native-fov-policy.md).


## 2026-10-08 — checkpoint 97: original Camera1 FOV getter and production mobile source-map bridge

Targeted [public Java getter/config readback #37846758461](https://github.com/Persie0/Playground/actions/runs/37846758461) **passed**. `defpackage/exm.g()` assigns `this.K=this.c.b.b().getHorizontalViewAngle()`; `defpackage/bni.java` initializes source camera properties `u=android.hardware.Camera.Parameters.getHorizontalViewAngle()` and `v=getVerticalViewAngle()`, independently connecting old LightCycle capture FOV to **legacy Camera1 lens parameters**, not a proven Camera2 calibrated distortion model. `defpackage/din.java` names the FOV override config key **`field_of_view_millidegrees`**, read by `exm.b()` and divided by 1000 when positive. Java `exm.a()` then passes selected FOV into native `ResetForPhotoSphereCapture` as detailed in checkpoint 96. A literal search of the 11,855 emitted Java files found one `photoSphereCalibratedFieldOfView` reference, the postcapture **writer only**; missing indirect key usage cannot be ruled out due obfuscation and 41 JADX errors.

Rust [`PhotosphereRust/main`](https://github.com/Persie0/PhotosphereRust/blob/main/src/ffi.rs) now exposes the same native-frame projection to mobile apps via **`photosphere_map_camera_json`** for Swift/C in [`photosphere.h`](https://github.com/Persie0/PhotosphereRust/blob/main/include/photosphere.h) and **`PhotoSphereNative.mapCameraJson`** JNI for Kotlin. JSON accepts explicit 3×3 indexed rotation, panorama width, source lens `linear_fov`/`linear_intrinsics`/`equidistant_fisheye`, and a panorama/source float pixel; error/result envelopes avoid arbitrary intrinsics and unverified distortion defaults. Public [3-config Rust test #37846923448](https://github.com/Persie0/Playground/actions/runs/37846923448) **3/3 passed** (per config **23 projection + 2 FFI camera-map + 20 Google importer tests** plus checks). Separate [Android/iOS release build #37847041486](https://github.com/Persie0/Playground/actions/runs/37847041486) **2/2 passed**. Mobile JSON methods are intended for single-coordinate app preview/debug calls, **not** full pano inner pixel loops. Full [checkpoint 97](../google-camera-photosphere-checkpoint-97-camera1-fov-mobile-ffi.md).


## 2026-10-08 — checkpoint 99: multi-coordinate Kotlin/Swift camera mapper passes three-way CI

Implemented two bounded batch requests in `Persie0/PhotosphereRust/main` via existing `photosphere_map_camera_json` C/Swift ABI and `PhotoSphereNative.mapCameraJson` JNI entry point: `panorama_to_source_batch` and `source_to_panorama_batch`. They share calibrated lens + native row-major rotation across all samples, map up to **16,384** point pairs per call, return positional `null` for individual unmappable points and `mapped_count/input_count`, reject invalid shared inputs, and leave original single-point APIs unchanged. The direct high-throughput Rust image renderer is unaffected; batching is for phone preview and debug overlays.

**Public Playground [batch validation #37849606317](https://github.com/Persie0/Playground/actions/runs/37849606317): 3/3 jobs passed** (default, portable, Android-JNI); each **5 camera API tests + 22 projection tests** and corresponding cargo check passed. Documentation and C/Swift header updated. [Checkpoint 99](../google-camera-photosphere-checkpoint-99-mobile-camera-batch.md). Separate [parallel Gamma/flow analysis #37849744695](https://github.com/Persie0/Playground/actions/runs/37849744695) is investigating the still-unverified 39-point sample lattice and native flow Jacobian; do not report those completed until evidence is inspected.


## 2026-10-08 — checkpoint 100: 39-band GammaAdjuster sampler recovered (≈1,982 rays), Rust implemented and 3-way CI green

New parallel public [Ghidra #37849744695](https://github.com/Persie0/Playground/actions/runs/37849744695) **2/2 passed** and independent [Capstone ARM64 #37850090098](https://github.com/Persie0/Playground/actions/runs/37850090098) passed. `FUN_00440994`'s formerly allocator-truncated `0x5e38` sample constructor reveals **39 latitude bands**, **not 39 directions**: f32 colatitude step bits **`0x3da25680`**, half-step **`0x3d225680`**, `N=trunc(2π / (step/sin(colatitude)))` azimuths per ring, start at azimuth half-step and generate float triples **`(sinθ·sinφ,sinθ·cosφ,cosθ)`**. Approximately **1,982** rays; the constructor initially reserves capacity for 2,010 float triples. This is the source of GammaAdjuster's roughly even-spaced spherical samples, a substantive correction to earlier documentation calling them an unverified "39-direction" grid.

`PhotosphereRust/main` commit `cb97f096` replaced the former dense **192×96 (18,432 candidate)** gamma overlap scan with the recovered **39-band near-2k-ray lattice**, cached once via `OnceLock`. The image/accessor parity remains unresolved, but the sample-count reduction is about **9.3×**, not a measured 9.3× runtime acceleration. **Public [Rust photometric CI #37850377106](https://github.com/Persie0/Playground/actions/runs/37850377106) 3/3 jobs passed** (default, portable, Android-JNI), each **4 photometric tests** and cargo check. [Checkpoint 100](../google-camera-photosphere-checkpoint-100-gamma-latitude-lattice-flow-sampling.md).

Same Ghidra sweep independently confirmed `FUN_001ff7dc`'s strict `1<x<width-1`, `1<y<height-1` grayscale bilinear validity sampling; `FUN_001ffab0` compacts valid samples into a 3-column optical-flow coefficient matrix and intensity residuals; `FUN_001fff14` solves for a 3×1 update by selected solver type. **The native dense-flow Jacobian coefficient builder itself is not fully recovered**, so numerical parity is not claimed.

## 2026-10-09 — checkpoint 101: three-track pinned ARM64 cross-check and next concrete flow virtual

Two independent public Playground matrix runs [#37853396032](https://github.com/Persie0/Playground/actions/runs/37853396032) and [expanded #37853506889](https://github.com/Persie0/Playground/actions/runs/37853506889) each **passed all 3/3 tracks**, covering GammaAdjuster lattice, dense flow and session metadata, with SHA-pinned native lib and Capstone disassembly. The 39-band **nominal count resolves to 1,982 directions** (full 39-entry per-ring distribution recorded); gamma allocator wrapper raw `0x341dc0` sets `1.0/1.75` then *tail-branches* to raw `0x340994`, explaining zero direct BL references to constructor. Native Android `sincosf` last-bit parity remains untested.

New optical-flow dispatch evidence: `FUN_001ffc30` invokes **virtual +0x10 BEFORE** calling `FUN_001ffab0` at raw `0xffe04`; the latter calls `FUN_001ff7dc`, then **copies already-populated 12-byte (three-float) coefficient rows** and constructs intensity differences. It does not by itself recover the coefficient formulas. Afterward flow invokes virtual +0x18, `FUN_001fff14` solver and virtual +0x20/+0x28/+0x30. **Concrete vtable +0x10 is now a targeted missing producer**, avoiding the mistaken inference that sampler/compactor proves the Jacobian.

Native metadata audit reconfirmed **three direct storage constructor BL callsites**, zero direct metadata writer/reader BL callsites (compatible with **known virtual dispatch**, not absence of use), and one pinned-ELF literal occurrence each for `session.meta`, `source_photos_count`, `orientations.txt`, `ground_truth.txt`. Neither native writer reset policy nor original per-device session numeric format is established. Full [checkpoint 101](../google-camera-photosphere-checkpoint-101-three-track-native-audit.md). All GitHub Actions ran on public `Persie0/Playground`, not a private repository.

## 2026-10-09 — checkpoints 102–103: concrete native CameraRotationModel flow vtable and Java orientation writer

Public Playground [three-track pinned ARM64 #37855344832](https://github.com/Persie0/Playground/actions/runs/37855344832) passed **3/3**, and [independent RTTI readback #37855508996](https://github.com/Persie0/Playground/actions/runs/37855508996) passed. Native virtual model vptr **raw 0x3fd398**, RTTI **`cityblock::portable::CameraRotationModel`**, has virtual **`+0x10 -> FUN_001fd76c`** (3×3 rotation/ray projection), **`+0x18 -> FUN_001fdcc0`** (the recovered three-component Jacobian equation from checkpoint 39), **`+0x20 -> FUN_001fd9ac`**, **`+0x28 -> FUN_001fdbf0`**, **`+0x30 -> FUN_001fdcb0`**. `FUN_001ffc30` calls +0x10 before `FUN_001ffab0`'s validity sampling/row compaction and +0x18 before the `FUN_001fff14` 3×1 solve; this now identifies the concrete *candidate* virtual numerical model. Its production FOV instantiation/type-selection needs verifying; do not presume all virtual implementations use that table.

The original Java orientation-text **writer is now directly recovered** from [successful pinned JADX #37855549772](https://github.com/Persie0/Playground/actions/runs/37855549772): `defpackage/exk.java` lines 29–40 extracts 3×3 from original f32 array positions **0,1,2,4,5,6,8,9,10**, concatenates nine Java f32 string words each followed by one space, accumulates their f32 sum and appends it as the tenth word and **`\\n`**, then flushes. In `defpackage/exm.java` lines 80–87, initial `new FileWriter(localSessionStorage.i)` **truncates** original `orientations.txt`; undo at lines 138–160 closes it and rewrites the first remaining lines through another truncating FileWriter. **This Java orientations reset does not establish native session.meta reset.** The callback queues JPEG persistence even after a caught orientation-write IOException, making image/orientation consistency checks worthwhile. Native reader's f32 checksum tolerance **0.001** remains as in checkpoint 92.

The Gamma render factory at raw `0x31c618` conditionally calls `0x341dc0` and `0x39a19c` when its option byte `+0x3c` is nonzero; the 39-ring generator's wrapper at `0x341dc0` sets **1.0/1.75** and tail-branches to raw `0x340994`. This explains zero direct BL calls to the generator but does **not** settle the real source image/accessor pixel conventions.

Full [checkpoints 102–103 technical report](../google-camera-photosphere-checkpoint-102-103-flow-vtable-java-orientations.md). A separate [Ghidra flow caller readback #37855643212](https://github.com/Persie0/Playground/actions/runs/37855643212) was launched; evaluate its final result independently before asserting constructor vptr installation.

## 2026-10-09 — checkpoint 104: embedded CameraRotationModel constructor now confirmed

New [public Ghidra constructor-focused run #37855936025](https://github.com/Persie0/Playground/actions/runs/37855936025) **passed**. Ghidra now directly traces `FUN_001f327c` initialization of the alignment-track object, including **embedded model vptr at offset +0x58**. A model destructor/cleanup routine `FUN_001f3378` writes **`&PTR_FUN_004fd398`** at the same offset before reclaiming owned memory. The raw ELF vtable identifies `cityblock::portable::CameraRotationModel`, its **`+0x10 -> FUN_001fd76c`** projection and **`+0x18 -> FUN_001fdcc0`** Jacobian routine. This closes the concern that the model's vtable might be only an unreachable stale symbol. Still to trace: how the production FOV path selects its motion model and whether another model can be used at runtime.

The same Ghidra pass decompiled `FUN_001f4010` invoking `FUN_001f3c80` and `FUN_001f40f0`, corroborating image-pyramid setup before the alignment tracker. Full [checkpoint 102–103 report with constructor addendum](../google-camera-photosphere-checkpoint-102-103-flow-vtable-java-orientations.md).

A public [three-lane checkpoint 104 investigation #37856452790](https://github.com/Persie0/Playground/actions/runs/37856452790) was also launched for **flow owner selection, Gamma source-consumer path, and session metadata lifecycle**, each using checksum-pinned original binary and the existing Ghidra sweep. Treat this as launched, **not completed**, until each job's result and recovered instructions have been inspected. All GitHub Actions are in public `Persie0/Playground`; no private Actions usage.

**Checkpoint 104 completed (2026-10-09):** All three public [Ghidra matrix jobs #37856452790](https://github.com/Persie0/Playground/actions/runs/37856452790) **passed 3/3**; the former launch-only status above is now superseded. Flow-owner `FUN_001f2af8 -> FUN_001f4010 -> FUN_001f40f0 -> FUN_001ffc30` is verified with model ownership and pose writeback. Render-factory `FUN_0041c618` asserts `aligned_ptr` and `thumbnail_ptr`, checks matching camera counts and, when render byte `+0x3c` is set, calls `FUN_00441dc0(thumbnail_ptr,...)` to initialize the recovered 39-ring GammaAdjuster sample lattice. **Gamma rays come from the thumbnail accessor**, not necessarily the full-resolution aligned-image accessor; native per-pixel sampling geometry still needs work. Metadata function `FUN_0041aa40` merely joins **`session.meta`** to the session root; `FUN_00419b74` still **appends** nine named `key,value` records and no global native metadata-truncation routine was established. Java `orientations.txt` truncation on init/undo is separate. `FUN_0021a0e8` is a rendering owner, not a proven metadata reset. Full [checkpoint 104](../google-camera-photosphere-checkpoint-104-flow-owner-gamma-session.md); outstanding full per-pixel native gamma parity, alternate flow model selection, actual session capture corpus, camera intrinsics and native pano output comparison.

## 2026-10-09 — checkpoints 105–109: native Gamma RGB sampling, exact pair threshold and StandardRosette geometry

Public pinned native runs [105 #37858801235](https://github.com/Persie0/Playground/actions/runs/37858801235) **3/3**, [106 #37858914856](https://github.com/Persie0/Playground/actions/runs/37858914856) **2/2**, [107 #37859039010](https://github.com/Persie0/Playground/actions/runs/37859039010) **2/2** (Ghidra ran but full constructor remained allocator-truncated), [108 #37859375830](https://github.com/Persie0/Playground/actions/runs/37859375830) **3/3**, and [109 #37859645486](https://github.com/Persie0/Playground/actions/runs/37859645486) **2/2** establish the following *direct native* behavior:

- `FUN_00440994` projects native Gamma lattice rays to thumbnail pixels via virtual `+0x98` and reverse-maps center/corner via `+0xa0`. Accepted projected f32 coordinates use `FCVTZS` truncation and integer bounds, then **one RGB3 pixel** at `base + row*stride + 3*x` (no bilinear blend), with original binary64 intensity weights **R=0.2989, G=0.5871, B=0.114**. It builds indexed 16-byte per-ray records and pairwise sums/counts.
- **Correct prior provisional normalization error:** raw `0x3412a8..0x341324` computes directed mean `sum/(count*255.0)`, **not** the earlier 248.02734375 at this stage. It clears both directed pair counts when either normalized mean is **below 1/102** and later admits only `count>5` pairs to the normal equations.
- `StandardRosette` real C++ vptr **raw `0x40dc10`**, Ghidra `0x50dc10`, matches Gamma virtual offsets `+0x98=FUN_00445798` and `+0xa0=FUN_0044587c` recovered in checkpoint 71: **`R_k*ray -> camera_models[k].Project`**, reverse **`R_k^T * camera_models[k].Unproject`**. The dynamic assignment of this exact vptr to thumbnail instance still needs confirming. An RTTI search false candidate `InMemoryImageAccessor +0x98/+0xa0` crosses destructor entries and cannot be used.
- Rust [`PhotosphereRust/src/photometric.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/photometric.rs) changed on `main` in [nearest-sample commit `ce1051b6`](https://github.com/Persie0/PhotosphereRust/commit/ce1051b6c65eb9d13b05c01da71a5012de1bd827) and [pair-normalizer commit `f54ad712`](https://github.com/Persie0/PhotosphereRust/commit/f54ad7127e1f2663c3a9489173cb38d34f64df12): gamma-only nearest RGB sampling, no artificial 3% border, **255** pair normalization, zero-luminance retained for mean, **1/102** minimum mean. The separate robust exposure-gain estimator remains untouched.
- [Public Rust CI #37859583281](https://github.com/Persie0/Playground/actions/runs/37859583281) **3/3 green** (default, portable, Android-JNI); **8/8 photometric tests** in each, `cargo check --all-targets` passed, (format checking was not run in this focused workflow).

Full [checkpoints 105–109 detailed report](../google-camera-photosphere-checkpoint-105-107-gamma-nearest-thumbnail.md). Still missing native thumbnail camera-lens intrinsics and actual dynamic class selection, exact cos-angle gating, image scaling and original-device differential capture fixtures. **Do not label pixel-identical Google Camera parity achieved.**

## 2026-10-09 — checkpoint 110 shared-ray Gamma performance refactor

New `PhotosphereRust/main` commit [`60c8b50e`](https://github.com/Persie0/PhotosphereRust/commit/60c8b50e41ec8d00b57a9f16b7c0f73f8754f3b5) restructures the GammaAdjuster source-image loop to **project each of the ~1,982 ray directions once per camera**, collect the valid `{image index, luminance}` samples, and update the pairwise sums/counts, matching the native memory-conscious loop at raw `0x340da8..0x341150`. This replaces O(rays×camera-pairs) duplicated projection work with O(rays×cameras) projections plus pair counter updates (which still grow with overlapping pairs). The pre-existing approximate camera calibration, coarse pair-overlap filter and native gamma 255/1-102 thresholds remain; algorithmic speedups are **not** yet benchmarked on device.

Added direct reference test comparing every directed count and log mean for a three-camera synthetic set against the prior pairwise sampler. First public full suites on the pinned optimized commit [#37860037653](https://github.com/Persie0/Playground/actions/runs/37860037653) **passed functional Rust tests but failed broad `cargo fmt --all -- --check`** due existing formatting differences across many unrelated files. To isolate regression behavior, [new public pinned full functional run #37860218302](https://github.com/Persie0/Playground/actions/runs/37860218302) removes only this unrelated formatting gate and retains `cargo test --all-targets` for default, portable, Android-JNI. Inspect final status before asserting all matrix jobs green. Full [checkpoint 105–110 report](../google-camera-photosphere-checkpoint-105-107-gamma-nearest-thumbnail.md).

**Checkpoint 110 functional validation final (2026-10-09):** [Pinned three-configuration public Playground all-target test run #37860218302](https://github.com/Persie0/Playground/actions/runs/37860218302) **3/3 SUCCESS** for commit [`60c8b50e`](https://github.com/Persie0/PhotosphereRust/commit/60c8b50e41ec8d00b57a9f16b7c0f73f8754f3b5). Each config passed **151 library tests**, plus default & Android-JNI **1+10+2** additional tests and portable **1+7+2** additional tests; the synthetic shared-ray Gamma direct pairwise equivalence test passed in each config. Earlier full suite #37860037653 functional tests also passed but entire run was marked failure due unrelated whole-repo `cargo fmt --all -- --check` discrepancies. The final workflow deliberately tests *functionality* only; no broad formatting-clean claim or on-device performance measurement is made.

## 2026-10-09 — checkpoints 111–120: Gamma angular aperture, real capture thumbnails and RLE byte fills

Verified original pinned `liblightcycle.so` in public CI: [111 four-lane #37860923932](https://github.com/Persie0/Playground/actions/runs/37860923932) **4/4**, [112 three-lane #37861062597](https://github.com/Persie0/Playground/actions/runs/37861062597) **3/3**, [113 Java #37861084395](https://github.com/Persie0/Playground/actions/runs/37861084395) **passed**, [114 RLE-dispatch #37861202355](https://github.com/Persie0/Playground/actions/runs/37861202355) **2/2**, [115 exact fill operands #37861281053](https://github.com/Persie0/Playground/actions/runs/37861281053) **passed**, [116 runtime thumbnail #37861329353](https://github.com/Persie0/Playground/actions/runs/37861329353) **passed**, [117 thumbnail conversion #37861410447](https://github.com/Persie0/Playground/actions/runs/37861410447) **2/2**, [118 creator/resizer #37861570078](https://github.com/Persie0/Playground/actions/runs/37861570078) **2/2**, [119 numeric width provenance #37861660372](https://github.com/Persie0/Playground/actions/runs/37861660372) **passed**. [Checkpoint 120 JNI/options trace](https://github.com/Persie0/Playground/blob/main/.github/workflows/photosphere-checkpoint-120.yml) was started; inspect its final conclusion before assigning more precise runtime defaults.

**New recovered original rules:**

- Gamma sample aperture now specified: `cos_limit=dot(normalize(Unproject((W/2,H/2))),normalize(Unproject((0,0))))`, using actual per-image camera/rosette inverse projection. A candidate sphere sample passes to native +0x98 pixel projection only if `dot(center_ray,sample_ray) >= cos_limit`, with direct `FCMP; B.MI` at raw `0x340f28..0x340f2c`. This is per-camera angular visibility and depends on actual lens/thumbnail geometry, not a universal preset.
- Standard **LinearCamera** native ctor `FUN_00431344` initializes correction pointer **`camera+0x30=0`**. The actual session preview rosette `FUN_0011b964` collects model pointers via the provider into `FUN_004440ec`; capture-specific optional correction state is not proven absent.
- Normal capture thumbnail creation is **`SimpleThumbnailCreator`**, native vptr **0x40cbd8**, `+0x10=FUN_003193fc`, not necessarily the separately exported `CreateThumbnailImage` JNI JPEG90 helper. It invokes `FUN_0030aee4`, generating an **in-memory 3-channel 8-bit thumbnail** with output width `creator+8`, height `int(double(width)*source_height/source_width+0.5)`; `FUN_003466c8` adds to the in-memory accessor. `FUN_00117b10` dispatches optimized or generic resampling depending on source/output dimensions. The real ctor `FUN_00319308` sets `creator+8` from its parameter. The **one direct call** `FUN_0011a204+0xd0` passes options field **`[x19+4]`**; numeric user/default source is still being traced. Current Rust 640px input is **not** confirmed native.
- Original native RLE `+0x58` expansion receives **fill 1** at masked seam paths raw `0x3360c4,0x3373b8,0x3376a4`, whereas graph-cut temporary paths `0x33b804/0x33b81c` and separate render-bounds `0x31e1d4` use fill **100**. This demonstrates actual unit-binary mask decoding in the native seam family, consistent with downstream `S/9` feathering. Complete proof of the selected final blender input mode per renderer remains pending.

Detailed [checkpoint 111–120 investigation](../google-camera-photosphere-checkpoint-111-117-camera-gamma-thumbnail-rle.md). No real-device capture/differential panorama fixture or mobile performance measurements were supplied. This investigation **did not** change Rust stitcher or photometric core: do not claim pixel-parity or regression tested source changes.

**Checkpoint 120–122 follow-up (2026-10-09):** Native [120 #37861769784](https://github.com/Persie0/Playground/actions/runs/37861769784) **3/3**, [121 #37861897463](https://github.com/Persie0/Playground/actions/runs/37861897463) **passed**, [122 #37862035959](https://github.com/Persie0/Playground/actions/runs/37862035959) **passed**. Normal capture thumbnail numeric width `SimpleThumbnailCreator+8` is the upper 32-bit word of a two-u32 packed dimension argument supplied to session reset object `FUN_0010f0fc` at its third parameter `x2`; it passes unchanged through `FUN_0010f310` and `FUN_0011a204` to the creator constructor `FUN_00319308`. Its actual device/runtime numeric value **is not established**. Do not replace Rust's 640-pixel pragmatic input with an invented constant; full [checkpoint 111–122 details](../google-camera-photosphere-checkpoint-111-117-camera-gamma-thumbnail-rle.md).

## 2026-10-09 — checkpoints 123–132: original Gamma thumbnails 320px, byte LUTs, native aperture in Rust

Major original-native ambiguity **resolved**: SHA-verified `FUN_002188b8` at raw ELF `0x1188b8..0x1188c8` returns packed `(uint32(mode) | ((uint64_t)320<<32))`, whose upper 32 bits pass unchanged through native reset and session factory to the production **SimpleThumbnailCreator+8 width**. This is **320px**, while `w5=0x640=1600` in the same common reset call is an **independent matching/processing width**, not the source thumbnail resolution. Java `exh.b(String,float)` invokes `ResetForPhotoSphereCapture` without a Java width argument. [Native #37862361110](https://github.com/Persie0/Playground/actions/runs/37862361110) **3/3**, [Java #37862376199](https://github.com/Persie0/Playground/actions/runs/37862376199) **passed**, corrected [JNI/numeric #37862713542](https://github.com/Persie0/Playground/actions/runs/37862713542) **2/2**; older notes that the native thumbnail's numeric width was unknown are now superseded.

**Rust implemented** native per-camera Gamma angular gate in [`PhotosphereRust` commit `f0025b6b`](https://github.com/Persie0/PhotosphereRust/commit/f0025b6b284b40842461512e7c14726c8fe4ba45), using inverse projection of `(W/2,H/2)` and `(0,0)`, normalized rays and cosine threshold before nearest thumbnail RGB, with the still-approximate source pinhole calibration. Then [`dba1dcf9`](https://github.com/Persie0/PhotosphereRust/commit/dba1dcf91301662491e9a7199a8e63967fc44f79) changed Gamma thumbnails from provisional max-side 640 to **320px width** and `trunc(320*H/W+0.5)` height; bounded intermediate JPEG decode + Triangle resampling retained for memory control, and separate robust-gain fallback left unchanged. Original angle-only pinned full Rust [CI #37862449741](https://github.com/Persie0/Playground/actions/runs/37862449741) **3/3 SUCCESS**; final updated 320px+angle full [CI #37862724787](https://github.com/Persie0/Playground/actions/runs/37862724787) **3/3 SUCCESS**, each **154 library tests** and full integration all-target tests: 167 tests default, 164 portable, 167 Android-JNI host.

**New pixel parity finding:** native resizes source RGB8 via `affine_gamma_downsizer.cc`: original fixed-point area/partial-row accumulator `FUN_0049e5c8 → FUN_0049e718 → FUN_0049e91c` (Ghidra [#37863002939](https://github.com/Persie0/Playground/actions/runs/37863002939), **2/2**). Two static LUTs reside in original `.rodata`, source-byte `uint32[256]` at `0x8eb74` and inverse/output lookup starting at `0x8ef74`, native GOT `0x4148f8,0x4148f0` ([#37863080628](https://github.com/Persie0/Playground/actions/runs/37863080628) **2/2**, roundtrip [#37863199068](https://github.com/Persie0/Playground/actions/runs/37863199068) **passed**). Original inner loop uses 30-bit fixed-point weighting and `+0x20000000` rounding, then output-table `(+5)>>3` with an extra **+1** index. Rust's Triangle resizing has **not** yet been changed to the unported affine-gamma filter, so exact thumbnail pixel parity remains an open item. [Full checkpoint 123–132 technical report](../google-camera-photosphere-checkpoint-123-128-native-thumbnail-aperture.md).

No captured stock Photo Sphere source-frame/output pairs are available, so no claim of bitwise native image fidelity, tested device speed, memory, or unchanged panorama output can be made.

## 2026-10-09 — checkpoints 133–135: gamma-aware stock thumbnail scaler reconstruction

[Original pinned affine-gamma transfer source check #37863781314](https://github.com/Persie0/Playground/actions/runs/37863781314) **passed** and independently proved **all 1,281** original Camera LUT values exactly match:
`forward[p]=round(8186*(p/255)^1.6)` for 256 RGB bytes and `inverse[i]=round(255*(max(i-1,0)/1024)^0.625)` for 1,025 output entries. Source `0x8eb74` (256 × u32), inverse `0x8ef74` (1025 × u8); original byte index `1+((value+5)>>3)`. No binary arrays were copied into Rust; `OnceLock` computes the mathematical curves.

**Implemented and committed directly to** `PhotosphereRust/main`: new private [`src/native_thumbnail.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/native_thumbnail.rs), registration in `src/lib.rs`, and Gamma-only integration in [`src/photometric.rs`](https://github.com/Persie0/PhotosphereRust/blob/main/src/photometric.rs). Uses 320px native thumbnail target geometry and **gamma-aware exact rational pixel-area overlap weighting** with u64 accumulators, output inverse lookup, only for pure downscale. If any axis requires upscaling, retains generic Triangle fallback. Image decoder continues to bound JPEG intermediates at 640px; uncalibrated lens model and decoded source differences remain.

[Corrected public pinned all-target Rust run #37863980568](https://github.com/Persie0/Playground/actions/runs/37863980568) **3/3 SUCCESS**: default **159 library + 13 other = 172 passed**, portable **159 library + 10 other = 169 passed**, Android-JNI **159 library + 13 other = 172 passed**. The first run #37863929910 failed compiling due an invalid `u8` array index and was fixed on [commit `0d74ee08`](https://github.com/Persie0/PhotosphereRust/commit/0d74ee08cfe541826f7620e751700950404d7b81); do not present that first run as green.

**Further Q30 investigation:** reconstructed native `FUN_0049e718` streaming fixed-point row-carry algorithm has now been ported in separate **test-only** `resize_affine_gamma_q30`, with Q30 horizontal/vertical source-cell coverage and two signed accumulator rows, directly compared against the production rational-area method on solid colors and uneven source sizes. This is intentionally **not yet switched to production** pending pinned [full checkpoint 135 Rust CI](https://github.com/Persie0/Playground/actions/runs/37864257912) and native-byte fixtures. The original source Q30 rounding differs at some fractional boundaries; tests against mathematical area reference alone cannot establish stock-bit parity. [Full technical report](../google-camera-photosphere-checkpoint-133-134-affine-gamma-rust.md).

**Final checkpoint 135–137 update (2026-10-09):** Native-inspired `affine_gamma_downsizer.cc` **Q30 streaming row-carry** has been **promoted to production** in `PhotosphereRust/main` ([`49ffd053`](https://github.com/Persie0/PhotosphereRust/commit/49ffd053bdd319d8448b0e374fdb05f34bdf8ad2)), superseding the rational-area method (now test-only numerical oracle). It uses exact stock gamma 1.6/0.625 input/output transfer curves, integer Q30 horizontal/vertical fractional coverage, two-row accumulation buffers and native `(+5)>>3,+1` output lookup. Independent differential synthetic suite [#37864257912](https://github.com/Persie0/Playground/actions/runs/37864257912) **3/3 SUCCESS**. Production pinned full Rust [#37864500955](https://github.com/Persie0/Playground/actions/runs/37864500955) **3/3 SUCCESS** — **175 default**, **172 portable**, **175 Android-JNI** full all-target tests (162 library tests in each). Actual **Android aarch64 and x86_64 target** `cargo check` for both default and no-default feature configurations [#37864614881](https://github.com/Persie0/Playground/actions/runs/37864614881) **2/2 SUCCESS**. Exact native image output bytes and hardware runtime benchmarks remain **unverified**. [Detailed checkpoint 133–137 technical record](../google-camera-photosphere-checkpoint-133-134-affine-gamma-rust.md).

## 2026-10-09 — checkpoints 138–140: direct JPEG scanlines into native-like Q30 Gamma

Major source-image fidelity step: [`PhotosphereRust` commit `605bfb7b`](https://github.com/Persie0/PhotosphereRust/commit/605bfb7b613bbf58379fec3336f5591e00043b2b) now decodes the **original full-resolution source JPEG scanline-by-scanline** using existing `libjpeg-turbo-rs` `ScanlineDecoder` (`fast-jpeg` feature), feeding full-resolution RGB rows directly into the production native-inspired Q30 affine-gamma area/carry resizer. This eliminates the former **640px DCT-scaled intermediate RGB image** from the fast Gamma path and preserves original source header ratio for the native **320px-width** thumbnails, without allocating the full-size RGB frame in Rust. Generic PNGs, builds lacking fast-jpeg, and failed/unsupported streaming decodes retain the original bounded decoder/resize fallback. Robust exposure solver unchanged. In-memory Q30 and direct-row Q30 share **the exact same core**, not two approximate implementations.

**Full public Rust regression [#37865294570](https://github.com/Persie0/Playground/actions/runs/37865294570) 3/3 SUCCESS**, **177 default**, **173 portable** and **177 Android-JNI** tests. Synthetic JPEG full-size memory-decode versus streamed decode yields identical 320px Q30 RGB results at tested landscape, portrait and odd geometries. **Android target check [#37865297695](https://github.com/Persie0/Playground/actions/runs/37865297695) 2/2 SUCCESS**, `aarch64-linux-android` and `x86_64-linux-android`, with/default and no-default feature sets. Original native source calibration and final mask/blender provenance were separately analyzed in public [Ghidra #37865139752](https://github.com/Persie0/Playground/actions/runs/37865139752) **2/2 passed**; all remaining native parity claims require inspection rather than inferring device-state from no-correction session constructors. [Detailed 138–140 investigation](../google-camera-photosphere-checkpoint-138-140-streaming-jpeg.md). Device runtime/pixel parity still not verified.

**Checkpoint 141–143 final update (2026-10-09):** Confirmed original **primary stitcher `FUN_00433478` calls seam helper `FUN_0043605c`** which executes source-mask RLE virtual `+0x58` with **fill byte 1**; independent `FUN_00437498` seam helper also does 1-fill RLE expansion. [Two-track native Ghidra #37865506963](https://github.com/Persie0/Playground/actions/runs/37865506963) **2/2 SUCCESS**. Exact final dense-mask receiver through every pyramid level still needs verification. The session-storage linear source camera constructor `FUN_00431344` initializes correction field `+0x30=null`; per-capture actual correction remains unspecified.

**New Rust Gamma improvement** [`2c25f51c`](https://github.com/Persie0/PhotosphereRust/commit/2c25f51c157c2dbf05eec5e407214da5deea02b4): removed the nonnative pairwise `views_can_overlap` center-FOV heuristic from Gamma-only shared-ray accumulation (robust separate gain solver unchanged). Stock Gamma samples camera pairs only when both actually project the same sphere ray; the heuristic could wrongly discard off-axis/shifted-principal-point overlap. New synthetic test with forward axes 125° apart and shifted principal points confirms it. [Full pinned Rust #37865764783](https://github.com/Persie0/Playground/actions/runs/37865764783) **3/3 SUCCESS**: **178 default, 174 portable, 178 Android-JNI** all-target tests; [Android actual targets #37865771640](https://github.com/Persie0/Playground/actions/runs/37865771640) **2/2 SUCCESS** for arm64 + x86_64. All results and remaining limits in [checkpoints 138–143 report](../google-camera-photosphere-checkpoint-138-140-streaming-jpeg.md).

## 2026-10-09 — cross-layer Photo Sphere app/native mapping audit

The [app/native mapping audit](app-native-mapping-audit-2026-10-09.md) consolidates existing evidence into four independently actionable tracks: Java preview/capture and file writes; native flow/FOV model selection; thumbnail Gamma accessor and pixel consumption; final renderer/session metadata. It identifies the specific remaining dispatch, lifetime and on-device differential checks. This is a documentation-only mapping consolidation; **no new native reverse-engineering execution, device fixture, or CI validation is claimed**. The four tracks can be investigated independently using **public Playground Actions**.

## 2026-10-09 — checkpoints 141–144: independently verified native Photo Sphere constructor pointers

Public Playground [checkpoint 141 three-lane original ARM64 mapping #37866646533](https://github.com/Persie0/Playground/actions/runs/37866646533), [checkpoint 144 original pointer-materialization #37866776628](https://github.com/Persie0/Playground/actions/runs/37866776628), and [corrected flow-GOT readback #37866882087](https://github.com/Persie0/Playground/actions/runs/37866882087) all **passed 3/3 matrix jobs**. [Detailed technical report](google-camera-photosphere-checkpoint-141-144-native-constructors.md).

**Concrete new cross-check:** `CameraRotationModel` constructor raw `0x0f327c` forms its vptr **indirectly**: GOT slot `0x4120f0` relocates to `0x3fd388`; `ADD #0x10` produces vptr `0x3fd398`, stored at embedded flow-model offset **`+0x58`** by raw `0x0f32d0`. A direct `ADRP+ADD` search necessarily returned zero; that negative was not absence of constructor installation. Independent direct constructor stores were also observed for `StandardRosette` (raw `0x343ea8` writes vptr `0x40dc10`), `PipelinedImageAccessor`, `AdjusterAccessor`, and `FilePathSessionStorage` (raw `0x3195f4` writes `0x40cc50`). Storage constructor has three direct BL callsites; metadata reader/writer are still virtual. This corroborates existing owner mappings without proving alternate mode selection, session.meta lifecycle, camera distortion or real-device output parity. All analysis ran only on public Playground.

## 2026-10-09 — checkpoint 145: SessionManagerImpl packed mode + thumbnail width proven

[Public Playground 145 three-track original-ELF audit #37867207883](https://github.com/Persie0/Playground/actions/runs/37867207883) **passed 3/3**, adding a directly verified class owner for the thumbnail-size reset chain: `SessionManagerImpl` RTTI, raw vptr **`0x3fd408`** and virtual **`+0x10 → raw 0x10f0fc`**. This method reads the **low 32-bit mode selector 0..5** from original `x2` and forwards the entire 64-bit packed argument unchanged toward the session factory. Prior checkpoints 120–122 proved that its **upper 32 bits supply the `SimpleThumbnailCreator` target image width**. [Detailed checkpoint 145](google-camera-photosphere-checkpoint-145-packed-session-manager.md). This independently establishes the **class identity and bit layout**; the stock native **320px** width and JNI source were already established in [checkpoints 123–128](../google-camera-photosphere-checkpoint-123-128-native-thumbnail-aperture.md) through `FUN_001188b8` and the common reset at `0xed84c`. No new numeric-width claim is needed. Other two lanes rechecked native `LinearCamera`/`FisheyeCamera` vtables and `FilePathSessionStorage` virtual metadata reader/writer. No new device test or original pixel-parity claim.

## 2026-10-09 — checkpoint 146: JNI reset → actual SessionManagerImpl plus camera and metadata provenance

[Public Playground 146 Ghidra three-way #37867337212](https://github.com/Persie0/Playground/actions/runs/37867337212) **passed all 3/3 jobs**. Original `ResetForPhotoSphereCapture` JNI at Ghidra `0x001edb8c` calls common reset `FUN_001ed84c(mode=0,flag=1)` after copying the session-root Java string. Common reset calls `FUN_002188b8`, which (as **already proven in checkpoints 123–128**) packs **320 px** in the upper word of mode field; it then dispatches native session-manager vtable **`+0x10`** to the concrete `SessionManagerImpl` routine raw `0x10f0fc` identified in checkpoint 145. The independent `source-camera` lane confirms `LinearCamera` constructor initializes optional correction `+0x30` to null and that `StandardRosette` enforces equal camera/pose/image counts; later lens correction writes and runtime source-camera selection remain unproven. The metadata lane reconfirms the nine-key native `session.meta` **append** writer and separate restore reader, with **no established metadata reset**. Several Ghidra allocator-backed success continuations remain truncated despite the overall job passing; the [checkpoint 146 report](google-camera-photosphere-checkpoint-146-jni-camera-metadata.md) explicitly marks those limits. No stock-device pixel validation was carried out.

## 2026-10-09 — checkpoint 147: precise virtual call and candidate lens-pointer stores

[Public pinned checkpoint 147 #37867791801](https://github.com/Persie0/Playground/actions/runs/37867791801) **passed both 2/2 analysis jobs**. A corrected word-by-word AArch64 scanner (avoiding the earlier truncated Capstone whole-segment scan) records generic virtual `LDR→BLR` candidates at slot offsets `+0x10/+0x18/+0x20/+0x50`, but slot equality is **not class identity**. The `+0x10` candidate at raw `0xed920→0xed924` matches independently verified native session reset. More important, original raw `0x331660..0x33167c` loads an existing object pointer from **`[x19,#0x30]`**, replaces it with a virtual call's pointer result at `0x33166c`, and conditionally releases the previous pointer. This is a strong **candidate** setter of the same offset used for `LinearCamera`'s optional correction object, not yet evidence that it operates on a live capture `LinearCamera`. The [checkpoint 147 report](google-camera-photosphere-checkpoint-147-pointer-virtual-scans.md) distinguishes untyped candidates from confirmed behavior. Focused follow-up uses public [Ghidra 148](https://github.com/Persie0/Playground/actions/runs/37867899923) to establish the enclosing function and metadata dispatch without asserting runtime camera correction parity.

## 2026-10-09 — checkpoints 148–149: LinearCamera's +0x30 replacement is an optional correction clone

Public original-binary [Ghidra #148](https://github.com/Persie0/Playground/actions/runs/37867899923) **2/2** and follow-up [ARM64 relocation/disassembly #149](https://github.com/Persie0/Playground/actions/runs/37868360361) **passed**. The Ghidra sweep did **not** create functions at raw `0x331620/0x33166c`; those addresses are instructions inside **real LinearCamera vtable +0x10 clone routine at raw `0x3315f8`**. Pinned ELF relocation `0x40d550→0x3315f8` supplies class identity. The method allocates a 56-byte destination, initializes a **null** correction pointer, configures from source FOV/W/H and **only when source `+0x30` is non-null** invokes the source correction's virtual clone `+0x10` and writes the returned object at destination `+0x30` (raw `0x33166c`). It releases an old destination correction if needed and returns the copied camera. This resolves checkpoint 147's previously *untyped* setter as a **copying/clone path**, **not** a newly proven way that stock capture installs its first non-null lens correction. The metadata follow-up confirms `FUN_0021a0e8`'s virtual `+0x18` receiver is a **stitcher**, not the session metadata writer despite slot equality. Original `session.meta` append/reset lifetime remains unknown. [Detailed report](google-camera-photosphere-checkpoint-148-149-correction-clone.md). No actual-device image/calibration comparison was made.

## 2026-10-09 — checkpoints 150–151: aligned-session receivers, saved JPEG ordering and device re-encode

New public original-binary [Ghidra checkpoint 150 #37869796613](https://github.com/Persie0/Playground/actions/runs/37869796613) **passed all 3/3 tracks**, while [corrected original JADX checkpoint 151 #37869953129](https://github.com/Persie0/Playground/actions/runs/37869953129) **passed 2/2**. [Full research report](google-camera-photosphere-checkpoint-150-151-session-alignment-java-persistence.md).

The generic `+0x18` virtual call candidates around native `FUN_0021b5f4` are now typed by decompiled receiver: **`session+0x88` is a progress callback**, updated as `0.9*aligned_count/total`; other candidates involve the thumbnail creator/camera provider, **not verified metadata writing**. `FUN_0021b42c` is an undo/alignment-state handler removing thumbnails and adjusting counts; `FUN_0041a6bc` rebuilds the restored session's `StandardRosette` with a default-constructed **LinearCamera** obtained from image dimensions (null correction on construction). Its identity does not prove original live source-photo distortion was disabled.

The original Java capture callback `exk` **writes and flushes nine-float-plus-checksum orientation** before posting the JPEG save task `ewo`; write exceptions do not prevent posting. `ewo` opens a file stream and writes callback JPEG bytes on usual devices, but on **`Build.MODEL.startsWith("GalaxySZ")`** decodes/re-encodes at **JPEG quality 100**. This device path means stored source JPEGs can differ from original callback bytes. Undo in `exm` explicitly rewrites `orientations.txt`, while `foc` constructs `session.meta` path only; in successfully JADX-decompiled files that is the only literal `session.meta` hit. **Do not infer** no indirect Java/native writer or no metadata reset. The initial 151 run had an invalid grep regex despite green job status; only corrected second run is used. No runtime/pixel parity testing.

## 2026-10-09 — checkpoints 152–159: camera clone closure, real session.meta Java lifecycle, original-Dalvik float math

Public **original APK + SHA-pinned** [checkpoint 152 three-lane native scan](https://github.com/Persie0/Playground/actions/runs/37870515318) **passed 3/3**, [checkpoint 154 vtable proof](https://github.com/Persie0/Playground/actions/runs/37870596756) **passed**. The second raw `camera+0x30` nonzero store at `0x330b2c` is **FisheyeCamera's** virtual clone, proven by original relocation `vptr raw 0x40d480 +0x10 ` at `0x40d490 → 0x330acc`. Like `LinearCamera`'s clone from checkpoint 149, it **only copies an already existing correction**; first installation of non-null live source-camera correction remains unproven. The session object truly receives `FilePathSessionStorage` at raw `0x11a2b8 → session+0x90`, but candidate loads at raw `0x11ba38` and `0x11e518` are **vtable method slot +0x90**, not reads of that storage field. No type-proven metadata writer caller was found. [Exact checkpoint 152–154 report](google-camera-photosphere-checkpoint-152-154-correction-vtable-and-metadata.md).

**Materially closed Java metadata handoff:** corrected original [checkpoint 155 JADX run](https://github.com/Persie0/Playground/actions/runs/37870798387) and [checkpoint 157 complete reader/startup](https://github.com/Persie0/Playground/actions/runs/37870934266) **passed**. `foc.H()` creates timestamped session `session_yyyyMMdd_HHmmss`, attempts to **delete each direct child of the session directory** before starting (therefore an old `session.meta` is subject to deletion on directory reuse; no recursion or success check). It sets `LocalSessionStorage.h` to `session.meta`. After the native `RenderNextSession` invocation returns, Java `eyb.d(Context)` opens **that stored path**, reads records using `line.split(",",2)` into a `HashMap`, and applies **last-duplicate-key-wins** semantics. It then uses the map to populate postprocessed JPEG EXIF/GPano XMP, including optional crop/full width, source photo count, first/last photo times, GPS/location, and heading `(pose_heading+yaw_correction_deg+720)%360`. The nine-field **native append writer** remains verified; its typed actual invocation and optional fields' original producers remain unknown. The generated JPEG is **mutated in Java after native rendering** via EXIF and XMP.

**Critical false-positive elimination:** JADX `eyb.java` appeared to calculate `(int croppedWidth/int fullWidth)*360` using integer division. Independently successful [checkpoint 159 actual original DEX/baksmali](https://github.com/Persie0/Playground/actions/runs/37871104860) proves `int-to-float` on **both** values then `div-float/2addr` followed by `mul-float` with 360.0f. Real original is `(float32(croppedWidth)/float32(fullWidth))*360.0f`, **not** 0/360 integer quantization. Follow the DEX, not misleading Java decompiler syntax.

Original [JNI checkpoint 156](https://github.com/Persie0/Playground/actions/runs/37870868887) **passed**: `CreateNewStitchingSession` only returns/increments an ID at raw `0x41710c`; `RenderNextSession` raw `0xeee00` constructs render options via `0x340560` with 0.2f/0.95f and calls manager virtual `+0x20` (global `0x4170c8`), returning its status; `FinishCapture` raw `0xee234` enqueues the finalized state via the manager's `+0x18`, then destroys the original capture session. Rendering internal completion/metadata provenance still needs type-safe tracing. [All details](google-camera-photosphere-checkpoint-155-159-java-metadata-xmp-dex.md). A first checkpoint 158 adrp scanner returned false zero due to executable padding and its first correction failed due to a Python indent error; neither is valid negative evidence. The **final corrected** [public checkpoint 158 #37871387184](https://github.com/Persie0/Playground/actions/runs/37871387184) **passed**, identifying exact loads of global renderer-manager pointer raw `0x4170c8` in `FinishCapture` (`0xee4c4`, manager `+0x18`), `RenderNextSession` (`0xeee18`, manager `+0x20`), and another native caller at `0xeea4c` (manager `+0x28`; caller identity still unresolved). Its wider matches include nonmatching globals and are not type-proven. No original device or bitwise parity testing. No original device or bitwise parity testing.

## 2026-10-16 — checkpoint 141–143: final 0/1 seam-mask materialization and optional camera correction cloning

Original pinned-Google-Camera native investigations: [Ghidra #37865506963](https://github.com/Persie0/Playground/actions/runs/37865506963) **2/2 success**, [ARM64 checkpoint 142 #38927992170](https://github.com/Persie0/Playground/actions/runs/38927992170) **2/2 success**, [focused ARM64 checkpoint 143 #38928191254](https://github.com/Persie0/Playground/actions/runs/38928191254) **success**. Confirmed actual seam generator `FUN_00433478` directly calls `FUN_0043605c` at `0x3344d0`, where RLE virtual `+0x58` fills a cropped source mask with literal **1** (`0x3360c4`) and remaps it into downstream rendering geometry, including horizontal equirectangular wrap. Temporary graph-cut paths use **100** separately. Current Rust `seam.rs` 0/1 unit masks and 3×3 `S/9` feather were already compatible; no speculative code change.

Camera correction remains unproven in a real capture: native `FUN_003315f8` clones the optional correction pointer from `old_camera+0x30` via object virtual `+0x10` into new LinearCamera `+0x30`; `FUN_00431344` starts with that pointer null, and destructor clears/releases it. This establishes **correction-object propagation support**, not that a specific original phone capture actually installed one. [Detailed checkpoint 141–143 notes](../google-camera-photosphere-checkpoint-141-143-seam-camera.md). Previous full JPEG streaming Rust [#37865294570](https://github.com/Persie0/Playground/actions/runs/37865294570) **3/3 success** (177 default, 173 portable, 177 Android-JNI all-target tests), native Android cross-target [#37865297695](https://github.com/Persie0/Playground/actions/runs/37865297695) **2/2 success**. Actual native-vs-Rust panorama differential still needs a stock capture fixture.


## 2026-10-22: checkpoints182-187 continuation and explicit corrections

[Checkpoints182-183](google-camera-photosphere-checkpoint-182-183-capture-quality.md), [184](google-camera-photosphere-checkpoint-184-gamma-source-order.md) and [185](google-camera-photosphere-checkpoint-185-verified-release-and-limits.md) preserve stable preview layout, persistent corner/edge guidance, measured seam passes, gallery/foreground terminal cleanup, first-shutter supported AE/AWB locks, multiband hole fallback and gamma source-ownership correction. Verified0.7.1 sourcefd53435c passed272/266/272 Rust,50JVM/25Android plus complete native/camera flow; release/evidence/provenance are recorded in185. Original-device timing/pixels remain unverified.

[Checkpoint186](google-camera-photosphere-checkpoint-186-coverage-workspace-native.md) records a reachable nominal-frustum-gap witness under old high-pitch axis gates;0.8.0 source830a8efc adds immutable-plan/nonpolar roll safety, crop-local coverage and tile-aligned crop workspace. Local277Rust/58JVM and byte-identical controlled host outputs are verified; workspace/RSS fall, but timing is mixed. Fresh complete public CI39763937685 is still running. Higher-level signed-i16 reducer is ported and oracle-tested but stays outside production RGB/YUV construction. Negative public automatic-crop search remains visible beside explicit-crop RED/GREEN tests.

[Checkpoint187](google-camera-photosphere-checkpoint-187-native-producers-and-policy.md) joins decoded image dimensions into alignment-time per-image camera clones, then distinguishes the finalizer helper that clones one index0 prototype repeatedly; actual final-render input ownership stays unjoined. It directly executes the byte base predictor and Q7 wrapper, and traces native mask-provider empty/skip/error progress paths. It corrects the earlier0x11a108 progress-updater receiver attribution: renderer arg3 comes from work-item+0x20, distinct from arg1's pair; neither of two indirect+0x10 calls proves its runtime type. The independently established low/high RangeProgressUpdater children remain valid. Exact mode2 output-camera subtype/identity, whole signed builder/residual/collapse and original-device parity remain unresolved. New host-policy sampling covers896 accepted pose sets with zero1-degree raster holes, a bounded negative result. No persistent Saving state was found after terminal cleanup; a narrow store-complete-before-terminal-notify window is documented without claiming a device reproduction.


Release follow-up:0.8.0 source830a8efc passed full public CI39763937685 (fresh277/271/277Rust,58JVM/25Android, bothJNI/16KB/lint/package and complete two-photo camera flow). Evidencea45b69fd and docs47ff8006 are adopted without app-code changes. Release8,113,716bytes SHA256a3ec1bf82db49c7b3629794782f7ec436e327932bb94954a9827fb41882f531b; public artifacts0. The CI raw-log preservation claim was corrected after finding ignored `.log` copies; future `.txt` copies are checked against ignore rules. Notes correction39766592418 passed without changing the APK or source pin. See186-187 for provenance and qualified parity limits.


[Checkpoint188](google-camera-photosphere-checkpoint-188-whole-source-builder.md) directly executes whole0x3297ec for nine zero-origin grayscale cases/N2-4. Seventeen generated i16 planes/1,174 pixels plus all base residual planes match original-ELF component composition. Independent review verifies returned PC/native entry/scaffolding counts and corrects a temp-constructor count assumption. This is not yet an independent Rust builder differential, production chroma footprint, collapse/blender or original-device proof. No app code changes follow frozen830a8efc; verified0.8.0 remains the release. All probes, numeric fixtures, corrections and limits are retained.


## 2026-10-22 — checkpoint 189: independent builder port and actual renderer owners

[Checkpoint 189](google-camera-photosphere-checkpoint-189-pyramid-camera-blender.md) closes the finalizer-rosette consumer path into mode-2 DirectPixelMapper and identifies FinishCapture as the separate queued output-camera producer. Active projection selector/subtype remains bounded. Native high-loop processor is YUVMonolithicMultibandBlender; skipped source passes can advance progress. NoMask gate reachability remains unresolved. A private fixture-first whole-source builder port is in progress; direct probing corrects 0x3a32a0 to a sparse intermediate rather than a standalone full expansion. Current-source JVM tests pass58; the stale15-test result is superseded. Research/application visibility wording and private user-attachment recovery limits are explicitly recorded. No new APK or complete parity is claimed.


Checkpoint189 port follow-up: private sourcee6ae443a independently implements the zero-origin source builder and both per-channel collapse paths. Local284/278/284 Rust checks (17 suites per mode) pass. Direct original/Rust whole-caller comparison covers24 cases/N2–6 and41,028 exact bytes; captured regression fixtures separately cover9 builders,12 signed-extreme/crop expansions and8 collapse paths. The complete expansion attribution is corrected to the composed callers, while0x3a32a0 alone is sparse. These helpers remain outside live RGB rendering. Fresh public CI39803603034 is validating Android; the current user-facing release remains verified0.8.0 from source830a8efc.


Checkpoint189 final verification: public run39803603034 passed fresh284/278/284Rust,58JVM/25Android, both JNI/16KB/lint/APK and full two-camera recovery/undo/measured-progress/terminal-notification/gallery flow. Private evidencee92f8646 is parented by exact sourcee6ae443a; final docsdc27d8cb preserve all120 non-validation blobs. Full Rust logs, XML and screenshots are retained privately and byte-verified; public artifacts0. No new release/tag. The24-case original/Rust pyramid differential is exact, while production YUV and physical-device parity remain open. [Final evidence and limits](../../research/photosphere/checkpoint189/validation.md).


## 2026-10-22 — checkpoint 190: chroma, clamped mask regions and coordinate phases

[Checkpoint190](google-camera-photosphere-checkpoint-190-chroma-mask-origins.md) independently ports the original one-channel chroma downsize: 373 full original dispatcher calls / 8,466 bytes match the Q30 equation, all 256+1,025 transfer entries match, and 96 additional live original/Rust cases / 115,831 bytes are exact. The private fixture includes 28 complete image cases / 599 samples plus all 256 identity mappings; equal-size resize still quantizes the transfer pair.

Whole original mask evidence covers 320 primary + 60 fresh cases / 196,700 coefficients. Zero padding is explicitly rejected: neighborhoods clamp to the selected ROI edges, ordered boundary records preserve support, masks are restored and signed attenuation truncates toward zero. Eighteen whole original builders plus eighteen original parent arithmetic-block cases establish aligned coordinate/phase vectors and phase-dependent extents. The builder fifth argument is an even signed coordinate pair, superseding the provisional options label. Half-size-plus-one chroma dimensions are the zero-phase case; nonzero phases add one per axis. The generalized builder and production mask/accumulation integration remain open.

Numerical source092c8db1 passes local289/283/289Rust across exactly17 suites per mode; qualified sourceb1258979 adds only two documentation corrections, with Rust/Cargo/fixtures unchanged. Private evidence commitdc63b363 retains13 files/205,215bytes, all byte-verified; all123 non-validation blobs match qualified source. Both feature branches advance, main stays unchanged. Public workflowf6e201d1 pins b1258979 and is byte-verified, but no new Actions run has appeared; current-source Android CI remains incomplete. Earlier checkpoint189 Android evidence is not reused. Requested Luna workers are quota blocked; continuation is sequential with author review. No new APK, phone-speed improvement or full1:1 claim follows.


## 2026-10-22 — checkpoint191: complete source-mask outputs in a checked port

[Checkpoint191 report](google-camera-photosphere-checkpoint-191-source-mask-port.md) records the independently written isolated binary-mask operation. Thirteen complete original fixtures cover1,113 coefficients; the separate live original/Rust comparison matches381 calls,196,709 coefficients and10,124 ordered boundary records. Returning the observable owner+0x70 records is required before downstream blending; a coefficient-only prototype and its matrix are explicitly preliminary and excluded. Source masking clamps3x3 samples to the selected phase region, attenuates signed coefficients with truncation toward zero and retains records before center hard gating.

Thirty-two extra original calls qualify checkpoint190's domain: selected1x1 smoothing views produce padding-dependent occupancies, so checked Rust rejects selected smoothing regions under2x2 before mutation. Positive hard-gate-only levels remain supported; the validated builder's reducer outputs leave at least2 after phase subtraction. This is a safe subset, not a claim that arbitrary tiny native views clamp cleanly or that a device crash was observed.

Final source f66f1a06ed7505584be918ea1d3ef2958a68a8ef passes293/287/293 Rust tests across17suites each, zero failed/ignored. All126 product-file hashes stay fixed. Source readback verifies6files/151,499bytes. Private evidence child bd161bd6480c1d4c6fa92f25a32226b191fd24f2 verifies20files/333,333bytes and all126 non-validation Git blobs identical; both app feature branches advance together. Source and CI independent Luna reviews report no confirmed defects; reviews did not rerun native/Cargo or Android. Temporary-driver inventory interruptions and three deliberate REDs are retained, with preliminary logs separately named.

Public Playground CI5bd7956acdfbe245f6c870ab61f22f6dcf2e1fa4 pins that exact source and requires the new counts plus four mask regressions,58JVM/25Android and the existing capture/recovery/progress/notification/gallery/ABI/alignment gates. Both CI files verify17,499bytes. No run has been observed for this head: current-source Android remains incomplete. The0.8.0/code9 APK is unchanged. Production renderer integration, native origins/collapse, accumulated boundary normalization, active runtime calibration and real-device speed/image equality remain unresolved.


## 2026-10-22 — checkpoint 192: signed origins and active pyramid views

[Checkpoint 192](google-camera-photosphere-checkpoint-192-parallel-native-phase.md) extends the isolated constructor/collapse to signed even origins. The 72 complete original calls represent 36 distinct owners, 5,785 unique coefficients, 13,085 unique base residual bytes and 72 captured outputs. Phases select leading interior views while filter centers stay at 2*k. Leading margin copies and both alternate edge passes are pinned. Normal collapse is not generic source identity: only 4 of 12 varied holdouts are source-equal, so native final bytes are checked directly.

Review found the stable 3×3 negative-origin cycle and missing range guard. Native positive signed-i32 dimensions/counts now validate before preflight, with safe RED and rejection regressions. Source 968a83ab05975c462baaa7aa8f085933b7c9bb11 passes 297/291/297 Rust tests across 17 suites per mode, zero failed/ignored, with a stable 127-file inventory. Evidence c12223d39df667c68d1cd8263268014dbfe842e4 retains private logs/readbacks and identical product blobs.

Other parallel domains establish signed-add and boundary arithmetic blocks; the concrete ordinary-mode-0 selector chain to equirectangular output; per-component finalization and its inner output-policy caller; and the corrected ROI threshold/chunk equations, including signed wrapping and f32 rounding. Rejected 19,520/min interpretations remain documented. Full merge/normalization, runtime calibration, device equality and phone speed are unverified. Exact-source Playground CI 2bf6fa7e1d352240fdada62d5c85670da866809d is prepared but has no observed run. Both PRs stay open/unmerged; mains and latest 0.8.0 APK remain unchanged.


Checkpoint192 Android closure: [Playground run39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) completed successfully at exact public CI commit `2bf6fa7e1d352240fdada62d5c85670da866809d`, pinning private source `968a83ab05975c462baaa7aa8f085933b7c9bb11`. Fresh same-run Rust counts are297/291/297 across17suites per mode;58JVM and25emulator tests pass. Both native ABIs and16KB ELF alignment pass. The packaged two-photo flow passes capture, process-death recovery, undo/recapture, foreground rendering, session reuse, measured stitch/seam progress, terminal notification cleanup, coverage/edge guidance, gallery publication and unchanged original source hashes. The36private CI evidence files (1,061,362bytes) are retained at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`; all127product blobs still equal the source pin. Public artifact count is0. Earlier “no run observed” entries describe their observation time and are superseded by this closure. The0.8.0/code9 user APK is unchanged; production native-pipeline integration and original-device image/capture/speed equality remain open.


## 2026-10-23 — checkpoint 195: native planar interleave

[Checkpoint 195](google-camera-photosphere-checkpoint-195-native-planar-interleave.md) pins the original LightCycle ELF and checks the YUV blender vtable/call path with 34 disassembly assertions. A fresh Unicorn run executes native routine 0x321718 in six layouts; all bytes and sentinel returns match. It confirms inclusive right/bottom crop coordinates, argument-ordered three-plane interleave, byte destination pitch, and untouched row padding/canaries. The corrected probe explicitly records that the initial half-open expectation was wrong. The app port is a bounded helper only; it does not change the RGB production renderer. Full parent/normalizer, seam choice, image equality, device performance and 1:1 parity remain open.


## 2026-10-23 — checkpoint 196: packed region accessor

[Checkpoint 196](google-camera-photosphere-checkpoint-196-packed-region-accessor.md) corrects the recovered checkpoint193–194 label for 0x32a474: static instructions and direct call sites identify an indexed container accessor, not a normalizer. A fresh Unicorn run executes the original routine for index0's dedicated field and indices1/2 from its vector, transporting three distinctive packed 64-bit pairs unchanged. Callers split the halves and combine them with bounds, supporting (but not proving) signed x/y coordinates. The object layout is synthetic; no Google heap or panorama was executed. No app getter was added. Downstream normalization, parent lifecycle, YCbCr ownership, seam choice and device equality remain open.


Checkpoint195 app-port closure: The checked three-plane inclusive-crop interleave helper merged to PhotosphereCleanroom main as `ae3a6495f6cdb1a318a3405eed94a1cbbd7fc91a` (PR #2). The branch source `b8ab8233c6d48163afdbf12818e914b28692de26` passed exact-source public Playground run39878611413:303/297/303 Rust tests across17suites per mode,58JVM/25emulator tests, lint, both release JNI builds, APK packaging and16KB alignment. Its two-source packaged flow passed capture, recovery, undo/recapture, stitch/seam progress, terminal notification cleanup, gallery publication and unchanged source hashes. The helper is isolated and has no production RGB renderer caller; image/seam parity remains unproven. Full same-run evidence is retained privately.


## 2026-10-23 — checkpoints 197–198: parallel native continuation

Eight parallel Luna tracks reviewed gamma/ImageAdjuster, raw orientation, the tracker and same-frame capture flags, Java AddImage/JPEG pose timing, overlap/collapse plane lineage, target lattice/coverage, registration graph quality, and rendering performance. The pinned 8.8.225.510547499.09 ELF hash is unchanged.

Confirmed additions: native gamma LUT generation uses double exponents and applies the resulting three-byte LUT in place; the app's f64-through-render port fixes a verified byte boundary and merged as PhotosphereCleanroom PR #3 / commit 705cc911. ProcessFrame recomputes and clears capture flags each preview frame, so TakeNewPhoto is a same-frame one-shot; no evidence supports retry/debounce changes. AddImage gets a preview pose before still request, while orientations.txt gets a later callback pose; the final pose precedence is unresolved. The overlap path reserves −32768 as invalid/no-sample, but its producer is unknown. Native raw orientation normalization at 0x1107d4 remains unmodeled. Target generation/hit logic is already represented in the app, including the v2 coverage correction. No safe new blender, optimizer, AE/AWB, scan-target, or performance port was found.

Gamma port validation: 242 unit + 30 integration tests passed, cargo check --all-features and git diff --check passed. Repository-wide rustfmt check found existing formatting differences, so no broad formatting rewrite was applied. The independent Unicorn gamma probe matched 256 entries for each of five tested exponents using a host math.pow hook, not Android Bionic. All details, artifacts, evidence limits, and remaining 1:1 requirements are in checkpoints197–198.


## 2026-10-23 — checkpoint 199: orientation, image adjustment, blend and app audit

Twelve Luna tracks ran in staged parallel waves, with up to six child agents at once. Checkpoint 199 corrects checkpoint 197: the native classifier checks raw `m[5]` pitch first, returns only for `abs(pitch) > 40°`, then calls `0x1107d4` and derives roll from the normalized matrix. Its heading-removal row transform was reconstructed and executed on bounded fixtures using host math hooks; Bionic f32 rounding and one virtual correction branch remain open.

The ImageAdjuster path copies each source view into a derived image and passes that adjusted buffer to an indirect callback. Gamma LUT generation/application is now joined to that derived buffer, but the callback-to-final-mapper alias remains unproven. The app's f64 gamma correction is merged as `705cc911`; no further gamma port is supported.

The sentinel initializer `0x322ffc` fills higher levels of type-1 plane descriptors at parent offsets `+0x50/+0xd8/+0x160` with `-32768`; mode-0 overlap accumulation clears the sentinel before signed addition. Runtime descriptor identity and collapse/output mapping are unresolved. Separately, the main seam path expands occupancy masks with fill value 1 and passes dense coverage masks from the provider into the multiband blender. No full blend port is supported.

The native/default target lattice and hit behavior are represented. The conservative host coverage planner adds explicit poles and differs in north/south emission order. Screen guidance has stable preview bounds and persistent corner cues with tests for rotation and letterboxing; no original GCam pixel layout is established. No concrete remaining service bug was found: completion follows gallery publication, with a narrow timeout race that can report failure after the item becomes readable, not leave a stale “saving” notification. Stage-local seam progress can pause during graph-cut work and is not an ETA.

The live GCam AddImage pose, later callback sidecar pose, and fitted render rosette are distinct paths; restore loads saved rosette poses. The app's sidecar-import/refine path is not proven identical. Camera-model selection, physical exposure variance, exact optimizer parity, production warp worker count, and stock-device pixels/timing remain open. No new product code change was made from these findings; the previously merged gamma fix remains the only app code change supported in this investigation.


## 2026-10-23 — Checkpoint 200 continuation

[Checkpoint 200](google-camera-photosphere-checkpoint-200-luna-continuation-mask-arithmetic-and-app-fixes.md) records the subsequent parallel Luna investigation and ports. App main now includes the exhaustively tested signed mask coefficient primitive (merge `c9ca824288f5a4b36304e744841e633ec42a6fde`) and the letterboxed-preview direction deadzone correction (merge `222f37ea06593f37a59617c0927554060412ab66`). The Android instrumentation regression was added but not run because Gradle 8.9 could not be downloaded in the environment. A review found no justified AE/AWB change without paired photos, no confirmed successful-render notification race, and no device-supported latency optimization. Legacy portrait target geometry has sampled gaps; current v2 world-axis coverage does not. Native mask/provider ownership still cannot be joined to the three final collapse planes, so the production blend remains unchanged. Complete 1:1 image parity is still unverified.


## 2026-10-23 — Checkpoint 201: mask-to-plane dataflow and capture/app parity

[Checkpoint 201](google-camera-photosphere-checkpoint-201-mask-plane-join-and-app-parity.md) adds a hash-pinned 56-instruction static trace from the mask-vector/selector path through per-level selected-plane views to the three records processed by collapse. This supersedes checkpoint 200's unjoined-view conclusion, while final YUV normalization, runtime plane ownership and exact output bytes remain open. Six Luna tracks also audited the sidecar matrix timing, cue/capture target distinction, AE/AWB policy, gallery-provider lifecycle and seam/render timing. No new production RGB blend, exposure, target or service change is supported without device fixtures. Locally, gamma branch 9ab2e76 was fast-forward merged and the isolated source-pyramid/letterbox work was committed as dfb027a. The available compiled Rust unit-test executable passes 244 tests; fresh Cargo and Android runs are unavailable here.

## 2026-10-23 — checkpoint 202: pose producer and app parity

### Completed

- Parallel Luna traces recovered the p000.eyi filtered-pose producer through the p000.exk JPEG sidecar writer. The fixed +90° X rotation, display-angle Z multiplication, column-major indexing, and checksum are now recorded in the consolidated map and checkpoint report.
- Compared native all-state nearest/in-range targeting with engine189's nearest-active overlay cue. The possible cue mismatch is documented, with the original Java arrow selector still unresolved.
- Rechecked Camera1 size/FOV and AE/AWB policy. No source-photo/EXIF evidence supports a capture-policy change.
- Traced engine189 incremental alignment re-solves against native indexed camera-rosette storage. Native pose seeding/update semantics remain unproven; an Android/JNI fixture is the next useful oracle.
- Re-ran the pinned native collapse corpus successfully across four synthetic dimensions. This confirms the existing isolated collapse port, not end-to-end color-plane or panorama parity.
- Ported stage-level gallery notification progress in the local continuation branch: metadata, item creation, actual copied bytes, and final publication. Added regression assertions and strengthened lifecycle image validation to decode the published JPEG.

### Verification and limits

- Checkpoint189 native collapse corpus passed with the pinned liblightcycle hash.
- Android strings XML parsing and git diff checks passed.
- Full Android build/instrumentation remain unverified: the Gradle 8.9 wrapper distribution was not cached and network access blocked download.
- A standalone Kotlin 2.0.21 harness compiled the production GalleryPublisher.kt against minimal API stubs and passed a 2,097,275-byte copy with three increasing byte checkpoints, exact payload equality, and retry URI reuse. It does not validate Android MediaStore or service notifications.
- Gallery byte progress clarifies the long saving stage; a MediaStore call that blocks before copy still needs on-device diagnosis. The stale notification fix is not considered complete.
- No new evidence closes final renderer normalization, three-plane semantics, exact camera-matrix frame convention, or 1:1 output parity.

### Next targets

1. Join the pose producer with the exact final-render pose consumer.
2. Recover the original Java corner-arrow target selector.
3. Compare reported FOV with the still JPEG crop using a chart fixture.
4. Expose native per-step alignment pose estimates in an Android/JNI harness.
5. Capture all three collapse-entry planes and compare the final output.
6. Exercise gallery publication with large files and a slow/failing provider.


## 2026-10-23 — checkpoint 206: native seam defaults, flow basis and Undo focus

[Checkpoint206](google-camera-photosphere-checkpoint-206-native-flow-seams-autofocus.md) preserves six Luna investigations, direct original-code probes and final batch ports. Original IBFS finalizer33dc58 leaves terminal-free residual components at label0, preserving the first mask; the app now uses reverse reachability to sink. Original CameraRotationModel Update→Project closes the negative-Z to positive-Z increment conversion: row-major M=R(dx,-dy,-dz)^T is applied as M^T, yielding public(-dx,dy,-dz). Removing the extra error veto exposed the inherited sign bug, now corrected with three-axis/aligned regression coverage. Original Undo sets forced autofocus; the app retries after durable Undo and deliberately retains the request until an accepted JPEG. Conservative seam row rejection and one fewer float scratch plane reduce work. Final local Rust:314 across17targets; new Kotlin policy:4 tests. Public Android run39961650052 pins app e5f187e2. Native gamma40systems retain double-LUT equality despite up to9ULP solver differences; no speculative solver/camera port follows. Checkpoint206's owner-state diagnosis is superseded by checkpoint207's corrected selector offset; and native even ROI is per-source mask state, not final crop. Original preview tracking, complete YUV integration, noncommuting flow accumulation, device images/timing and exact encoding remain open. All reports/probes, including failed attempts and corrected assumptions, are in research/photosphere/checkpoint206.


## 2026-10-23 — checkpoint 207: retained source flow and complete native accumulation

[Checkpoint207](google-camera-photosphere-checkpoint-207-retained-flow-and-blend-owner.md) ports retained source x/y coordinates and source gradients into the live flow solver, with original y-up coordinates, source focal scaling, separate binary32 Jacobian operations, strict one-pixel target bounds and native bilinear order. There is no fractional target-gradient lookup in this path. Original probes retain14 row fixtures and34 sampling coordinates; mixed-axis/aligned regressions pass. The independent solve, pose/caller trajectory and lens model remain explicit gaps.

A corrected selector offset also closes the original source-builder→accumulator→normal-collapse call in three small and five large cases. The old checkpoint206 owner-state diagnosis is retracted: selector1 offset is0xd8, and the old probe subtracted an extra0x50. Source storage remains unchanged; the selected canvas receives contributions. The old always-unit-gain claim is also retracted: original s9 updates from a positive median ratio with at least256 samples per eligible vector, clamped to[1,2.5]. Complete calls record2.3836476802825928 and both clamps. The known contrast_matching_levels_ field shares its runtime threshold with feathering; no universal session default is asserted.

Final app integration: PR10, main3d7e665146abfc22d6775b597b4cbfe7e2ca4e4d; tested implementationa27d6ab7894ff834e4360e19527244d414fecd18. One final Rust batch passes315 across17 targets. Public [run39982077784](https://github.com/Persie0/Playground/actions/runs/39982077784) passes both JNI ABIs, APKs,16KB alignment and28 Android emulator tests;9 private evidence files merge through PR11. Unchanged Android JVM/lint checks reuse checkpoint206 evidence. All fresh probes/results, earlier-note corrections, plan and final pins are retained in research/photosphere/checkpoint207. Production YUV/seam-mask integration, preview tracking, optimizer/caller equality, physical image/exposure/timing and exact encoding remain open. No new APK release or1:1 parity claim follows.


## 2026-10-23 — checkpoint208: composed native color and canvas owners

[Checkpoint208](google-camera-photosphere-checkpoint-208-native-pyramid-composition.md) ports complete source-to-canvas accumulation and the RGB→Y/Cb/Cr resize/three-builder join. Coarse levels add unmasked; fine levels use source masks, hit-only sentinels, native byte/i16 f32 weights and saturation. The median estimator checks24 perimeter points of a7x7 square, needs256 samples per vector, and carries a successful gain or retries at a finer signed level. Source data stays immutable and all layout/endpoint/scratch checks finish before canvas writes. The result feeds the existing collapse API. Y retainsN slots; resized Cb/Cr each retainN-1 without subtract128 at the join.

One grouped final Rust run passes320 checks across17 targets. Original arithmetic evidence covers15 whole accumulation/collapse cases and8 color joins (24 builders/65 planes), including clipped/disjoint signed origins, masks0/1/255, sparse/empty sentinels, gain clamps and retry. The color oracle passes exact byte planes between separate original-code VMs. Readback matches123 non-documentation blobs. App [PR12](https://github.com/Persie0/PhotosphereCleanroom/pull/12) merges atccd877ab77597400909574484b443261ac9df977; tested source7305eb978ed34c679112d73a30503d8c4e5ace31. Android/FFI/capture/UI and production renderer call sites are unchanged, so no duplicate Android/Actions run was made; checkpoint207/run39982077784 remains the last Android evidence. The new private composition is not yet selected by the live RGB renderer. Native warped-patch/seam-mask/channel/output wiring, preview tracking, full pose/caller equality, physical image/timing comparisons and encoding remain open. All probes, results, findings and pins are retained in research/photosphere/checkpoint208.

## 2026-10-23 — checkpoint 209: canvas preparation and actual output

[Checkpoint 209](google-camera-photosphere-checkpoint-209-native-canvas-output.md) ports three-channel zero/sentinel allocation with signed origin/phase geometry, world-occupancy normalization with the chroma level offset, deterministic coarsest positive-sample propagation, and actual reduced-chroma Q22 RGB crop export. A private finish helper joins preparation to collapse/output. The JPEG consumer independently rounds final extents down to even and neutralizes chroma only for wholly black 2x2 luma blocks. The proven crop rule is active before compatibility rendering, keeping JPEG dimensions, coverage and GPano geometry consistent. Balanced output retains its existing extent behavior.

One final default-feature Rust batch passes 327 checks across 17 targets. Original evidence covers 23 cases, including three controlled full-color builder/accumulator/preparation/collapse/export chains. JPEG probes capture views with supplied collapsed planes and a no-op modifier/encoder stub; they do not establish codec bytes. All 120 non-Markdown blobs outside docs match the tested checkout. Public [run 40010510000](https://github.com/Persie0/Playground/actions/runs/40010510000) pins implementation 8db5fc8e6fe79fad9eb12e08076a6268dca6af6e and passes both release JNI ABIs, APKs, 16 KB alignment and 28 Android emulator tests; nine private evidence files merge via PR14. App [PR13](https://github.com/Persie0/PhotosphereCleanroom/pull/13) merges at 98d2f25fc6c7444d20c04f6dc9ae4cadd4e68611. Unchanged JVM/lint checks reuse checkpoint 206 evidence. Scripts, fixtures, compact call traces, API limits, the corrected metadata-test setup and final pins are retained in research/photosphere/checkpoint209. The live renderer remains its independent RGB mosaic. Native source mask/warp provenance, world aggregation (next traced bridge 0x323bc4), camera/wrap selection, physical exposure/pixel/speed comparisons and full worker/encoding parity remain open; no new APK release or 1:1 claim follows.

## 2026-10-23 — checkpoint 210: unit-mask pyramids and shared occupancy

[Checkpoint 210](google-camera-photosphere-checkpoint-210-mask-occupancy.md) closes the private base-unit-mask → coefficient masks → Y boundary aggregation → shared normalization/color-output arithmetic join. Mask levels sample base bytes directly on shifted world grids, with zero outside and no averaging/thresholding. Y occupancy translates raw level origins, merges with signed wraparound and stops the entire call after the first invalid canvas record, preserving the accepted prefix. Cb/Cr reuse Y tables at the known normalization offset; a separate generic-selector case confirms local table indexing and is not generalized into the host API.

Eighteen original cases cover eight direct aggregations, five mask-pyramid builders (20 masks), and five complete masked-color compositions. Two compositions start with only a base unit mask; all record cumulative occupancy, pre-finalization coefficient-plane hashes and final RGB. Original hash lookup/insertion executes with supplied capacity; table growth is outside scope. A one-level contrast diagnostic block is bypassed before unchanged arithmetic resumes. Final default-feature Rust validation passes 332 checks across 17 targets; all 123 non-Markdown blobs outside docs match tested source d9ecabd1ba002b697dcd48955fd376380062f6b1. The author reviewed the whole diff. App [PR15](https://github.com/Persie0/PhotosphereCleanroom/pull/15) merges at 5ed46544b2310f27e443a0d5c262e511593a76b5. Private-only unselected helpers change no Android/FFI/live-render call sites, so no fresh Actions or Android run was made; checkpoint 209/run 40010510000 evidence is explicitly reused. The first restored-package archive-mapping failure was resolved by package-cache regeneration; the adjacent proven mask producer then expanded scope before the final batch. All scripts, fixtures, traces, results, rulings and limits are retained in research/photosphere/checkpoint210. Camera/seam-derived warped patches and base unit masks (next 0x323310/0x31fb10), camera/wrap/worker integration and physical image/exposure/speed equality remain open. No new APK release or full 1:1 claim follows.


## 2026-10-23 — checkpoint 211: native patch preparation and controlled source worker

[Checkpoint 211](google-camera-photosphere-checkpoint-211-native-patch-worker.md) ports inclusive patch clipping, borrowed strided unit-mask views, RGB boundary-color extension, signed source/chroma footprints and world-coordinate output crops. Original 0x32114c now executes in one VM with only the concrete FastPixelMapper virtual call supplying declared RGB. Twenty-six fixture cases include seven sources in six whole compositions, comparing 70 built and 70 cumulative canvas-plane hashes, shared occupancy and six final RGB hashes. RGB extension copies whole all-nonzero triplets into mask-zero partial-black holes in row-major/FIFO left/right/up/down order; it is not mask multiplication. The half-origin phase adds a chroma row/column where required.

Final grouped Rust validation passes 335 checks across 17 targets. All 126 non-Markdown blobs outside docs match tested source d93a5033b8b38ac624ae97109700c98d7cf822fd. App [PR16](https://github.com/Persie0/PhotosphereCleanroom/pull/16) merges at 15a976558d359ee62ab584b11191540ecf0da319. The author reviewed the whole diff. Private-only helpers leave selected live rendering, Android/Kotlin and FFI unchanged, so no fresh Actions/Android run was needed; checkpoint 209/run 40010510000 remains explicitly reused evidence. All probes, fixtures, compact traces, descriptor-bit-depth correction, plan and final pins are retained in research/photosphere/checkpoint211. Actual camera projection, production seam/RLE-derived binary unit masks, live YUV selection, physical pixels/exposure/sensors/speed and exact encoding remain open. Native provider +0x28 callbacks 0x33262c/0x334f20 are the next mask-provenance targets. No new APK release or complete 1:1 claim follows.


## 2026-10-23 — checkpoint 212: provider unit masks and aligned bounds

[Checkpoint 212](google-camera-photosphere-checkpoint-212-provider-unit-mask.md) closes the dense/RLE-to-binary unit-mask bridge: both original providers fill nonzero run positions with byte 1, optionally crop to a padded bbox and round local left/top down to even without dilating occupancy. Empty cropped masks return zero 4x4 at source origin; the outer empty-item skip is separate. Provider initialization uses w2 padding and w3 low-bit crop mode; the outer helper enables cropping and passes processor +0x38, whose mapped Multiband implementation returns 1 << (max(N,3)-1). Rectangle/mask outputs pass onward as processor x4/x5.

Twenty-two original provider cases include six complete same-VM provider-to-worker chains, comparing 42 cumulative canvas-plane hashes, occupancy and six final RGB hashes. Rust directly materializes equivalent binary bytes from dense input, avoiding a host RLE round trip. One final grouped Rust batch passes 338 checks across 17 targets; all 128 non-Markdown product blobs match source 467b34fbfa9ffbb4b70264845587caabc927d998. App [PR17](https://github.com/Persie0/PhotosphereCleanroom/pull/17) merges at b60b879a7d6403aec2213a65084f4fb0c520b1f5. The author reviewed the whole diff. All findings, original probes, complete fixtures, compact option/caller traces, plan and exact pins are retained in research/photosphere/checkpoint212. No selected live renderer, Android/Kotlin or FFI call sites change; no fresh Actions/Android run was needed, and checkpoint 209/run 40010510000 evidence is explicitly reused. Actual camera projection, upstream seam labels/bounds, live YUV selection, physical image/exposure/sensor/timing and exact encoding remain open. No new APK or full 1:1 claim follows.


## Checkpoint 213: native live warp arithmetic and renderer handoff

[Checkpoint 213 findings](google-camera-photosphere-checkpoint-213-warp-renderer-handoff.md) retain the camera, direct mapper, FastPixelMapper, blend-driver, seam-bound and renderer-adapter investigations, including corrected state ownership. Original state+0x10 is blender and state+0x18 is DirectPixelMapper; mapper+8 is rosette and +0x10 output camera. Candidate Linear resize arithmetic already matches the merged app, so the stale-worktree draft is corrected without a new camera-model change.

Eight original FastPixelMapper executions record 1,357 sample-coordinate/RGB observations. NativeFast10 now uses the measured binary32 interpolation order and RGB sampler; twelve boundary fixtures differ from the former live binary64/FMA sampler. Seven wrapping-driver cases retain 33 worker calls, eight projected-bound cases and eleven coordinate pairs establish mask geometry/half-tie rounding, and 11 wrapping plus 13 level-distance cases retain mapper contracts. The checked strip/bounds helpers remain private until the real native source-camera/unit-mask adapter is established. Native BlendDistance(10)=512 is proven, but the full output-width rounding caller remains open.

One final grouped Rust run passes 346 checks across 17 targets. All 135 product blobs match tested source 1e2d2e9915e0b00163603a1dc752a3cbe83fc457, including merged app [PR18](https://github.com/Persie0/PhotosphereCleanroom/pull/18) at eb2f92fdbbfaae1d226839b26a03a9f02cb91b58. Public [Playground run 40043157773](https://github.com/Persie0/Playground/actions/runs/40043157773) passes both release JNI builds, APK/instrumentation, 16 KB alignment and 28/28 Android tests; private diagnostics/screenshots merge through app PR19. Author review is recorded; no separate reviewer was used. The local scalar sampler benchmark is 1.82x, with no phone or whole-stitch speed claim. All probes, fixtures, corrections, plan, review, performance trials, source proof and final pins are retained in research/photosphere/checkpoint213. Native camera/YUV selection, upstream seam identity, width-policy caller, physical-device/exposure/sensor/timing, complete UI and exact encoding remain unresolved. No full 1:1 claim follows.


## Checkpoint 214: capture repair, metering readback and native width caller

[Checkpoint 214 findings](google-camera-photosphere-checkpoint-214-capture-repair-width.md) inspect the newly supplied partial-room panorama and retain its hash/measurements without republishing photo bytes. The enclosed near-black ceiling patch is separate from outer uncaptured regions. The flattened JPEG has no EXIF/XMP or source session, so its exact brightness cause remains unverified.

The app now checks aligned source footprints on a bounded two-degree spherical grid and adds stable blue repair targets for compact gaps. Targets remain active in corner guidance, persist through recovery/undo, and are filtered against remaining nearby points. Camera1 now rechecks supported AE/AWB lock readback before every still, reasserts missing locks through a preview frame, and rejects failed parameter writes. These are explicit host safeguards, not a claim that the physical image has been reproduced.

The native output-width caller gap from checkpoint 213 is closed: eight complete original caller cases plus eleven static assertions connect both full and cropped consumers to processor+0x38. Ten levels uses 512, and partial horizontal crops bypass full-wrap alignment. The live pipeline now preserves valid widths accordingly. The exploratory nominal-layout probe also retains the limited 3.5-degree margin case without renumbering saved targets.

App [PR20](https://github.com/Persie0/PhotosphereCleanroom/pull/20) merges at a8293331434263fc12ce80cb34a62ea6bfc28b54, including private diagnostics PR21. All 139 product blobs match tested source 04836bb71f02a901f193cab53323c661a40e5f8b. Final grouped Rust validation passes 351 checks across 17 targets; six local JVM policy tests pass. Public [Playground run 40048442582](https://github.com/Persie0/Playground/actions/runs/40048442582) passes both release JNI ABIs, full JVM tests, lint, APK/instrumentation, 16 KB alignment and 29/29 Android tests. Author review, source/evidence pins, native probes/fixtures, image measurements, host-model experiment and limitations are retained in research/photosphere/checkpoint214. Actual camera/lens and native YUV integration, upstream seam identity, physical exposure/sensor/timing, full UI and encoding equivalence remain open. No full 1:1 claim follows.

## Checkpoint 215 — 2026-10-24

[Source warp, capture-gap interiors and six camera/render investigations](google-camera-photosphere-checkpoint-215-source-warp-coverage.md). App [PR22](https://github.com/Persie0/PhotosphereCleanroom/pull/22) merged as `307a7502956daca977699de12b2467dd7b63d692`; tested source `7de49499b8b3a50a19373c6c0757d48166471e84` remains identical across all 141 product blobs. Final validation: 357 Rust checks / 17 targets, 29 Android instrumentation tests, JVM tests/lint, both release JNI ABIs, APK builds and 16 KiB ELF alignment passed in [Playground run40054108458](https://github.com/Persie0/Playground/actions/runs/40054108458).

Repair selection now handles symmetric/annular uncovered regions through spherical grid clearance. A private bounded ROI-anchored serial warp checks complete original callback/RGB behavior, with 3 new clamp/zero-x cases and 671 sampler calls. Robust overlap longitude values are cached without changing brightness behavior. Six parallel Luna investigations retain source/output-camera constructor and virtual-dispatch probes, 64 controlled projection records / 228 valid scalar comparisons, 14 driver cases / 42 intercepted worker calls, exposure/capture audits, negative results and corrected source/comparison evidence. Imported host math, camera identity, upstream seams, complete bounded native-worker integration and physical-device dark-frame attribution remain explicitly unresolved. [All probes and provenance](../../research/photosphere/checkpoint215/README.md); [research PR25](https://github.com/Persie0/decompile/pull/25).


## Checkpoint 216 — 2026-10-24

[Actual serial warp and native color-worker composition](google-camera-photosphere-checkpoint-216-native-source-worker.md). App [PR24](https://github.com/Persie0/PhotosphereCleanroom/pull/24) merges as `661b28b55b4b48afde61ef07ccd88616150c4dd2`, including private diagnostics PR25. All 143 product blobs match tested source `c36220efb3bb6f522442b0cdab43df3910670d56`; the merged tree equals the verified feature tree. One grouped suite passes 359 Rust checks / 17 targets. [Playground run40095281009](https://github.com/Persie0/Playground/actions/runs/40095281009) passes 29/29 Android tests, JVM tests/lint, both release JNI ABIs, APK/instrumentation builds and 16 KiB ELF alignment.

The private adapter clips and warps sources into zeroed bounded patches, then shares the recovered color-pyramid/mask/occupancy/accumulation worker. The original actual serial mapper and complete worker now run together: nine cases / ten submissions / 552 point callbacks / 1,383 sampler calls / 100 cumulative plane snapshots / 13,890 final RGB bytes. Checkpoint215’s thread-runtime diagnosis is corrected: `(10,4,wrap,0)` requested ten mapping threads; original constructor fields and serial dispatch are proved with one thread and no synchronization replacements. Four separately retained thin-patch explorations complete natively but are not app pixel or allocation-boundary proofs; the checked 4x4 minimum remains narrower than those cases. Camera/session identity, seam provenance, thin wrap-edge support, complete canvas memory integration, live native-YUV selection and physical UI/exposure/timing/encoding parity remain open. Author review only; work was sequential. [All findings and proofs](../../research/photosphere/checkpoint216/README.md); [research PR26](https://github.com/Persie0/decompile/pull/26).


## Checkpoint 217 — 2026-10-24

[Narrow native pyramids, complete serial Blend composition and fresh camera lineage](google-camera-photosphere-checkpoint-217-native-blend-worker.md). App [PR26](https://github.com/Persie0/PhotosphereCleanroom/pull/26) merges as `024a74f8f86f7cee4973e63e84ecb2fa88816cab`, including private diagnostics PR27. All 145 product blobs match tested source `54e9bce6d14234665fc73dd14fae9c82dec4b1e6`; the merged tree equals the verified feature tree. The grouped Rust suite passes 362 distinct checks / 17 targets, with 326 final-format library checks not recounted as new tests. [Playground run40098236024](https://github.com/Persie0/Playground/actions/runs/40098236024) passes both release JNI ABIs, JVM tests/lint, APK builds, 16 KiB alignment and 29/29 Android tests.

The port follows native two-pixel post-warp no-op behavior, three-pixel RGB construction and two-sample predictor/reducer copy axes, and joins the recovered full Blend schedule to the bounded worker. Six narrow workers, ten reducer cases and eleven unsplit full-driver cases (twelve source submissions / 36 actual workers) match 13,056 new final RGB bytes, callback order, occupancy and 180 cumulative source-level plane snapshots. The raw driver corpus additionally retains 360 worker-level snapshots without claiming every one was asserted.

The true session constructor entry is 0x11a204; 0x11a214 was inside its prologue. The fresh native LinearCamera lineage is statically joined through two reconstructing clones into session+0x58. Three native clone-to-initializer handoffs are measured, with the initializer intercepted; complete clone pixels are not proved. The fixed-width BL scanner corrects an initial linear-disassembly failure at embedded data. Existing Rust value-copy semantics are not relabeled as native FOV reconstruction. Whole split-driver output, over-budget strip/global memory integration, actual calibration/later correction state, native-YUV live selection and physical UI/exposure/timing/encoding parity remain open. Work and author review were sequential. [All artifacts](../../research/photosphere/checkpoint217/README.md); [research PR27](https://github.com/Persie0/decompile/pull/27).


## Checkpoint 218 — 2026-10-24

[Complete no-correction camera reconstruction and bounded native overlap](google-camera-photosphere-checkpoint-218-camera-overlap.md). App [PR28](https://github.com/Persie0/PhotosphereCleanroom/pull/28) merges as `052a902ba154e34958c8cf554cf3f414ccd84a87`, including preliminary/final diagnostics PR29/PR30. All 147 product files equal final source `43d17ccddb93a8e6b3f06f49c708df1b34c242ab`; the merged tree equals the verified feature tree. Final grouped validation passes 366 Rust checks / 17 targets and [Playground run40103932978](https://github.com/Persie0/Playground/actions/runs/40103932978) passes both release JNI ABIs, JVM tests/lint, APK builds, 16 KiB alignment and 29 Android tests. Camera-only preliminary validation is retained separately and is not recounted as new checks.

The real native initializer now executes through clones, resizes and point methods: 11 cases, 43 states, 387 camera words, 258 validity results and 806 valid pixel scalars. Imported tanf remains controlled host math; tests inject its 31 recorded outputs. Native reconstruction is explicit and distinct from Rust value copying. Compatibility fixes follow reciprocal multiplication, width identity, zero-height shrink and float-center order; 50 recorded inverse pixel pairs differ from the old divide formula.

A late strip investigation finds nine original 5002x1000 dispatch rectangles rejected by the former cap. The bounded allowance becomes 5,032,768 pixels, preserving native strip boundaries/anchors and covering two overlap columns through height 16,384. RGB is bounded to 15,098,304 bytes and grid payload to 8,052,448 bytes (<8 MiB). This does not newly prove complete large-image split pixels or global memory. Factory/renderer selection, actual device calibration/corrections, seam provenance, native-YUV live integration and physical UI/exposure/timing/encoding parity remain open. Work and author review were sequential. [All evidence](../../research/photosphere/checkpoint218/README.md); [research PR28](https://github.com/Persie0/decompile/pull/28).


### Checkpoint 219 — preview frame capture cadence

Six parallel Luna reviews are retained in [`checkpoint219`](../../research/photosphere/checkpoint219/README.md). Automatic capture decisions move from the 50 ms UI timer to delivered Camera1 preview callbacks; cached UI guidance stays on the timer. Completion restores continuous callbacks after the one-shot metering callback, with generation guards and callback cleanup on release. The two-still/reopen emulator regression and grouped Android validation passed all 30 instrumentation tests, both JNI ABIs, JVM tests, lint and APK checks for source `d5851225e80ca5838e37887f1bf40d1c10900edc` (app PR31). This is not attribution of the reported room gap. Exposure policy remains unchanged pending original JPEG/EXIF evidence. Native camera/correction and seam provenance, live native YUV worker integration, full split/global memory and physical-device equality remain open.

Checkpoint219 app PR31/diagnostics PR32 are merged at `797e0683b1aa404abbbd415245ce0d0b354c5dac`; 148 product files match exact tested source. Original correction-hook predicate and opaque wrapper callsites are retained under `research/photosphere/checkpoint219/native-camera/`. Full parity remains open.

### Checkpoint 220 — native patch-selection corrections

[Checkpoint 220](google-camera-photosphere-checkpoint-220-native-patch-selection.md) corrects the earlier 30-match-cap interpretation: field `+0x128` builds latitude-bin boundaries before matching. The original descriptor loop keeps the previous record minimum, permits eligible singletons, preserves equal-best ties and appends without a per-level output cap or target deduplication. The separate higher-level row cap is 35, and its point scalar uses binary32 `sqrt(original_inlier_count / 35)` without clamping support. Exact operation order, addresses and APK/ELF pins are retained in the [static findings](../../research/photosphere/checkpoint220/native-patch-selection.md). No new native runtime/device validation or app implementation is included; equal-key sorting, exact spatial reduction, camera/lens geometry and full solver parity remain open.

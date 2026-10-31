# Checkpoint 241 — executed original FAST tile scoring, eigenvalue ratio and radius suppression

## Exact original image and runtime boundary

Original Google Camera 8.8.225.510547499.09 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` is executed through processor initialization, six-slot pyramid construction, real native virtual detector `0x39f0d8`, and return to original `0x3a2560` extractor on controlled grayscale pixel data. Original source images and VM-managed allocators/system imports remain synthetic; real JPEG capture/JNI/physical-device output is not asserted.

- [Original native disassembly probe](native_detector_selection_disassembly.py), [public source disassembly #41220065786](https://github.com/Persie0/Playground/actions/runs/41220065786).
- [Actual native FAST tile and score trace](native_detector_region_trace.py), [public original run #41220883918](https://github.com/Persie0/Playground/actions/runs/41220883918).
- [Complete original tile and adaptive-threshold fixtures](native-eight-by-eight-tile-crops.json).
- [Full native candidate score vectors before and after radius suppression](native-radius5-scored-before-after.json).

## Important correction: the constructed matcher uses radius=5

Earlier constructor-only research (checkpoints 17 and 19) stated that the `FastCornerDetector` constructed at `0x39e9ac` initializes its radius at `-1` and that radius NMS would be skipped *unless later configured*. This conditional statement is true for that constructor alone, but **NOT** the actual `PatchPairwiseMatcher`-owned detector after parent initialization. Dynamic execution of original `0x125998` followed by original detector `0x39f0d8` reveals the **actual** config:

| Detector offset | Runtime value | Usage |
| ---: | ---: | --- |
| `+0x0c` | **3000** | Total detector point target |
| `+0x10` | **2** | Maximum accepted larger/smaller gradient eigenvalue ratio |
| `+0x14` | **5** | Final radius-5 suppression |
| `+0x18/+0x19` | **1/1** | Original FAST and score quality paths enabled |

The original `0x39f4d8..0x39f4f0` calls native radius reducer `0x3a5324` with `w0=5`, `w1=width`, `w2=height`, `x3=scored candidate vector`. It is **not** a bypass for this live matcher. This correction must supersede the stale 'radius -1 means skipped in matcher' inference in checkpoints 17, 19 and older progress indexes.

## Original 8×8 overlapping tiles

The original detector constructs 64 source-image views using original native `0x3121bc` (wrapper `0x39f308`) and executes `0x39e9dc` on each. For 96×72 input, 12×9 base tile size and 3px pre-margin / 4px post-margin yield x-starts `0,9,21,33,45,57,69,81` and y-starts `0,6,15,24,33,42,51,60`. Interior crops are 19×16, first corner 16×13, and the last corner 15×12. Each tile uses the existing original FAST threshold table [90,55,20,15] with brightness adaptation and conditional skipping of too-high thresholds. The per-tile target forwarded to `0x39e9dc` is **floor(3000/64)=46**.

A third original run at **103×79**, not divisible by 8, confirms that the original still uses base step floor(width/8)=12 and floor(height/8)=9: last crop starts (81,60) and ends (100,76), omitting the remainder beyond these processed tiles. Do not silently force all remaining pixels into the final tile. Exact native 64 tile rectangles and per-tile threshold attempts for **three** image cases are retained.

## Original 5×5 corner score and quality gate

The original `0x39ed48` scores each detected FAST candidate using 5×5 central differences. For a candidate at (x,y):

```text
gx = pixel(x+1,y) - pixel(x-1,y)
gy = pixel(x,y+1) - pixel(x,y-1)
A = trunc(sum(gx²)/25)
B = trunc(sum(gy²)/25)
C = trunc(sum(gx*gy)/25)
D = u32_wrapping((A-B)² + 4*C²)
lambda_min = trunc((A+B - integer_sqrt_floor(D))/2)
lambda_max = trunc((A+B + integer_sqrt_floor(D))/2)
aux = trunc(lambda_max/lambda_min)  (small/zero min cases use native fallback)
keep iff aux <= 2
```

All sums are over the 5×5 neighborhood and the original 32-bit accumulation/multiplication and integer-sqrt rounding must be preserved. The original uses the auxiliary score ratio through pointer x4, later compared against `detector+0x10=2`; it is **not** a conventional Harris threshold based on FAST minimum margin. The native scorer's signed-negative discriminant branch returns score zero and leaves the caller's initially zeroed auxiliary result.

The checkpoint241 host implementation was independently compared against **all 4,088 original pre-NMS scored records**, including repeated pixels in overlapping tiles, with **exact integer-score equality**. The original 5×5 score is distinct from the old Rust FAST circle min-margin score. A conventional floating-point eigenvalue calculation already disagrees by 1 on a square edge, so the integer root and truncation are essential.

## Exact original staged counts

| Native synthetic input | Raw FAST score-helper calls | Eigenvalue ratio accepted | After overloaded tile reduction | After final radius-5 reduction |
| --- | ---: | ---: | ---: | ---: |
| Square 96×72 | **34** | **24** | **24** | **4** |
| Noise 96×72 | **2083** | **1977** | **1939** | **138** |
| Noise 103×79 | **2275** | **2163** | **2125** | **155** |

For both noise cases **one** tile exceeds its cap: tile index 30 has 47 accepted features and is reduced to 9 using original `0x3a5cb0` with the first permitted search radius **3**. The rest of the tiles remain below the local cap and are not reduced. The final original radius-5 pass produces 4 / 138 / 155 score-XY candidates.

A stable score-descending greedy implementation of squared Euclidean-radius neighbor suppression produces the **same scored candidate multiset** as original NMS for all three cases. Native output ordering on tied scores is potentially unstable: on noise 96×72, the original differs from stable tie-order for two equal-score records. Fixture assertions therefore distinguish **score/coordinate multiset parity** from exact byte/order parity.

## App behavior and remaining limits

The companion cleanroom opt-in GCam profile uses 8×8 original tile rectangles and conditional FAST threshold schedule, native integer corner score and eigenvalue-ratio gate `<=2`, the per-tile 46 cap and conditional radius starting at 3, followed by final radius5. Default/balanced retains its previous feature detector. The fixture-driven Rust test reconstructs exact native intermediate score-XY multisets and final selected score-XY sets for all three controlled images. Original converter output (nine 64-byte descriptors on noise 96×72, zero on square) can be independently checked through the merged checkpoint239–240 byte fixtures.

**Still open:** score tie-ordering on arbitrary inputs, the signed overflow/degenerate-ratio branches beyond the observed sample fixtures, all three detector-level original outputs on real camera photos, source image/JPEG/camera calibration provenance, matching random sampler/refit, seams and device-level panorama pixels. Full 1:1 Photo Sphere parity is not established.

All GitHub Actions executed exclusively in the public `Persie0/Playground` repository using the approved `PRIVATE_REPO_TOKEN || GH_TOKEN || GH_RELEASE_TOKEN` fallback, not in the private repositories.

## Final native-mode Rust integration validation

The opt-in production matcher code in [PhotosphereCleanroom PR #86](https://github.com/Persie0/PhotosphereCleanroom/pull/86) reconstructs all **64 tile rectangles and native threshold attempts** on 96×72 and non-divisible 103×79 originals, **4088/4088 intermediate 5×5 native corner scores** with exactly matching pre-radius-scored candidate multisets, and **297/297 native final scored candidate sets**. For the original checkpoint239 96×72 converted-feature oracle, the corrected **actual production** detector/converter returns **exactly nine features in original order**, matching all native original XY, direction vectors and **576/576 descriptor bytes**; the square image returns exactly zero converted features.

[Public-only complete Rust run #41221247012](https://github.com/Persie0/Playground/actions/runs/41221247012) tested exact app source SHA `55dbcbdc77ad539b9c2025cadaf2636b3b2d9bcd` and passed both targeted native-oracle tests plus **430 complete Rust tests, zero failed, one ignored**. The native original source/crop/configuration comparison ran in [Playground #41220883918](https://github.com/Persie0/Playground/actions/runs/41220883918). This establishes exact synthetic **first-level detector+converter** parity in the tested cases; it is not a claim for real image capture, other levels or final panorama.

## Merge record

The source-verified companion [PhotosphereCleanroom PR #86](https://github.com/Persie0/PhotosphereCleanroom/pull/86) was squash-merged to `main` at **`61ae44bd0d717aa43c7d82f259abee35cda3c5e7`** after [public-only final Rust run #41221247012](https://github.com/Persie0/Playground/actions/runs/41221247012) (exact app source SHA `55dbcbdc77ad539b9c2025cadaf2636b3b2d9bcd`, 430 passed, 0 failed, 1 ignored) and [original 3-case ARM64 #41220883918](https://github.com/Persie0/Playground/actions/runs/41220883918). Only app docs were edited after the tested source SHA. First-level native synthetic keypoint/descriptor parity is now integrated in opt-in GCam mode, not real-device panorama parity.

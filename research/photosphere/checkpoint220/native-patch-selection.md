# Native patch selection: bins, descriptor state and point rows

Date: 2026-10-26.

## Scope and source identity

This is a fresh static inspection of the original Google Camera 8.8.225.510547499.09 ARM64 library. Addresses below are raw ELF virtual addresses; add `0x100000` for the older Ghidra function-name convention. Observations describe the traced factory, feature builder and matcher path, not every matcher instance in the library.

| Input | Exact identity |
| --- | --- |
| APK | `com.google.android.GoogleCamera_8.8.225.510547499.09-66251366_minAPI33.arm64-v8a.nodpi._apkmirror.com.apk` |
| APK SHA-256 | `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` |
| `liblightcycle.so` SHA-256 | `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` |
| Research baseline | decompile `05620fd77300198549a0e732dc139ee28a2ede2f` |
| Compared Rust baseline | PhotosphereCleanroom `3b36845928f7de5fcd21f0b7e8539ba8e7df45d7` |

The local ELF and disassembly were inspected without running the full native matcher. SHA-256 hashes were recomputed. Literal values were read through the ELF load-segment mapping. The examples below are consequences of the recovered control flow, not original-runtime fixture results.

## Correction: 30 latitude bins, not 30 accepted matches

[Checkpoint 19](../../../docs/photosphere/google-camera-photosphere-checkpoint-19-matcher-limits-and-pyramid.md) previously called matcher `+0x128 = 30` a per-level match-output cap. That interpretation is incorrect.

The only direct call to `0x125f04` in the inspected disassembly is at `0x1262d0`, inside feature construction `0x126188`. Its output pointer is the scale-level feature-set record plus `0x18`, which contains the bin-boundary vector consumed by `0x126020` and `0x1260b8`. It runs before descriptor matching.

The multi-level matcher `0x1263f0` instead reserves output capacity from the sum of source feature counts (`0x126490–0x1264a8`) and calls `0x126614` once per level (`0x126544–0x12657c`). The latter scans every feature in each source bin and immediately appends accepted 20-byte records. Its loop increments the source index at `0x1267d0–0x1267dc`; the inline append is `0x1267b4–0x1267cc`, with a separate vector-growth path at `0x126870–0x126950`. There is no 30-match stopping condition and no consumed-target flag or target-deduplication pass in these bodies.

The constructor values in checkpoint 19 also need correction: `0x125a78` loads the eight-byte literal at `0x61b78`, and `0x125a80` stores it at matcher `+0x128`. The literal decodes as the signed 32-bit pair `[30, 3000]`, not `[20, 5]`. The independently traced setup paths write the same final values.

### Exact world-latitude key

The helper embedded at matcher `+0xf0` is initialized with width `4096` at `0x125a28–0x125a60`. The width setter `0x330668` writes half-width `2048` to helper `+0x0c` (`0x33067c–0x330684`), also matcher `+0xfc`. Accessor `0x13b148` reads that integer.

For every base-image feature position, `0x125b28` calls the rosette virtual method `+0xa0` (`0x125bd0–0x125bf0`) to obtain a three-float world ray. [Checkpoint 71](../../../docs/photosphere/google-camera-photosphere-checkpoint-71-rosette-3d-projection-and-rle-format.md) independently identifies that method as selected-camera unprojection followed by the transpose of the indexed orientation matrix (`0x34587c`).

The key arithmetic at `0x125bf4–0x125c3c`, preserving the native operation widths and order, is:

```text
horizontal_f32 = hypotf(world_x_f32, -world_z_f32)
latitude_f32   = atan2f(world_y_f32, horizontal_f32)
angle_f64      = (pi / 2)_f64 - float64(latitude_f32)
fraction_f64   = angle_f64 / pi_f64
coordinate_f64 = fraction_f64 * float64(2048)
key_f32        = float32(coordinate_f64 + (-0.5)_f64)
```

The exact double literals are `pi/2` at `0x61a10` and `pi` at `0x617a8`. This is a vertical spherical coordinate, not a descriptor score. The binary32 `hypotf` and `atan2f` calls precede the double arithmetic; converting an all-double expression only at the end does not reproduce that sequence.

At the compared Rust baseline, `src/types.rs` documents camera `+Y` as image up and the source quaternion as camera-to-world. Therefore `image.pose.transform_vector(feature.ray)` supplies the corresponding public world ray. The latitude expression is insensitive to a global `Z` sign change because `Z` occurs inside `hypot`; normalization is also immaterial in exact arithmetic. These facts justify using the established public frame for this scalar, but do not prove native camera/lens unprojection, binary32 matrix multiplication, libm rounding or capture-pose equality.

### Sort, boundaries and search range

`0x125c78` constructs the index vector `0..feature_count`, sorts it by the associated float key at `0x126c28`, then permutes both the features and the keys into ascending key order. The comparator examines only the key. The implementation has the branching structure of a library unstable sort; equal-key order is not specified by this semantic contract. A stable sort or a different unstable sort can change tie order, which matters to the descriptor state described below.

`0x125f04` writes exactly 30 inclusive bin-boundary indices. Its arithmetic and comparison order are:

```text
step_f32 = float32(2048) / float32(30)
threshold_f32 = step_f32
next_bin = 0
for i in ascending sorted feature indices:
    while key_f32[i] > threshold_f32 and next_bin < 30:
        boundary[next_bin] = i - 1
        next_bin += 1
        threshold_f32 = step_f32 + threshold_f32
fill every remaining boundary with feature_count - 1
```

The repeated threshold additions are separate binary32 operations. An exact-boundary key remains in the earlier bin: a boundary is crossed only for strict `key > threshold`. Empty bins have `start > end`, including a possible first boundary `-1`.

`0x126020` returns the inclusive feature range for bin `i`: start is zero for bin 0, otherwise `boundary[i-1] + 1`; end is `boundary[i]`. It reports whether `start <= end`.

`0x1260b8` expands source bin `i` to target bins `max(i-1, 0)` through `min(i+1, 29)`, then returns the contiguous inclusive target-feature range. `0x126614` traverses source bins ascending, source features ascending inside each bin, and the target range ascending. The geometric pruning in this body is the bin range and transported feature-direction gate. It does not also apply the Rust baseline's independent 20-degree ray-position gate.

## Correction: previous record minimum, not conventional runner-up

The descriptor loop initializes best and runner-up to signed `INT_MAX = 2147483647` (`0x126964`, `0x12696c`; the empty-range path also initializes them at `0x126818–0x126820`). For each direction-compatible target descriptor, `0x126978–0x126984` compares the new integer SSD with best. Three conditional selects update runner-up, best target index and best distance only when the SSD is strictly smaller:

```text
if distance < best:
    runner_up = best
    best_index = current_target_index
    best = distance
```

Greater or equal distances do not update runner-up. Thus runner-up is the previous record minimum in traversal order. It is not generally the second-smallest candidate distance. Equal best distances preserve the first best index and leave runner-up unchanged.

After scanning, `0x126824–0x126848` applies these gates:

```text
reject if best > 140625
reject if runner_up == 0
ratio_f32 = float32(best) / float32(runner_up)
reject if ratio_f32 > float32_from_bits(0x3f23d70b)
```

The maximum is the integer conversion of binary32 `375 * 375`; the ratio literal is exactly `0.64000004529953` as a double representation of the binary32 value. A singleton compatible candidate leaves runner-up at `INT_MAX` and can pass. No compatible candidate leaves best at `INT_MAX` and fails the absolute gate before the ratio is used. The explicit zero-runner-up check exists, although valid nonnegative 64-byte SSDs and strict record-minimum updates cannot create zero runner-up: after a zero best, no smaller SSD can replace it.

The direction test remains the separate binary32 dot threshold `0x3f708fb2` near `0x12699c–0x1269b4`. The descriptor byte loop and SSD accumulation are `0x1269b8–0x126a70`.

### Consequences suitable for regressions

These are state-machine examples, not executed native fixtures. SSD values 100, 121 and 400 can be produced with zero source descriptors and target descriptors containing respectively one byte 10, 11 or 20 and zeros elsewhere.

| Compatible SSDs in traversal order | Final best | Final runner-up | Accepted |
| --- | ---: | ---: | --- |
| none | 2147483647 | 2147483647 | no |
| `[100]` | 100 | 2147483647 | yes |
| `[100, 121]` | 100 | 2147483647 | yes |
| `[121, 100]` | 100 | 121 | no |
| `[400, 100, 121]` | 100 | 400 | yes |
| `[400, 121, 100]` | 100 | 121 | no |
| `[0, 0]` | 0 | 2147483647 | yes, first target |
| `[140625]` | 140625 | 2147483647 | yes |
| `[140626]` | 140626 | 2147483647 | no |

The absolute cutoff can be exercised with bytes `[225, 240, 180, 0, ...]`, whose SSD is 140625; changing one zero byte to 1 makes 140626. The practical regressions concern ordering, singleton acceptance, tie handling and the inclusive cutoff. They should not manufacture an unattainable integer SSD ratio merely to hit a neighboring binary32 ratio bit pattern.

## Separate point-row cap 35 and unclamped support scale

The higher-level matcher configuration has a distinct point-row cap. Factory `0x11c8f4` supplies integer `35` to constructor `0x11d0f0`; `0x11d114` stores it at config `+0`. The factory stores that config pointer at estimator `+0x28` (`0x11c904`). AddImage loads it at `0x11db70` and calls `0x120600` at `0x11db88`. Setter `0x11d558` updates neighboring config fields at `+4..+0x14`, preserving this cap.

The higher-level matcher compares the retained point count with config `+0` at `0x120e38`. At or above the cap it calls spatial reducer `0x1215b4` with the requested count loaded at `0x120e68`. This happens after the raw patch matching and robust-support selection; it is not a 30-match limit inside `0x126614`.

The original robust support count survives this reduction. `0x120e94–0x120eb0` separately converts that count and the point cap to binary32, divides, and takes a binary32 square root. There is no numerator clamp:

```text
point_multiplier_f32 = sqrtf(float32(original_inlier_count) / float32(35))
```

For example, 70 supported matches can be reduced to 35 stored rows carrying approximately `sqrt(2)` each. Counts 17, 35 and 70 are useful regressions for the scalar; the stored-row selection must be checked separately. [Checkpoints 44 and 46](../../../docs/photosphere/google-camera-photosphere-checkpoint-46-point-rows-target-rings-and-runtime-leads.md) already distinguish the cap from the minimum-raw-match option and identify the square-root form; this pass resolves the concrete factory value and establishes that support is not clamped to the row cap.

### Spatial reduction remains open

Static inspection establishes several reducer components without claiming its full selection order:

- `0x121608–0x121794` copies the input unchanged when its length is at most the requested count.
- `0x12164c–0x12165c` derives cell keys by binary32 division of image-A coordinates by a cell-size input, followed by truncation to signed integer.
- `0x121668–0x1216ac` orders map keys lexicographically by the two cell integers.
- `0x1229fc` inserts match records into per-cell heaps ordered by the float SSD at record `+16`; the comparison at `0x122b34–0x122b38` establishes the minimum-score root.
- The caller obtains two values through the selected camera virtual `+0x30`, doubles both, selects the smaller, then divides by 5 (`0x120e40–0x120e84`). Their concrete camera-field meanings remain unresolved in this pass.

The later reducer combines cell traversal, heap extraction, deletion of emptied cells and a final selection phase. Exact cross-cell rounds, equal-score heap order and the concrete camera cell-size inputs need a bounded original-code fixture before porting this as an exact row-selection algorithm. The raw bin matcher and the 35-row reducer are distinct stages.

## Compared production Rust and limits

At PhotosphereCleanroom baseline `3b36845928f7de5fcd21f0b7e8539ba8e7df45d7`, the active `src/alignment.rs` path differs as follows:

| Baseline location | Current behavior | Recovered difference |
| --- | --- | --- |
| `match_pair`, approximately lines 2280–2333 | Spatial grid and 20-degree ray-position gate | Native uses world-latitude bins and their adjacent target range |
| `match_pair`, approximately lines 2316–2357 | Conventional runner-up, singleton rejection and double ratio division | Native uses previous record minimum, accepts eligible singletons and divides in binary32 |
| `match_pair`, approximately lines 2362–2407 | Sorts proposals by SSD, removes repeated B targets and caps each level at 30 | Native appends in traversal order without this cap or deduplication |
| `build_pair_edge`, approximately lines 495–497 | Derives scalar denominator from `30 * level_count` | Traced native configuration supplies separate row cap 35 |
| `recovered_point_residual_scale`, approximately lines 3296–3300 | Clamps support to the denominator before double division/sqrt | Native uses original support and separate binary32 division/sqrt |

These are implementation targets, not claims that every replacement has already been integrated or validated. This research commit changes no app code. Exact native latitude-sort ties, raw camera/lens geometry, libm behavior, spatial row reduction, RANSAC sampling/model fitting and solver behavior remain outside the completed evidence. No physical capture/output equality, whole native registration execution, runtime speed or full 1:1 parity is established here.

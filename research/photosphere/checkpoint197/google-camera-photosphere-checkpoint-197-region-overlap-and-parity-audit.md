# Checkpoint 197: native region overlap, orientation gate, gamma LUT, and parity audit

## Target and scope

The target remains Google Camera 8.8.225.510547499.09, `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. No original binary or user photo is included here. This checkpoint records a fresh static continuation from the packed-coordinate accessor, plus independent Luna reviews of orientation, photometric adjustment, camera-model ownership, app synchronization, and tracker handoffs.

## Per-region overlap setup at `0x323f2c`

The new static probe `native-region-overlap-static.py` pins the ELF hash and asserts 23 selected instructions. Run it with the checkpoint 195 requirements:

```sh
python3 -m pip install -r ../checkpoint195/requirements.txt
python3 native-region-overlap-static.py > native-region-overlap-static.json
```

In `0x323f2c`, the indexed object base is computed as `arg0 + index * 0x88 + 0x50` (`0x323f68–0x323f70`). Two calls to the checkpoint 196 accessor `0x32a474` obtain packed 64-bit coordinate pairs, first from the function's second object and then from the indexed subobject (`0x324004`, `0x324060`). The code combines these pairs with per-index records, stores endpoints after subtracting one (`0x324040`, `0x324048`, `0x324094`, `0x324098`), clips the two regions, then derives dimensions with `end - start + 1` (`0x324164`, `0x324178`). This independently confirms inclusive region edges in the parent blend setup, not only at the final planar interleave routine.

The clipped region is passed to `0x3286e0` twice (`0x32418c`, `0x32419c`) to create views. A signed-halfword path conditionally adds values into an accumulated view and saturates at the signed 16-bit extrema (`0x324260–0x324284`). The later overlap route creates three more views, then has a minimum width of seven and a byte gate at offset three (`0x3247fc–0x324908`). It checks many neighboring signed halfwords against `-32768` (`0x324924–0x324ac8`). These observations are consistent with a validity/weight neighborhood, but their semantic field names and connection to seam labels are still unknown. The script is static-only; it does not instantiate the parent objects or prove output pixels.

The 16-bit and 8-bit borrowed-view constructors are identified at `0x325c40` and `0x3121bc`. Each accepts `(out, owner, x, y, width, height)`, validates the requested extent, and retains the refcounted backing owner. The resulting view stores its base at `+0`, width/height at `+8/+0xc`, and byte row stride at `+0x14`; data begins at `base + y*stride + x*2` for halfwords or `base + y*stride + x` for bytes. In `0x323f2c`, three views over the clipped rectangle are made with independent origins. Width must be at least seven; a byte at horizontal offset three gates the neighborhood scan. Paired rows scan seven signed halfwords and test for `-32768`. Earlier halfword accumulation saturates at `[-32767,32767]`, preserving `-32768` as an out-of-band value.

The outer parent operation `0x32114c` owns three plane states at `this+0x50`, `this+0xd8`, and `this+0x160`, processes selectors 0 through 2, collapses at `0x32169c`, and interleaves at `0x321718`. The traced order includes crop validation (`0x323310`), crop/view setup (`0x31fb10`), plane preparation (`0x3a7d28`), source pyramid (`0x3297ec`), mask preparation (`0x32a6a4`), overlap helper (`0x323bc4` / `0x323f2c`), collapse, and planar interleave. Interleave checks matching dimensions and writes the planes in order for each output pixel. Both normal collapse (`0x32b348`) and alternate collapse (`0x32cb18`) consume 16-bit views; neither tests `-32768` or reads the byte view. The alternate path runs two horizontal edge passes per descending level via `0x32cc34`, averaging signed neighbors with rounded division by three and clamping to `[-32767,32767]`. The `0x3248xx` sentinel plane has not been joined to the collapse input, so the sentinel's consumer and semantic role remain unproven; no complete blender port is justified yet.

## Orientation gate: exact native entry and boundaries

The native `DeviceOrientationStatus` JNI wrapper is at `0x0efd80`; `ProcessFrame` is at `0x0eeef4`. Both call `CaptureSessionBuilderImpl` virtual slot `+0x78`, whose vtable implementation is `0x10fc60` (builder vtable `0x3fd478`, relocation at `0x3fd4f0`). The builder computes pitch with `asinf(-raw_pose[5])` and applies the strict `abs(pitch) > 40°` early return before normalization. Only after that gate does it copy the nine f32 values and call in-place helper `0x1107d4`; roll is derived from the normalized matrix. Checkpoint 199 documents the recovered helper transform and runtime fixtures. Its external math calls used host hooks, so exact Android Bionic f32 rounding remains unverified. The pitch exemption is strict: `abs(pitch) > 40°` returns status zero; exactly 40° continues to roll checks.

After roll normalization, strict rejected intervals are:

| Status | Rejected roll intervals |
|---|---|
| `-1` | `(20°, 90°)` and `(200°, 270°)` |
| `+1` | `(90°, 160°)` and `(270°, 340°)` |

Every interval endpoint is accepted. This refines the older shorthand that grouped adjacent intervals as `(20°,160°)` and `(200°,340°)`; that shorthand omitted the status split at 90°/270° and the strict boundaries.

An optional +90° correction has two selection paths. If builder virtual slot `+0x50` returns nonzero, byte `this+8` selects it. If that virtual returns zero, the correction is selected when `abs(pose[0]) > abs(pose[1])`. Both paths normalize negative roll by adding 360° first; the corrected value wraps when greater than 360°. The current Rust scalar classifier matches the strict status sectors when supplied equivalent scalar inputs, but does not model matrix normalization, f32 extraction, or both branch inputs. These are static disassembly results; no runtime pose fixture has exercised `0x10fc60` yet. The clean-room app's stricter planned-roll coverage veto is intentional and should not be replaced by this gate without a separate parity policy and coverage regression.

## Photometric adjustment: exponent LUT is confirmed

The factory calls `0x341dc0` when its adjustment flag is enabled. That wrapper passes the thumbnail input to `0x340994`, with exponent bounds/default values 1.0 and 1.75 and a minimum-pair threshold of five. The solve clamps each returned per-image scalar to `[1/1.75, 1.75]`.

Vtable type information identifies the consumer as `GammaAdjuster`. Its method `0x39a77c` builds a 256-entry table using `trunc(pow(i / 255, gamma) * 255)` for byte input `i`. The returned per-image gamma objects flow into `ImageAdjuster` construction and initialization (`0x31ccc8–0x31cce8`, `0x3334c4–0x3334ec`). In the source-adjustment loop, accessor slot `+0x58` resolves an image descriptor and vector slot `+0x20` dispatches to the indexed gamma object (`0x33366c–0x33368c`); `0x39a3a0` then applies the initialized 3-byte LUT in place using the descriptor's data, dimensions, and row stride. The adjusted view is passed to the downstream per-image callback at `0x33375c`; that callback's exact warp/blend role is still unresolved. The app port preserves solver exponents as `f64` through seam construction and final rendering, narrowing to `f32` only in the public report. This fixes a verified one-byte error: for gamma `1.5607661686893803`, LUT entry 159 is 122 using double precision but was 121 after the former `f32` narrowing. This confirms the values are gamma exponents, not multiplicative exposure gains. It does not establish GCam's sensor-level AE/AWB lock policy.

The supplemental `gamma_lut_unicorn_probe.py` executes the original AArch64 table builder under bounded Unicorn emulation for five input exponents and checks all 256 entries against the formula (zero mismatches for each table). The fixture JSON stores full LUTs, hashes, selected entries, and the host-app `f32` mismatch counts. The emulation hooks `pow` to host Python `math.pow`, not Android Bionic libm, and uses a zero-row descriptor; dynamic evidence therefore validates table generation, while the static `0x39a3a0` trace establishes the pixel application path.

The existing app photometric path's overlap gain solve is a different mechanism. Do not treat it as this exponent solver or apply a gamma table at an assumed pipeline stage. Continue through `0x3405c8` and the downstream `ImageAdjuster` object to the final source pixel read/write before changing production rendering.

## Camera-model lineage and visible gap limits

The mode-2 `DirectPixelMapper` dispatches projection by source index through `StandardRosette`'s camera vector. The finalizer constructs the output preview rosette from a single camera prototype configured using source 0, then clones that prototype for each image count item. Per-image camera clones from alignment are stored earlier but are not used to populate this output rosette. This establishes a uniform-prototype model for this native path, but not that it caused the recovered panorama's gaps: the photo lacks source poses, dimensions, calibration, and build metadata, and the mapper's separate output camera subtype/FOV relationship remains open.

Coverage tests already documented in checkpoints 186–187 are bounded: the v2 policy rejects one reproduced pre-policy three-source gap and found no sampled gap in 896 tested accepted pose sets. This is not a continuous proof or a diagnosis of the user's photo. A future comparison needs source-index camera metadata and a captured stock-GCam input/output pair.

## App port and branch status

The inclusive ROI rule from this parent path agrees with the already merged checked interleave helper from checkpoint 195. That helper remains isolated from the production RGB renderer; no new production blend code was changed from this static checkpoint because the native view, sentinel, and per-index object semantics are not fully identified.

The requested app-side preview layout stability, corner next-target guidance, measured seam-stage notification progress, and terminal gallery-notification cleanup are present on `PhotosphereCleanroom` `main` at `ae3a6495f6cdb1a318a3405eed94a1cbbd7fc91a`. PR #1 (merged as `5215c45f7f9b207b74de9bea6eaf8863d3b612ba`) carries the guidance/orientation/progress/performance changes; PR #2 carries the checked interleave port. Sampled app source blobs match on current `main` and the feature branch. The local `engine` worktree has no remote, but its orientation-filter code blob matches main; no completed app feature branch was found missing from the remote main tree.

This continuation adds only the verified double-precision gamma correction to the engine; it does not alter the sensor AE/AWB policy or capture-pose timing. The change was merged to `PhotosphereCleanroom` main in PR #3 as commit `705cc91177e373f8cfbda3459a8d3b42a30f4a28`. The app currently keeps the pose sampled in the still callback for both image registration and persisted orientation. The recovered Java flow instead calls native `AddImage(pose)` before requesting the still, then obtains another sensor matrix in the JPEG callback and writes that callback-time matrix to `orientations.txt`. These are distinct snapshots. Which snapshot reaches the final renderer is not proven, so changing the app's pose handoff could create orientation/metadata disagreement and is deferred until the downstream native consumer is resolved.

The existing app seam progress counts source passes, not measured work or ETA. The gallery service terminates its foreground progress notification after successful publication and retains a separate result notification. Transient top text reserves two lines. These UI/service fixes are merged and have packaged flow tests; they do not establish stock-camera image or runtime performance equality.

## Next targets and limits

Remaining native targets are the producer/consumer lineage for the `0x3248xx` sentinel plane and the callback following `0x33375c`; these decide whether overlap validity reaches the final blender and exactly where photometric correction precedes warping. For capture parity, continue resolving which pre-still or callback-time pose is consumed downstream and whether the tracker validity byte gates any Java-visible pose. Test raw 3×3 f32 normalization and correction-branch boundaries before changing Android orientation behavior.

No full parent object execution, stock-device image comparison, source-camera calibration set, or real-device timing comparison was completed here. GCam 1:1 parity remains unverified.

## Checkpoint 197 continuation artifacts

- `native-region-overlap-static.py` and `native-region-overlap-static.json`: hash-pinned static assertions for overlap clipping and sentinel neighborhood.
- `gamma_lut_unicorn_probe.py` and `gamma-lut-unicorn-fixtures.json`: bounded original-instruction LUT execution, complete fixtures, and precision comparison.
- `checkpoint189/native-collapse.md` and `checkpoint189/native_collapse_corpus.py`: collapse-mode notes and synthetic comparison evidence.

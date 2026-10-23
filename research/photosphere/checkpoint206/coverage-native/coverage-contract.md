# Checkpoint 206 — coverage raster contract vs current renderer

## Native sample and mask contract

The pinned `decompile189/research/native/liblightcycle.so` is AArch64 and stripped. Raw disassembly was generated reproducibly with Capstone 5 from `/tmp/gcam206-python`; see `native-disasm.txt`.

- The mapper used by projected coverage is the same source adapter chain established in the consolidated implementation report: panorama pixel -> equirectangular camera unprojection -> indexed rosette rotation -> source-camera projection.
- `FUN_004364fc` (raw `0x3364fc`) obtains source dimensions from the mapper and calls the coverage probes in `FUN_00436a40` (`0x336a40`) and `FUN_004371a8` (`0x3371a8`).
- These raster probes use pixel-center coordinates. ARM64 `fadd ... #0.5` occurs before converting mapped coordinates to destination integer indices. Conversion is `FCVTZS` (truncate toward zero), after range checking. This is not nearest-integer rounding.
- Horizontal panorama wrapping is sequential: if `x + 0.5 < left`, add panorama width; otherwise, if `x + 0.5 >= right + 1`, subtract panorama width. Vertical coordinates are not wrapped.
- The checked rectangle is half-open in pixel-center terms: bounds `[left, right+1)` and `[top, bottom+1)`. Coverage is written only when the corresponding existing destination byte is zero; the written temporary mask byte is `100` (raw `0x64`). The RLE coverage format stores occupancy, so this temporary magnitude is not a final blend weight.
- `FUN_00437ab8` (`0x337ab8`) clips its computed bounds to image dimensions, rounds the left/top to even coordinates by decrementing odd minima, and keeps right/bottom even by decrementing an odd maximum. This is ROI alignment/padding behavior, distinct from a pixel-center coordinate shift.

## Comparison against current app (`engine189` at restored main32d4b)

The current renderer already evaluates the output projection at integer pixel indices with `x + 0.5` and `y + 0.5` in `ExactSourceMapper::map_output_pixel` (`src/stitch.rs`). Its color sampler uses inclusive source bounds and repeats the right/bottom neighbor, consistent with the native RGB bilinear sampler recorded in the decompilation report. `NativeWarpGrid` uses a 10-pixel grid, bilinear coordinate interpolation for fully valid cells, exact per-pixel fallback for mixed-validity cells, and zero output for cells with no valid corner; these match the recovered native fast-pixel-mapper contract.

I found no proven pixel-center, fast-grid, or color-sampler mismatch in the restored app. I did find the separate physical-crop ROI alignment difference documented below; this does not establish a mismatch in per-pixel source validity. The user's panorama files are unavailable, so these static parity findings cannot establish that their black gaps are resolved.

## Reproduction

`native-disasm.txt` is produced by disassembling the address ranges in `/tmp/disasm206.py` against `decompile189/research/native/liblightcycle.so`. Raw `0x336xxx` corresponds to Ghidra `FUN_00436xxx`; raw `0x337xxx` corresponds to Ghidra `FUN_00437xxx`.

## ROI owner and app comparison

Xref scan of the pinned ELF finds `FUN_00437ab8` callers at raw `0x33200c`, `0x333564`, and `0x334220`. At each call, the result rectangle is passed immediately to `FUN_00437e68` as its `x1` input. `FUN_00437e68` iterates source indices and calls `FUN_004364fc` to produce each source RLE coverage mask. Therefore even-coordinate alignment is a per-source projected-mask ROI contract, not the final output crop contract.

The app `engine189/src/seam.rs::project_source` evaluates validity over the seam/reference grid rather than applying this per-source ROI optimization. `crop_geometry_from_coverage` computes the final export envelope and is a separate stage; comparing its unaligned bounds to `FUN_00437ab8` was an incorrect ownership match and is explicitly retracted. I found no evidence that the native per-source ROI alignment changes pixel validity inside the app's full-grid coverage computation. A production correction should wait for identifying a same-stage app consumer that can benefit from ROI parity.

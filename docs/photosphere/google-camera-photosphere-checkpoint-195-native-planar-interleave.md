# Checkpoint 195: native planar interleave and inclusive crop bounds

## Evidence and reproducibility

Target binary: Google Camera 8.8.225.510547499.09, `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The checkpoint contains two independent probes:

- `yuv-blender-parent-join.py` checks 34 selected ARM64 instructions and the native vtable relocations using Capstone and pyelftools.
- `yuv-planar-interleave-probe.py` executes the original AArch64 routine at `0x321718` in Unicorn. It checks the exact output bytes and return address for six synthetic buffer layouts.

Run them with Python 3 and the pinned packages in `requirements.txt`:

```sh
python3 -m pip install -r requirements.txt
python3 yuv-blender-parent-join.py > yuv-blender-parent-join-static.json
python3 yuv-planar-interleave-probe.py > yuv-planar-interleave-native-fixtures.json
```

No original library binary is included in the source archive. The probe expects the binary at `../../native/liblightcycle.so` relative to this checkpoint directory and rejects a different SHA-256 before execution. The JSON fixture records the oracle outputs and all six cases returned to the sentinel PC with byte-for-byte reference agreement.

## Native call path

The `YUVMonolithicMultibandBlender` vtable address point is `0x40cff8`. Relocations identify `Blend` at slot `+0x20` (`0x320058`), the per-region parent operation at `+0x50` (`0x32114c`), collapse at `+0x58` (`0x32169c`), and planar interleave at `+0x60` (`0x321718`). The blend method invokes the `+0x50` method indirectly. The parent path reaches geometry/crop setup, plane preparation, source-pyramid and mask work, weighted/additive accumulation, collapse, and finally the three-byte interleave operation.

The dynamic probe is limited to `0x321718`; it does not execute the parent object lifecycle or a complete photo panorama. It establishes the interleave contract directly from the original native routine:

- Each wrapped plane descriptor supplies a data pointer, width, height, and byte row stride. The three source planes must have equal dimensions; native mismatch branches go to its diagnostic path.
- The rectangle uses **inclusive** left, top, right, and bottom coordinates. Its output width is `right - left + 1`; its output height is `bottom - top + 1`.
- For each pixel, one byte is copied from each source plane in argument order to consecutive destination bytes.
- The destination row stride is honored in bytes. Bytes in row padding and outside the selected ROI remain untouched.
- Reversed horizontal or vertical bounds produce no writes in the tested cases.
- The routine does not bounds-check a nonempty rectangle against the source dimensions or destination allocation. Callers must supply valid buffers and in-range coordinates.

The inclusive right/bottom behavior was first exposed by a canary mismatch in the probe's initial half-open expectation. Disassembly confirms the cause: the inner loop stores before testing the current x against the supplied right coordinate, and the outer loop processes the supplied bottom row before exiting. The corrected six-case probe then matched every byte.

## Executed cases

All dimensions are pixels. Source row strides are bytes. Region coordinates are inclusive.

| Case | Source size | Region | Output | Source strides | Destination stride | Bytes matched |
|---|---:|---:|---:|---:|---:|---|
| Offset crop | 5 × 4 | (1,1)–(3,2) | 3 × 2 | 7 / 8 / 9 | 11 | Yes |
| Full plane | 3 × 2 | (0,0)–(2,1) | 3 × 2 | 5 / 6 / 7 | 12 | Yes |
| Single pixel | 4 × 3 | (2,1)–(2,1) | 1 × 1 | 6 / 7 / 8 | 5 | Yes |
| Odd crop | 7 × 5 | (1,0)–(5,4) | 5 × 5 | 8 / 10 / 11 | 17 | Yes |
| Empty width | 4 × 3 | (3,0)–(2,2) | empty × 3 | 5 / 6 / 7 | 7 | Yes, no writes |
| Empty height | 4 × 3 | (1,3)–(2,2) | 2 × empty | 5 / 6 / 7 | 9 | Yes, no writes |

The odd crop covers left/right edges and all rows with distinct source row paddings. Destination buffers use `0xa5` canaries, so the fixture checks interleaving, row pitch, and untouched bytes together.

## App port and parity limits

The app's production renderer currently assembles RGB pixels; the native routine only interleaves three already-prepared byte planes. The checked helper was merged to [PhotosphereCleanroom main](https://github.com/Persie0/PhotosphereCleanroom/commit/ae3a6495f6cdb1a318a3405eed94a1cbbd7fc91a) in PR #2. The exact source branch commit `b8ab8233c6d48163afdbf12818e914b28692de26` passed [public Playground run 39878611413](https://github.com/Persie0/Playground/actions/runs/39878611413): 303/297/303 Rust tests across 17 suites per mode, 58 JVM tests, 25 emulator tests, lint, both release JNI builds, APK packaging, and 16 KB alignment for both ABIs. The two-source packaged camera flow also passed capture, process-death recovery, undo/recapture, measured stitch/seam progress, notification cleanup, gallery publication, and unchanged source hashes. Full same-run logs and evidence were retained privately with the app repository.

This validation establishes a safe isolated helper and no regression in the packaged app flow. The helper is not called by the production RGB renderer and cannot fix seam gaps by itself. It does not justify switching production rendering to YUV or inserting a color conversion. The helper validates all source/destination layouts and bounds before writing, stricter than the native routine's unchecked accesses. No APK release or original-device photo comparison followed from this port.

Checkpoint 196 supersedes the recovered checkpoint 193–194 note's prior label of `0x32a474` as a “normalizer node ABI”: it is an indexed packed-value accessor, not a pixel-normalization kernel. The downstream normalization operation remains unresolved.

The native YCbCr-to-RGB transform, full parent lifecycle at `0x32114c`, seam selection, final panorama bytes, capture-point placement, real-device performance, and 1:1 image equality remain open. The inclusive ROI rule is one component of source coverage; it does not alone prove or repair every panorama gap.

# Native patch and complete source-worker findings

Original ARM64 ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Addresses below are raw ELF addresses. This continues checkpoint 210's base-unit-mask/occupancy chain and retains earlier findings rather than replacing them.

## Clipping and the mapper handoff

`0x323310` requires the unit-mask width/height to match the inclusive source rectangle. It intersects that rectangle with parent bounds at `+0x1c`. Disjoint bounds clear the output rectangle to four zeros and return false without invoking a mapper. An intersection with either dimension below two also returns false after a nonfatal diagnostic. The clipped rectangle is retained in that thin case. Supported intersections allocate RGB8 with three channels, clear its active bytes, then call the mapper.

Factory `0x33e930` allocates a 0x48-byte object, stores its input callback context at `+0x8`, and installs vptr `0x40da08`. Relative relocations resolve its first slots as follows:

| Vptr slot | Target | Role |
| --- | --- | --- |
| +0x00 | 0x33e970 | destructor |
| +0x08 | 0x33e9e0 | deleting destructor |
| +0x10 | 0x33ea50 | concrete FastPixelMapper warp |

The virtual warp receives step 10, the source index, the clipped inclusive rectangle, a pointer to zero output offsets, the original source RGB handle, parent `+0x200`, and the allocated output wrapper. Static `0x33ea50` confirms `+0x200` is the thread count: values at most one take its serial row-worker path; larger values create the thread pool. Its stored `+0x8` callback maps each coordinate via virtual `+0x10`. The image handle is consumed by the row worker as a source RGB image; this does not establish the original JPEG/camera object's complete producer ancestry.

Six original clipping/handoff fixtures replace only `0x33ea50` with a declared mapper that first checks zeroed output, captures every argument and fills known RGB bytes. They prove contained, all-sides clipped, negative-origin, disjoint, single-column and single-row behavior. They do not execute real camera mapping or threads.

## Unit-mask views and RGB boundary extension

`0x325770` wraps the supplied 8-bit descriptor; it checks sample bit depth 8. `0x3121bc` then makes a byte-mask view at clipped minus source left/top, preserving stride and borrowing the original data. `0x31fb10`, used immediately by `0x32114c`, produces the same mask crop through its X8 indirect-result wrapper. Four direct cases include signed coordinates, full crops and a single pixel; original masks are unchanged.

**Correction to the initial investigation hypothesis:** `0x3252b0` does not multiply or clear RGB by the unit mask. It extends color into selected mask-zero holes before conversion. Seeds have all three RGB channels nonzero and touch a neighbor whose mask is zero and whose RGB contains at least one zero channel. Seed discovery is row-major. Each breadth-first wave visits left, right, up, down. Helper `0x325808` copies the entire predecessor RGB triplet only into a mask-zero, at-least-one-zero target. Nonzero masks protect partial-black pixels; all-three-nonzero pixels remain unchanged even outside the mask. There is no averaging, per-channel fill or mask mutation. Ten direct cases cover competing fronts, channel-zero seeds/targets, protected/nonbinary masks, 1-pixel axes and independent padded strides.

The first controlled handoff probe failed in diagnostic plumbing because the inherited synthetic byte descriptor omitted its bit-depth field at +0x18. Supplying bit depth 8 makes the original descriptor assertion pass. No image arithmetic or fatal check was bypassed to obtain the fixtures. The separate thin-ROI nonfatal logging block is explicitly bypassed from `0x323560` to `0x323548` before original status predicates execute.

## Complete source worker and signed chroma geometry

The new VM resolves defined GLOB_DAT/JUMP_SLOT symbols as well as the existing relative relocations. This supplies original local vtables for destructor dispatch. The storage constructor now retains channel count, bit depth and bytes per sample, including future float32 images; allocation/free/copy remain harness services. Native source-mask, table insertion, image arithmetic and control flow execute unchanged. The one-level-contrast diagnostic skip from checkpoint 210 is retained and declared.

The complete original `0x32114c` now executes with only its mapper virtual call replaced by declared RGB. It performs `0x323310`, `0x31fb10`, original RGB extension/conversion, chroma resize, builders, mask production/application, Y occupancy aggregation, all-channel accumulation and cleanup. The worker's actual clipped left/top become the Y origin. Both must be even in the supported owned-builder domain.

Let `half=(trunc(ox/2),trunc(oy/2))`, `phase=(half.x&1,half.y&1)`. The original chroma footprint is `(floor(W/2)+1+phase.x, floor(H/2)+1+phase.y)`, with origin `half&~1`. Y has N slots and each chroma owner N-1. This corrects applying the old zero-origin color join to a translated patch without accounting for phase-dependent chroma extents.

Six worker cases contain seven sources / 21 built owners / 70 built coefficient-plane hashes. They also retain 70 cumulative canvas-plane hashes (8,505 samples), occupancy after each source and six final RGB hashes after original normalization, coarse fill, collapse and RGB export. Cases cover zero/phased source origins, clipping, two-source overlap, negative canvas bounds and a phased canvas with odd-offset crop. Each input unit mask is checked unchanged. `0x329064` subtracts the full canvas origin from crop bounds and indexes both Y and nearest half-chroma using the resulting local coordinates. Source/chroma origins are not separately subtracted inside its pixel loop.

## Port and reproduction

The independent Rust port adds `native_patch::{clip_source_patch,crop_unit_mask,extend_rgb_into_mask_holes}`, `build_color_pyramids_with_origin`, and `accumulate_warped_color_patch`. The existing finalizer now supports matching signed-origin canvases and world-coordinate crops. The RGB join consumes owners and buffers, so a later error cannot return partial caller-owned color/occupancy state. A fallibly reserved linear index queue is allocated before standalone RGB writes; native uses alternating frontier vectors, so allocation/memory parity is not asserted.

Run from the decompile checkout with Unicorn 2.1.4, Capstone 5.0.9 and pyelftools 0.33 on PYTHONPATH:

```bash
python research/photosphere/checkpoint211/native_patch_probe.py
python research/photosphere/checkpoint211/native_worker_probe.py
python research/photosphere/checkpoint211/native_patch_trace.py
```

Fixtures, compact traces, the plan and final provenance are retained beside this file. Research originals stay in decompile; independent implementation and compact fixtures stay in PhotosphereCleanroom. No original binary or function dumps are republished.

## Remaining limits / next targets

These fixtures deliberately control warped RGB and binary unit masks. Native concrete camera mapper creation/model selection and the seam/RLE-to-binary unit-mask producer remain unjoined. Checkpoint 187 identifies provider +0x28 (`0x33262c` GlobalVoronoi / `0x334f20` FullProjection); tracing their RunLengthImage fill value and processor handoff is the next mask-provenance target. The separately recovered graphcut mask value 100 must not be assumed to be the unit mask's value 1 without this join.

Checked host APIs keep positive top-down strides, the existing minimum color dimensions/depth, signed even source origins, binary coefficient masks and representable-i32 owner endpoints. Wrapping/overflowing native geometry, hash-table growth, actual multithreading, allocation failures, camera JPEG decode, exact encoding, live YUV renderer selection, physical exposure/seam/sensor/pixel/speed comparisons and complete UI parity are not proven. No fresh Android/Actions run or APK release follows from this private helper port; checkpoint 209's Android evidence is reused explicitly.

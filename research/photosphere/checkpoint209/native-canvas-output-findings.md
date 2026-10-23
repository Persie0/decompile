# Checkpoint 209: native canvas preparation and actual output consumers

Target: Google Camera 8.8.225.510547499.09 / ARM64 liblightcycle.so SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Dispatch correction and geometry

The multiband blender's relocated vtable at `0x40cff8` selects `0x3208c0` for RGB output (+0x28) and `0x320998` for JPEG (+0x30). Both call `0x328ec0` to prepare/collapse the three canvases. The ordinary RGB consumer is `0x329064`; the previously ported equal-size interleave at `0x321718` is a separate +0x60 callback and does not describe this reduced-chroma RGB export.

Canvas records are at parent +0x50 / +0xd8 / +0x160, each 0x88 bytes. N is at +0xc and shared contrast depth at +0x10. Inclusive canvas bounds are +0x1c and requested inclusive crop is +0x3c. Init `0x31fcf0` requires even left/top; this investigation does not infer how the camera/renderer chooses those bounds.

`0x320e0c` creates Y with N slots and Cb/Cr with N-1. Chroma half-origin is signed division by two toward zero, then aligned to even by subtracting its low bit. Chroma width/height are floor(luma extent/2)+1+that phase bit. The allocated signed pyramid dimensions then follow the existing origin/phase recurrence. `0x32cd58` zeros active samples. `0x322ffc` marks the byte base 0x80 and signed slots below the contrast depth i16::MIN; coarser planes stay zero. Depth zero leaves all slots zero.

The host initializer shares the existing builder/collapse geometry domain, rejecting tiny/deep shapes that the native allocator alone may create. The three-channel initializer supports signed even origins; the composed finish helper currently requires zero-origin canvases. These are explicit slice-API limits.

## Occupancy normalization and coarse fill

`0x322208` clears fine-level empty sentinels to zero, then processes aggregated world-coordinate occupancy records. Parent +0x1e8 points to a vector of 0x28-byte hash-table objects. Live slots refer to 12-byte signed (x,y,S) records. Virtual +0x70 is `0x321c74`, which returns 0 for Y and 1 for both chroma channels; these offsets select the corresponding shared table levels.

Records outside a plane's raw origin/extent are ignored. S=9 leaves the value unchanged. Other records compute signed `coefficient*9/S`, truncate toward zero, and clamp to [-127,127] or [-32767,32767]. AArch64 SDIV with S=0 yields zero, preserved by the bounded host contract. Native valid mask occupancy is positive; negative/zero synthetic fixtures exercise instruction behavior, not a claim about real mask producers. Leading phase margins are included when records name them.

`0x32278c` propagates positive coarsest signed samples into nonpositive cells. Initial boundary seeds are discovered in row-major order; each must have a nonpositive four-neighbor. FIFO propagation visits left, right, up, down, with ties resolved by that seed/frontier order. An entirely nonpositive plane remains unchanged. Host code reserves one worst-case active-area queue before writes and preserves padding.

## Final RGB and JPEG paths

`0x329064` exports inclusive requested crops from a full-resolution collapsed Y plane plus reduced Cb/Cr. Input coordinates are relative to canvas left/top; chroma uses floor(relative_x/2), floor(relative_y/2), without bilinear upscaling. The scalar inverse uses Q22 constants 5880414, -1443427, -2995319 and 7432307 with the already verified W-register arithmetic/saturation. Different input row strides, odd crop offsets and nonzero canvas bounds are covered by original calls. The host byte-plane crop API uses coordinates relative to its luma origin and preserves destination padding.

JPEG `0x320998` retains the crop origin and independently rounds width and height down to even. Its chroma views use half those extents and truncated relative offsets. After an image-modifier callback, each all-zero 2x2 luma block sets its Cb/Cr sample to 128, then `0x347d74` receives the Y/Cb/Cr views and quality. One nonzero luma sample prevents neutralization. Zero-size native encoder edges are rejected by the host API.

The actual JPEG consumer is new evidence for final crop sizing. Earlier per-source even-ROI findings remain per-source; they did not by themselves establish this final-output rule. Compatibility mode now applies this newly proven rule before rendering so JPEG size, covered-pixel counts, GPano crop dimensions and valid-interior bounds agree. It retains left/top and virtual sphere dimensions. Balanced mode retains its existing odd extents.

## Original-code fixture scope

`native_canvas_output_fixtures.py` reuses the checkpoint188 hash-checked storage-only VM, setting descriptor channels to one and using width*channels*sample_bytes for RGB allocation. These correct scaffolding metadata, not native image arithmetic. It applies AArch64 relative relocations for virtual dispatch, supplies bounded allocator/memory functions and bypasses known collapse cleanup. Allocation memory starts 0xa7 so native zero/sentinel writes are observable.

The corpus has 23 cases: four three-channel allocations, three full three-channel normalizations, six padded coarse-fill layouts, four RGB exports, three JPEG view handoffs, and three composed RGB→YUV/chroma→source builders→canvas accumulation→normalization/fill→normal collapse→RGB cases. The source converter/chroma handoff reuses checkpoint208's exact-plane, separate-VM probe. Full masks and empty occupancy tables are controlled inputs for the composed cases; they establish the arithmetic join rather than real seam masks.

JPEG handoff cases bypass `0x328ec0` with supplied already-collapsed planes, use a no-op modifier callback, and capture at the encoder entry. They prove view geometry/black-block processing and returned extents, not actual JPEG bytes, camera callbacks or a full native render job. Input RGB-export planes and row padding remain intact. Compact call/virtual evidence is in `native-canvas-output-trace.json`; full native binaries/disassembly are not republished.

## Remaining joins

The source worker `0x32114c` provides a concrete next bridge: after the Y builder it calls `0x32a4fc` to prepare masks, `0x32a6a4` to apply masks/retain boundary records, **`0x323bc4`** to aggregate those records into parent occupancy, then `0x323f2c` to accumulate Y. Cb/Cr each reuse the mask vector after its leading Y mask is removed, apply `0x32a6a4`, and accumulate without repeating `0x323bc4`. This explains the shared Y table and one-level chroma offset at normalization.

Static inspection of `0x323bc4` shows source +0x70 per-level 12-byte boundary records, source/destination origin access through `0x32a408`, destination extent through `0x32a474`, world-coordinate formation, hash lookup/insertion (`0x32826c`) and signed occupancy addition. Native bounds failure appears to return from the whole operation rather than simply skip one point. The general channel path calculates an offset for its depth assertion but the inspected table address is based directly on the local level; the observed source worker only calls it for Y. Do not generalize its use to Cb/Cr or replace the native bounds control until bounded original aggregation fixtures establish those details. This bridge is documented for the next port, not included in the verified host implementation here.

Virtual +0x68 (`0x321908`) is another requested-crop adapter which calls virtual +0x60 with Y/Cb/Cr views and a relative inclusive rectangle. It is distinct from actual RGB +0x28 output and does not replace the `0x329064` reduced-chroma path. This is static dispatch evidence, not a newly executed adapter fixture.

Native camera-derived warped patch bounds/sampling, seam labels→source mask provenance, world occupancy aggregation, wrap/camera callback selection and full worker lifecycle remain to be joined to production. The live renderer remains its independent RGB mosaic; the new prepared-canvas composition is private. Native JPEG encoding is not selected by the new helper. Physical-device capture/exposure, preview tracking, optimizer acceptance, seams, pixels and timing still need original comparisons. No 1:1 or speed-equivalence claim follows from numeric fixtures or emulator success.

The inherited foreground notification, scan guidance and stable preview layout fixes are retained; this checkpoint does not claim fresh physical verification of them. The two historical panorama attachments named in the chat are unavailable in the restored filesystem and were not inspected.

# Provider unit-mask materialization and caller handoff

Original ARM64 ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. All addresses are raw ELF addresses. This closes the unit-mask producer bridge left open by checkpoints 187, 210 and 211, within valid indexed provider state and controlled camera inputs.

## Actual provider dispatch

| Provider | +0x28 entry | Crop flag | Padding field | RLE vector | World-rectangle vector |
| --- | --- | --- | --- | --- | --- |
| GlobalVoronoi | 0x33262c | +0x4c byte | +0x50 i32 | +0x88 | +0x18 |
| FullProjection | 0x334f20 | +0x80 byte | +0x8 i32 | +0x60 | +0x30 |

Both choose uncropped `0x337378` when their flag is zero and cropped `0x337498` otherwise. The uncropped helper calls indexed RunLengthImage virtual `+0x58 -> 0x39ce64` with **w2=1**, then copies the source world rectangle. The cropped helper calls the same fill with 1 after obtaining a cropped RLE. Dense ingestion `0x39ca90` stores runs wherever input byte is nonzero, discarding original magnitudes. Thus graphcut scratch byte 100 and nonzero bytes 1/2/255 all become the same unit byte 1; no numeric division by 100 or guessed weighting is involved.

The new probe initializes valid three-entry provider vectors and selects index 1. The actual provider methods, dense ingestion, bbox/crop and fill execute from the ELF. It does not replace those operations with host arithmetic. Invalid index/provider-initialization failure behavior is not newly claimed. The host helper consumes a checked dense plane rather than emulating indexed object storage.

## Crop contract

For a nonempty input, find the inclusive nonzero bbox, subtract/add nonnegative padding, clamp to source dimensions and round local left/top down to even. The occupied bytes themselves are not dilated. The RLE is cropped to those local bounds, filled with byte 1 and translated by the per-image world origin. The returned world rectangle and dense dimensions must agree.

For an empty cropped mask, the helper allocates a zero 4x4 and returns source left/top through left+3/top+3. With cropping disabled, it returns a full-size all-zero mask and the original rectangle. A 1x1 or single-column nonempty mask can remain small; materialization does not imply the later color worker accepts its size. Odd world origins are preserved by the provider even though the existing Blend/color-builder contract requires even source left/top.

Twenty-two direct cases cover both provider classes, nonbinary bytes, padded strides, margins 0/1/2/20, full crops, sparse interior bounds, edge holes, empty masks, odd world origins and 1-pixel axes. Native dense inputs are checked unchanged. Every original fill call is observed with byte 1. Generated fixtures retain the ingested runs, output bounds/dimensions/bytes and fill-call evidence.

## Initialization options and outer caller

Global initialization `0x331f20` takes padding from w2 and crop mode from w3's low bit, storing them at +0x50 and +0x4c (`0x331fcc`, `0x331f88`). FullProjection `0x333478` stores the same inputs at +0x8/+0x80 (`0x333514`, `0x333518`). Global's constructor starts with crop false and padding -1; those defaults are superseded by initialization and should not be mistaken for steady rendering settings.

Outer helper `0x31e8ac` obtains the processor's virtual +0x38 at `0x31eb40`, stores its return in w19, and supplies that as w2 while explicitly setting w3=1 for provider +0x18 (`0x31eb64–0x31eb78`). The known Multiband vptr slot +0x38 is `0x320dec`, returning `1 << (max(N,3)-1)` with native W-register shift behavior. This is a conditional join to the mapped Multiband processor; complete mode/camera/selected processor ancestry is not newly established by these fixtures. The host helper accepts explicit crop padding rather than inventing a new global default.

At `0x31ecc8`, provider +0x28 writes a mask wrapper at sp+0x78 and a rectangle at sp+0x88. The next processor +0x20 call receives the same rectangle as x4 and mask wrapper as x5 (`0x31ecd4–0x31ecec`). With the mapped Multiband processor, those are the inputs consumed by `0x320058` and the `0x32114c` source worker from checkpoint 211. Checkpoint 187's empty-RLE predicate still runs first: empty items branch to progress without executing the provider/worker path. Reproducing the provider's empty 4x4 fallback does not establish that normal rendering uses it.

## Complete provider-to-worker evidence and port

Six cases keep the provider output in the same VM and feed it to original `0x32114c`, then native normalization, coarse fill, normal collapse and actual reduced-chroma RGB export. Their camera warp virtual call supplies declared all-nonzero RGB, as explicitly controlled in checkpoint 211. The corpus records 42 cumulative canvas-plane hashes, occupancy and six final RGB hashes. It verifies both the original dense input and produced unit mask remain byte-identical after the worker.

`native_unit_mask::materialize_unit_mask` independently builds the equivalent binary result directly from the already dense input. This avoids unnecessary host RLE encode/decode storage. It preserves the exact view bounds and zero/nonzero semantics and feeds the existing consumed warped-patch join. Tests compare original provider bytes/bounds and the complete native-worker results, rather than deriving expectations from Rust code.

All geometry, source-buffer and allocation checks are explicit. The API retains positive top-down strides and representable i32 dimensions, source rectangles, padded right/bottom and output endpoints. It rejects negative padding and native overflow/wrapping cases; an empty 4x4 result may require endpoint checks beyond the original source bounds. There is no caller-owned output mutation on failure because the result is owned and the input borrowed. Input row padding is excluded from bbox and binary conversion.

## Reproduction, results and remaining work

Run from decompile with Unicorn 2.1.4, Capstone 5.0.9 and pyelftools 0.33:

```bash
python research/photosphere/checkpoint212/native_unit_mask_probe.py
python research/photosphere/checkpoint212/native_unit_mask_trace.py
```

The fixture executes original image/RLE arithmetic and provider control. Allocation/free/copy and defined-symbol ELF relocations are supplied by checkpoint 211's VM. Bounded hash-table capacity and the declared one-level-contrast diagnostic skip are inherited for the whole-worker cases. There were no new failed arithmetic cases or product-code workarounds. Final grouped Rust results and exact app/research pins are retained in final-validation.json; the original fixture and compact trace are kept beside this report.

The former uncertainty “what turns seam scratch value100 into unit-mask byte1” is resolved by the original RLE provider's explicit byte-1 fill. Actual upstream seam labels, projection bounds, camera/model/JPEG ancestry, chosen processor/wrap path, live native YUV renderer selection, physical pixel/exposure/sensor/timing equality and exact encoding remain open. This private helper does not change selected Android rendering or release an APK; prior Android evidence is explicitly reused. Avoiding an RLE round trip is an implementation choice, not a measured phone-performance or native allocation-parity claim. Complete 1:1 parity is not established.

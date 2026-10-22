# Checkpoint 192: original ROI work threshold and chunk contract

ELF: `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Two initial hypotheses were explicitly rejected by the instruction decode. First, the literal was initially read as 19,520; the actual pair `mov w8,#0x4b40; movk w8,#0x4c,lsl #16` forms `0x004c4b40` = 5,000,000. Second, the threshold was initially modeled as `min(f32(image_area) × 0.05, 5,000,000)`; the conditional select at `0x3201e4` chooses the greater value, so the actual threshold is `max(trunc(f32(image_area) × f32(0.05)), 5,000,000)`. That same 5,000,000 literal is used separately as the fixed chunk pixel budget.

## Assertions from selected original instructions

- At `0x3201a8`, the ROI width span is `right - left`; at `0x3201c8`, its height span is `bottom - top`; `0x3201d4` multiplies those spans. This area expression has no `+1`. The chunk view later uses height `bottom - top + 1` (`0x3201f8`, `0x320260`). Do not model the threshold as an inclusive pixel-area product.
- Both products use 32-bit `w` registers: full image area at `0x3201b0` and ROI span area at `0x3201d4`. They wrap modulo 2³². The full-image product is interpreted as signed i32 by `scvtf s0,w8` (`0x3201c0`); the ROI product is interpreted as signed i32 by the `cmp`/`b.le` at `0x3201e8–0x3201ec`. The native product model is `full_signed = signed_i32((width × height) mod 2³²)`; `threshold = max(trunc(f32(full_signed) × f32(0.05)), 5,000,000)`; `roi_signed = signed_i32(((right-left) × (bottom-top)) mod 2³²)`; then branch directly when `roi_signed <= threshold`. This models the 32-bit multiply wrap and signed interpretation; the probe uses positive i32 dimensions and coordinate differences, with products allowed to wrap. The f32 product remains in i32 range because the signed full-area input is multiplied by approximately 0.05.
- The f32 literal in `w9` is built by `0x3201b4–0x3201b8`, bits `0x3d4ccccd` (approximately 0.05). `fcvtzs` truncates toward zero (`0x3201dc`). The comparison/conditional select at `0x3201e0–0x3201e4` selects `max(truncated_value, 5,000,000)`.
- At `0x3201e8–0x3201ec`, signed ROI span area is compared with that threshold. `area <= threshold` branches to direct ROI processing; `area > threshold` enters chunking.
- Chunk width is a separate quantity. The chunk path divides the fixed 5,000,000-pixel literal by inclusive ROI height (`0x3201f8–0x320204`) using signed `sdiv` (truncation toward zero): for positive representable ROI heights, `chunk_width = floor(5,000,000 / (bottom - top + 1))`. The chunk path computes a candidate end from an even-rounded start (`0x32020c–0x320220`), clamps it against the ROI right coordinate (`0x320224–0x32022c`), and adjusts non-final endpoints to an odd coordinate (`0x320230–0x32024c`). It passes the resulting view offsets and extents to the ROI-view helper at `0x32026c`.

The instruction assertions and native scalar execution are reproducible with [performance-work-bound-probe.py](performance-work-bound-probe.py); its [numeric result](performance-work-bound-probe.json) records 44 selected instruction encodings and ten native cases. The probe executes the original instructions at `0x3201a4–0x32026c`, stopping before the ROI-view helper. It pins the ELF hash and asserts branch destinations, wrapped/signed product values, threshold values, chunk widths, and captured first-chunk coordinates.

## Numeric cases

| Case | Mathematical ROI span area → signed wrapped i32 | Mathematical full area → signed wrapped i32 → threshold | Result |
|---|---:|---:|---|
| Small ROI, 100×100 image | 400 → 400 | 10,000 → 10,000 → 5,000,000 | Direct branch |
| 20,000×10,000 image, ROI spans 11,001×1,001 | 11,012,001 → 11,012,001 | 200,000,000 → 200,000,000 → 10,000,000 | Chunk path; fixed 5,000,000 / 1,002 gives width 4,990 |
| 10,000×10,000 image, ROI spans 2,501×2,001 | 5,004,501 → 5,004,501 | 100,000,000 → 100,000,000 → 5,000,000 | Chunk path; first captured view is 2,496×2,002 after endpoint adjustment |
| Image area 100,000,012 | 0 → 0 | 100,000,012 → 100,000,012 → 5,000,001 | Native f32 product truncates to 5,000,001; exact integer `area/20` floor would be 5,000,000 |
| ROI height 5,000,003 | 5,000,002 → 5,000,002 | 15,000,009 → 15,000,009 → 5,000,000 | Native quotient is zero; first captured view has width zero and right endpoint −1 |
| Odd-origin ROI, 10,000×10,000 image | 29,957,015 → 29,957,015 | 100,000,000 → 100,000,000 → 5,000,000 | First captured chunk spans `[3,5,833,6000]`; native view width is 831 and inclusive height is 5,996 |
| 1×1 image and ROI | 0 → 0 | 1 → 1 → 5,000,000 | Selected scalar block takes direct branch; this does not bypass the parent’s separate 3×3 guard |
| 50,000×50,000 image; ROI span 49,000×49,000 | 2,401,000,000 → −1,893,967,296 | 2,500,000,000 → −1,794,967,296 → 5,000,000 | Negative wrapped ROI area takes the signed direct branch |
| 70,000×70,000 image; ROI span 69,999×69,999 | 4,899,860,001 → 604,892,705 | 4,900,000,000 → 605,032,704 → 30,251,636 | Positive wrapped ROI area compares signed-positive and enters chunking |
| 70,000×70,000 image; ROI span 65,536×65,536 | 4,294,967,296 → 0 | 4,900,000,000 → 605,032,704 → 30,251,636 | ROI product wraps to zero and takes the signed direct branch |

The f32 case directly falsifies `floor(image_area / 20)` as a replacement for the native calculation. The overflow cases establish that plain unbounded or `usize` area products are also not equivalent. A port must either constrain dimensions and both products to the nonnegative signed-i32 domain or model 32-bit wrapping and signed interpretation as above. The 5,000,000 threshold floor and fixed chunk budget are distinct: on the 20,000×10,000 image the threshold is 10,000,000, but the first chunk is sized from 5,000,000 / inclusive ROI height.

## Safe port decision and limits

Keep the crop at the blender boundary and reproduce the threshold and chunk equations from the selected code, including f32 multiplication/truncation and the native ROI coordinate conventions. The parent `0x32114c` builds source pyramids before per-region blending, so this evidence does not support moving the crop into pyramid construction. That parent still has its own early exits: no pyramid work if `0x323310` reports no region or if either selected source dimension is below 3 (`0x32118c–0x3211c8`). It asks the builder for N Y levels and N−1 Cb/Cr levels (`0x3213e8`, `0x321420`, `0x3214ec`).

The height-above-budget probe exposes a zero-width first chunk. This selected-block probe stops before the ROI-view helper and does not establish whether the full native caller safely rejects, accepts, or mishandles that input. Do not port zero-width iteration behavior as a supported contract until the surrounding loop/helper is traced or the complete native call is exercised. The parent’s 3×3 guard may not constrain every direct blender caller. The probe has not tested signed coordinate-difference overflow, zero/negative chunk divisors, or dimension words interpreted as negative signed values; use the explicit 32-bit model or validate the positive-i32 preconditions before porting.

This is control-flow and scalar arithmetic evidence, not a timing measurement. The runtime projection/seam producer-to-ROI mapping, downstream iteration behavior for pathological ROI dimensions, and a whole-call port differential remain open. Checkpoint 190’s nonzero-phase extents and checkpoint 191’s clamped selected-view mask edges remain separate source-pyramid contracts; they do not replace this blender ROI contract.

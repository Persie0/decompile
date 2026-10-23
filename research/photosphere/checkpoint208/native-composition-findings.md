# Checkpoint208 native composition findings

Target:Google Camera8.8.225.510547499.09. ELF SHA-256:`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The app now contains complete source-to-canvas coefficient accumulation and the original color-owner construction join. These are independently written private core operations, ready for the next renderer integration step. The production RGB renderer, Android UI and capture behavior are unchanged in this checkpoint.

## Source and canvas accumulation

Original `0x323f2c` checks equal source/canvas level counts and a contrast threshold below the count. It traverses from coarse to fine. Coarser slots add without masks; finer signed and byte slots apply source-space masks, clear destination sentinels only on mask hits, skip zero incoming contributions after that clear, weight with separate f32 operations, truncate toward zero and saturate. Signed origins, per-level leading phases and the inclusive intersection establish both views. Mask bytes are zero/nonzero;255 is accepted in this path.

The new `native_blend::accumulate_source_pyramid` uses the same owner representation as the existing builder/mask/collapse modules. Source storage is borrowed immutably. It validates every owner, overlap endpoint, mask and scratch allocation before changing the canvas, including errors at a later/finer level. Two sample vectors are allocated once and reused. The result feeds `collapse_source_pyramid` directly.

The matching byte primitive uses epsilon bits`0x3d23d70a` rather than the signed16 bits`0x3623d70a`; its raw signed-byte sentinel is`0x80`. The source-zero rule does not suppress the mask-hit sentinel clear. Native zero-source additive levels instead preserve the sentinel unchanged. These are separate contracts.

## Contrast eligibility, median and carry

Original `0x3248a8..0x324ca4` visits centers with a three-pixel interior margin. It checks only the24 perimeter samples of a7x7 square, rather than all49 samples. For a selected center, a non-sentinel canvas perimeter permits the absolute source coefficient. For an unselected center, the canvas center must be non-sentinel and the mask perimeter must contain a hit; that permits the absolute canvas coefficient. The signed absolute halfword preserves native wrapping for the minimum value.

Original `0x328800` selects the signed middle value at count/2. The vectors are not fully sorted and even lengths do not average the two middle values. Both counts must be at least256, and both medians positive, before `0x3250e4` updates gain from the second/first ratio. The value is clamped to[1,2.5]. The successful-estimate flag carries this gain to finer levels. If no estimate is established, a finer signed level retries. A four-slot fixture observes insufficient counts at slot2 followed by a successful estimate at slot1. This is now ported rather than left as detached scale arithmetic.

The perimeter predicate stops after its first hit and the Rust standard library supplies middle selection; no new dependency or custom sort is added. Handset timing is not measured.

## Color-owner construction

Original render worker `0x32114c` sends packed RGB through `0x3a7d28`, then resizes Cb and Cr with `0x11fb6c` before their `0x3297ec` builders. For the verified zero-origin footprint, Y retains N slots at full size; Cb/Cr each use floor(W/2)+1 by floor(H/2)+1 and N-1 slots. No subtract128 occurs at this join.

`native_color_pyramid::build_color_pyramids` now connects those previously separate kernels. It returns three owned coefficient pyramids in Y/Cb/Cr order and releases large intermediate planes as their consumers finish. Source layout errors and unsupported depth/geometry return errors without a partial result escaping. Production source-origin/chroma footprint cases beyond this zero-origin composition are not inferred.

## Original-code corpus

`native_whole_blend_fixtures.py` reuses checkpoint207's pinned-ELF original builders/accumulator/collapse harness and records compact active-plane FNV-1a64 values, exact gain bits, medians/counts and final collapsed output hashes. Fifteen cases include mask0/1/255, positive/negative clipped and disjoint origins, empty/sparse canvas sentinels, interior gain and both clamps, plus retry at a finer level. Shifted-origin fixtures use multiples of2^levels so all leading phases stay zero; general phase bounds follow the recovered metadata contract and earlier builder/collapse evidence.

`native_color_pyramid_fixtures.py` executes the complete original RGB converter, two chroma dispatchers and three original builders per case. Eight cases cover black/white/primary colors, nonconstant ramps, padded RGB rows and odd/even dimensions. It retains24 builder results with65 plane hashes. Exact byte planes are handed between separate original-code VMs; this is a numerical join, not a full render-worker invocation. Only allocator/image-storage scaffolding is replaced. The original converter/resize/builder arithmetic executes.

The static probe `native_blend_control_flow.py` checks22 bounded instruction facts and preserves the conditional three-owner normal/alternate collapse dispatch. Its initial closed-ELF-handle error was corrected by retaining segment bytes before closing the file; no result was inferred from the failed attempt.

## Final verification and boundaries

One final local `cargo test --locked --offline --all-targets` batch passes320 checks across17 targets. The five new tests cover the complete-call fixture corpora, failure atomicity, byte sentinel ordering and unsupported color inputs. A separate self-review covered source ownership, phase/world-coordinate bounds, signed middle selection, sample capacities, finite f32 gain, sentinel ordering, color channel counts and scope. Readback finds123 non-documentation blobs equal to the tested source.

App PR12 merges at`ccd877ab77597400909574484b443261ac9df977`; exact feature source is`7305eb978ed34c679112d73a30503d8c4e5ace31`. No per-feature application validation or duplicate Android build was run. Android/FFI/capture/UI call sites are unchanged; checkpoint207/run39982077784 remains the latest Android evidence.

Still open: real native warped-patch/seam-mask provenance, canvas channel initialization, final color-output consumer, preview tracking, full flow pose/caller trajectories, physical image/exposure/timing comparison and exact encoding. The new composition operations are not yet selected by the live RGB renderer. No full1:1 app parity, panorama-gap repair or phone-speed claim follows from this checkpoint.

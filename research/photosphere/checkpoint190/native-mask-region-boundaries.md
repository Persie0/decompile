# Complete mask caller: clamped ROI neighborhoods and signed attenuation

Scope correction from checkpoint191: the clamped binary model applies to selected smoothing regions at least 2×2. Additional synthetic one-pixel views exhibit padding-dependent original reads/counts; the checked port rejects those views. See [tiny-region qualification](../checkpoint191/native-mask-tiny-regions.md). All 380 original cases reported below remain within the established region domain.

This checkpoint executes the complete original `0x32a6a4` source-pyramid mask caller with bounded synthetic owners and independent padded mask/coefficient planes. It executes hard gates `0x32ad24` / `0x32b114`, ROI view construction `0x3121bc`, boundary extraction `0x39b77c`, temporary mask marking, restoration and the signed attenuation stores. It uses the digest-pinned original ELF. All 320 primary cases and 60 fresh follow-up cases returned through the sentinel with no invalid native memory access. The selected cases needed no allocator or other scaffold interception at all.

## The recovered region contract

Base byte coefficients always use a hard zero gate: retain the coefficient where the corresponding mask is nonzero, otherwise write zero. Signed-i16 levels below the contrast threshold use the same hard gate.

For a selected coarser level, the pair in owner vector `+0x58` supplies the top-left phase of a mask view extending to the level's right/bottom edge. Boundary records contain `(x,y,S)` and are translated back by that phase before addressing the full mask and coefficient planes.

`S` sums the binary 3×3 neighborhood with each sample coordinate **clamped to the selected view's own edges**. It does not use zero padding outside that view. Records are emitted in row-major order exactly when `0 < S < 9`. Those positions are temporarily marked by adding two to the full mask byte, preserving coefficients at originally-zero positions which receive boundary support. After the ordinary hard gate, the temporary mask bytes are restored and each boundary coefficient becomes `trunc_toward_zero(coefficient*S/9)`.

Inside the selected region this equals multiplying every coefficient by its clamped occupancy divided by nine, with signed integer truncation. Outside that region, the full-plane hard gate still applies and there are no boundary attenuation records. This distinction matters for nonzero top/left phases.

## Numerical evidence

- Primary corpus: 320 complete original calls, 178,240 coefficients, four shapes, four thresholds, five binary patterns and four independent origin pairs. Coefficient values include −32768/32767 and negative remainders near division by nine.
- The initial zero-padding hypothesis failed both coefficients and records. All source masks were nevertheless restored and all coefficient padding preserved. This rejected comparison remains in `native-mask-zero-padding-rejected.json`.
- The clamped-region model matches every coefficient and ordered boundary record in the same 320 original calls; see `native-mask-clamped-roi-comparison.json`.
- A fresh original execution over another 60 cases / 18,460 coefficients, with three new shapes, also matches every coefficient and record, restoring masks and preserving padding. See `native-mask-clamped-roi-fresh.json`.
- Twelve selected complete numerical fixtures preserve 1,104 coefficients before/after plus their masks and records in `native-mask-selected-fixtures.json`. The larger complete corpus is reproducible using the scripts; summaries retain all case verdicts.

For example, an all-one mask retains its image-edge coefficients because clamped occupancy remains nine. Zero padding would incorrectly reduce a corner to 4/9. With a `(1,1)` phase and an island mask, the selected view's top-left pixel can have occupancy nine even though the full image has a zero border immediately above/left of the view.

## Corrections and integration limits

Earlier scalar S/9 evidence established attenuation arithmetic, but did not establish complete source-region coordinates or boundary sampling. The new whole-caller evidence supplies those contracts. It does not authorize replacing the production renderer's output-space seam sampling with source-space clamping: those are different coordinate domains.

The synthetic owner deliberately supplies its origin/phase vectors. A separate complete-builder investigation is joining their producer; a runtime renderer camera/ROI producer is still required before claiming the entire application uses equivalent source origins. The production RGB renderer has not been changed by this investigation, and the native integer mask behavior has not yet been ported into its isolated owned pyramid.

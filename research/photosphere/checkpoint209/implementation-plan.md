# Checkpoint209: canvas initialization and final color output

App baseline:ccd877ab77597400909574484b443261ac9df977. Research baseline:ec325d67d9ad9d5d8cb4626b1660010a7bdd52ad. Continue sequentially; implement the related ports before one final relevant test/build batch.

- [x] Recover merged208 source and trace actual canvas/final-output consumers.
- [x] Port zero/sentinel canvas creation, coefficient occupancy normalization and deterministic coarsest positive-sample propagation.
- [x] Port complete cropped YUV420-to-RGB output and JPEG black-block chroma neutralization using the existing scalar inverse conversion.
- [x] Apply the original JPEG even-size crop rule to the live compatibility profile before rendering/metadata accounting.
- [x] Capture 23 original native fixture cases and complete the final Rust batch: 327 checks / 17 targets.
- [x] Finish source-pinned public Android build/regression run 40010510000 for implementation 8db5fc8e6fe79fad9eb12e08076a6268dca6af6e: both JNI ABIs/APKs, 16 KB alignment and 28 Android tests pass.
- [x] Save probes, numerical findings, limits and exact integration pins; merge app PR13 and prepare the enclosing research merge.

App main: 98d2f25fc6c7444d20c04f6dc9ae4cadd4e68611. Private diagnostics merge through PR14. The research integration is the PR containing this plan, final-validation.json and the checkpoint 209 report. Product changes were implemented together before the final validation batch; no feature-by-feature test matrix was run.

Important scope: the old+0x60 equal-size interleave is not the actual+0x28 RGB final-output consumer. The actual finalizer runs occupancy normalization, coarsest positive-value propagation, collapse, then0x329064 for RGB. JPEG0x320998 rounds requested extents down to even sizes and neutralizes chroma for all-black2x2 luma blocks before0x347d74. Production native warped-source and seam-mask provenance remain open; no speculative renderer switch is planned before those joins close.

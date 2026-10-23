# Checkpoint208: native color owners and complete canvas accumulation

Date:2026-10-23. Target:Google Camera8.8.225.510547499.09. Original ELF SHA-256:`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This batch connects previously separate native arithmetic into owned color pyramids and complete source-to-canvas accumulation, followed by the existing collapse API. App [PR12](https://github.com/Persie0/PhotosphereCleanroom/pull/12) is merged at`ccd877ab77597400909574484b443261ac9df977`. The exact tested feature source is`7305eb978ed34c679112d73a30503d8c4e5ace31`.

| Native contract | New composed core behavior |
| --- | --- |
| RGB converter → chroma dispatcher → three source builders | Owned Y:N slots and resized Cb/Cr:N-1 slots, in original channel order with no subtract128 at the join |
| Source/canvas owner intersection | Signed world coordinates, per-level phases, clipped/disjoint overlap and immutable source storage |
| Coarse/fine accumulation dispatch | Unmasked coarse addition; source-mask byte/i16 updates with native sentinel, weighting, truncation and saturation |
| Contrast estimator |24-point7x7 perimeter eligibility, signed middle selection,256-sample minimum, exact f32 gain/clamp, carry or retry at a finer level |
| Canvas → existing collapse | Complete original accumulation/collapse fixture results, including sparse/empty sentinels |

Fifteen complete original accumulation/collapse cases and eight color joins provide the new numerical corpus. The color cases execute24 original source builders and preserve65 plane hashes. The original converter, chroma dispatcher and builder run in separate VMs with exact intermediate bytes passed between them; this closes arithmetic joins rather than the full render worker.

All owner/mask/coordinate/allocation checks finish before canvas writes. Reusable scratch, short-circuit perimeter lookup and standard-library middle selection avoid unnecessary work and new dependencies. No handset speed measurement is claimed.

One grouped final `cargo test --locked --offline --all-targets` run passes320 checks,0 failures across17 targets. Source readback matches123 non-documentation blobs. A separate self-review checked ownership, bounds, rounding, sentinel order, failure atomicity and production scope. Android/FFI/capture/UI call sites are unchanged; checkpoint207/run39982077784 evidence is reused, with no fresh Android or GitHub Actions run. Full logs are in app docs/validation/checkpoint208.

The new composition path remains private and is not yet selected by the production RGB renderer. Native warped-patch/seam-mask provenance, canvas channel initialization and final output-consumer wiring are the next renderer joins. Preview tracking, full optimizer/caller trajectory equivalence, physical source-image comparisons, handset timing and exact encoding also remain open. No1:1 parity or new APK release is claimed.

All probes, positive/negative boundaries, numeric results, plan and integration pins are in [research/photosphere/checkpoint208](../../research/photosphere/checkpoint208). Start with [native findings](../../research/photosphere/checkpoint208/native-composition-findings.md).

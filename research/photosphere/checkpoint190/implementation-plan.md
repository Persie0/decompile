# Native chroma resize implementation plan

> **For agentic workers:** Continue the existing authorized workflow. Luna workers are quota blocked; execute sequentially with fixture-first tests and a separate author review.

**Goal:** Establish and independently port the native one-channel chroma downsampling contract.

**Architecture:** Exercise the complete original descriptor-level dispatcher with real source/destination layouts. Keep a private checked slice helper separate from the production RGB renderer and source-pyramid owner until the remaining YUV mapping and mask contracts are joined.

**Tech stack:** Rust 2021 / 1.99.1, Python 3, Unicorn 2.1.4, digest-pinned AArch64 ELF.

**Spec:** [Existing compatibility design](https://github.com/Persie0/PhotosphereCleanroom/blob/feat/gcam-rust-baseline/docs/superpowers/specs/2026-10-20-gcam-compatibility-design.md), checkpoint 186 `resize-builder-callsites.md`, and the original-code measurements recorded in this checkpoint.

## Constraints and review focus

- No original binary or full decompiled function body enters the app or new research files.
- Maintain both feature branches and both open PRs; leave main unchanged.
- All CI uses public `Persie0/Playground` and the exact existing three-secret token fallback; preserve private diagnostics and zero public Actions artifacts.
- Reject empty/oversized layouts, short independent strides/buffers and either-axis upscaling before any caller-owned destination mutation.
- Probe even/odd shapes, equal axes, tiny images, asymmetric reductions, constants, impulses, extremes and padded rows. Do not assume identity resize means byte copy.
- Verify LUT contents and native integer rounding rather than infer equivalence from float-area similarity.
- No isolated helper result establishes real-device capture parity, repairs the supplied final panorama or proves a phone-speed improvement.

## Task 1: Original-code oracle

- [x] Review the partially written probe, verify ELF mapping/relocations, allocator-only scaffolding and complete dispatcher return.
- [x] Run native actual-footprint and independent-axis cases; verify original input and destination padding.
- [x] Compare gamma/Q30 hypothesis, record counterexamples and determine the smallest supported contract.
- [x] Save numeric fixtures and provenance for the supported native domain.

## Task 2: Checked independent helper

**Files:** private `src/native_chroma.rs`, `src/lib.rs`, `tests/fixtures/native_chroma_resize.json`, parity documentation.

**Interface:** `resize_chroma_plane(source: &[u8], width: usize, height: usize, source_stride: usize, destination: &mut [u8], output_width: usize, output_height: usize, destination_stride: usize) -> Result<(), &'static str>`.

- [x] Add fixture assertions against a deliberate unimplemented helper; retain the expected RED result privately.
- [x] Implement the established one-channel downsize equation with checked allocation/layout and exact transfer values.
- [x] Run original fixtures, invalid-layout/padding checks and an additional live native/Rust comparison outside the captured fixtures.
- [x] Review arithmetic, allocations and isolation separately from implementation. Author review only: requested Luna workers are quota blocked.

## Task 3: Validation and durable evidence

- [x] Freeze source and run all-target default, portable and JNI Rust modes, recording full logs and exact suite totals.
- [x] Publish source and full private local evidence under the existing feature branches; verify committed bytes and unchanged non-validation source tree.
- [ ] Validate the exact qualified pin using public Playground CI, with Android tests/flow and both JNI builds. Prepared workflow/recorder are byte-verified; no new run has appeared and the Git/tunnel fallbacks are unavailable. This check stays incomplete.
- [x] Save positive/negative mask and coordinate/phase findings, including the clamped ROI and phase-dependent chroma-footprint corrections, alongside the chroma port evidence.
- [x] Finish index/PR updates and committed-byte/ancestry readback. Both PRs remain open/unmerged and both application/research main branches unchanged. No current-source CI result is inferred from older runs.

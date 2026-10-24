# Checkpoint 215: Gamma PHOTOMETRY and identity-solution fallback

## Exact-source verification

The regression below was rerun from the exact `engine215` tree currently in the workspace, not the earlier `engine` copy. Local baseline source SHA-256 digests at rerun were:

```text
engine215/src/photometric.rs  92e50150f31bcb32a97b5dba38d25740ccc736159d1a2f3b0101ccb46241f2f6
engine215/src/pipeline.rs     52e3a4ff6f811246dca8f10876222db90818affc4085d296400fdcc02517f046
```

The isolated test copy was made from `engine215/`; its `pipeline.rs` hash is byte-identical to the baseline. `photometric.rs` differs only by appending the test in [two_source_identity_gamma_probe.rs](two_source_identity_gamma_probe.rs). The exact test output is in [current-engine215-probe.log](current-engine215-probe.log). These are local content digests, not claims about a Git commit or remote pin.

Command run in the isolated copy:

```sh
PATH=/workspace/scratch/a2ee55373e22/toolchain189/cargo/bin:$PATH \
RUSTUP_HOME=/workspace/scratch/a2ee55373e22/toolchain189/rustup \
CARGO_HOME=/workspace/scratch/a2ee55373e22/toolchain189/cargo \
cargo test --locked --lib identity_gamma_still_has_usable_robust_overlap_observation -- --nocapture
```

Result: 1 test passed, 320 filtered out. No product source was edited by this probe.

## Result

The current solver returns identity Gamma for a valid pair whose directed global means match, while its separate robust overlap estimator finds a reliable local majority ratio and would correct it nearly 2×. Current `pipeline.rs` runs the robust solver only when Gamma returns `None`; since identity Gamma is `Some`, it supplies unit gains and suppresses the usable result. The Gamma LUT is skipped within `1e-6` of exponent 1, so applying a fallback only in this all-identity case does not double-correct a nonidentity Gamma transform.

This is a demonstrated clean-room pipeline opportunity. It does not prove the user's flattened dark frame has this cause.

## Native caller and sampling evidence

- Original ELF SHA-256 in the recovered native fixture: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Raw `FUN_0041c618` at `0x31c618` is the render factory. Its option-byte conditional bypasses Gamma when `[x20+0x3c]` is zero. When enabled, `0x31c69c` is `BL 0x341dc0`, followed by `0x31c6a4: BL 0x39a19c` to clone per-image GammaAdjuster objects. Wrapper `0x341dc0` sets `1.0` and `1.75`, then tail-branches into sampler constructor `0x340994`. The generic session renderer method at `0x11a0e8` reaches the factory from the render queue, establishing a live LightCycle render path. Static call evidence alone does not prove the runtime option byte is nonzero for every GCam session. The byte/branch address record is in `research/google-camera-photosphere-checkpoint-102-103-flow-vtable-java-orientations.md`.
- Native sampler `FUN_00440994` uses 39 latitude bands (~1,982 sphere rays). It unprojects thumbnail pixels `(W/2,H/2)` and `(0,0)` for the cosine aperture, then projects accepted rays and samples integer RGB using `FCVTZS` truncation; luma is `0.2989R + 0.5871G + 0.114B`. Pair mean instructions at raw `0x3412a8..0x341324` normalize `sum/(count*255)`; each mean must be at least `1/102`, and pair count must exceed 5 before normal-equation assembly. The bound is a pair-average floor (about 2.5 luma), not a per-pixel discard threshold. Native LUT generation at `0x39a77c` uses `trunc(255*(i/255)^gamma)` and `0x39a3a0` applies it to RGB bytes. The late direct normalization disassembly supersedes the earlier incorrect `248.02734375` note; see `research/implementation-map.md` §§63–67.
- The solver fixture `tests/fixtures/native_gamma_system.json` is pinned to the requested ELF SHA and covers matrix words, isolate anchors, the `count=5` boundary, connected/disconnected graphs, signed zero and a 64-bit bitset crossing. This supports the native matrix and thresholds, while real thumbnail camera projection and pixel parity remain unverified.

## Current Rust behavior and differing sample gates

Current `engine215/src/pipeline.rs` activates Gamma only when `exposure_compensation` and `gamma_photometric_adjustment` are both enabled. It invokes `solve_overlap_gains` only when Gamma returns `None`; an identity vector suppresses it. The RGB Gamma LUT is skipped when `abs(gamma-1) <= 1e-6`, and the renderer receives unit exposure gains when Gamma returned `Some`.

The robust estimator samples a separate 192×96 spherical grid using bilinear luma with a 3% image-edge margin. It rejects each grid location unless both lumas are in `[12,243]`, requires 48 raw locations, then applies median/MAD rejection and requires 32 retained locations. Gamma instead uses the 39-band sphere lattice with nearest integer thumbnail RGB, then checks one overall pair mean per image. Thus equal whole-pair means can produce Gamma identity even while the spatial majority has a strong, stable luma ratio.

## Exact-source two-image radiometric regression

The test source is in [two_source_identity_gamma_probe.rs](two_source_identity_gamma_probe.rs). It creates two identical 320×240 pinhole views: source A has luma 100; source B has luma 50 over most of the overlap and a broad localized highlight band at luma 245. Ten lattice-hit band pixels are lowered to 244 so that the two Gamma lattice means match exactly without changing the spatial majority. The temporary unit test calls the exact `engine215` implementations of `solve_gamma_exponents`, `overlap_observation`, and `solve_overlap_gains`.

Output from [current-engine215-probe.log](current-engine215-probe.log):

```text
Gamma=[0.9999999999999999, 0.9999999999999999]
robust delta=0.693147180560 (ln 2)
robust kept=1,144 samples
gains=[0.70826155, 1.4119078], relative ratio=1.99348366
test ... ok; 1 passed; 320 filtered out
```

The source fixture's sampled shared rays number 265 (above native `>5`); both means are `100/255` (above `1/102`). The robust retained count exceeds both 48 and 32 gates. Since high-band luma is above 243, the robust estimator rejects it and sees the broad 100-versus-50 field. The solver therefore has evidence to brighten the darker source, but the current pipeline's `gamma_exponents.is_none()` gate prevents that call in this all-identity result.

## Cost-aware recommendation

Do not broadly call the existing `solve_overlap_gains` for every identity-Gamma result. Equal exposure commonly produces identity Gamma, and that path decodes each source again at up to 640px and scans 18,432 grid directions per candidate pair, including per-pair projection work. That defeats the user's speed goal for the common no-op case.

Prefer a bounded hybrid check over the already loaded Gamma thumbnails and their already projected shared rays:

1. Only consider it when **every** Gamma exponent is within the renderer's `1e-6` identity-LUT tolerance.
2. During the existing per-ray source pass, collect per-pair log ratios only when both thumbnail lumas are in `[12,243]`. Apply the existing robust median/MAD and 48/32 sample minima to those observations; this regression would produce `delta=ln(2)` with 265 rays and a high-band discard.
3. If all robust pair deltas imply identity gains, keep unit gains and skip the larger 640px/192×96 fallback. If there is a material robust ratio, solve from those cached sample observations rather than decoding/projection-sampling the same photos a second time. Keep sample storage bounded by an explicit byte/pair budget; if the budget is exceeded, preserve the current behavior and report the fallback as skipped.
4. If any Gamma exponent is nonidentity, keep overlap gains disabled to avoid double correction.

This preserves no-op behavior for ordinary equal-exposure cases and reuses the Gamma projection work for the demonstrated identity-Gamma discrepancy. It is a hybrid clean-room policy, not native GCam behavior. The robust deviation threshold and storage cap need capture-based calibration; no phone-level speedup is claimed before measurement.

If implementation instead keeps the legacy 192×96 estimator for fallback, precompute its direction vectors once in the same y-then-x order and with the same f64 latitude/longitude expressions. That can remove repeated trig setup while preserving those sample coordinates, but it still pays the 640px source decode and per-pair 18,432-sample projection cost; measure the full pipeline before claiming a device performance gain.

`reproduce_gamma_bounds.py` remains a separate arithmetic-only probe for the `1/102` mean boundary. It does not reproduce camera/JPEG parity or the user's image.

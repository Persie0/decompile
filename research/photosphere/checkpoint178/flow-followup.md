# Native CameraRotationModel flow follow-up

## Fixture and executable setup

Restored the original ARM64 `liblightcycle.so` from private `Persie0/decompile` branch `research/native-fixture-878feb4a`, using `native-fixture/manifest.json` and all 22 encoded chunks. Each decoded chunk matched its manifest size and SHA-256; the assembled ELF is 4,286,776 bytes with SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Available local packages were Capstone 5.0.7, pyelftools 0.33, Unicorn 2.1.4 and NumPy 2.3.5. The native code is AArch64; system `objdump` has no AArch64 backend, so raw instruction interpretation used Capstone.

The private `tools/photosphere/checkpoint168/rotational_flow/unicorn_stop_probe.py` was restored under `research/native/tools/rotational_flow/` and run with `LIGHTCYCLE_ELF=research/native/liblightcycle.so`. It passed all three original assertions: four large steps followed by a small step returned after update five; all-small steps also returned on update five; fifty large steps exhausted the loop and returned false. The exact strict float32 comparison was `0.0005000000237487257 < 0.0010000000474974513`; the native minimum-update gate is five and maximum is 50. This oracle stubs projection, sample/compact, Jacobian/update and solve, so it establishes coordinator stop control only.

## Update matrix and composition order

`research/native/tools/rotational_flow/fd9ac_probe.py` directly executes the original vtable `+0x20` target at raw `0xfd9ac` in Unicorn. It uses the pinned ELF, valid 3x1 and 3x3 descriptors, a noncommuting delta `(0.23, -0.17, 0.31)`, and a narrow `sincosf` hook at the imported PLT entry. The routine returns a float32 Rodrigues matrix and leaves the delta input intact. Its contiguous output, read as column-major, agrees within `4.2e-8` with the active exponential `Exp((dx, -dy, -dz))`; the equivalent row-major reading is its transpose. This confirms the sign change on the second and third delta components while making matrix storage convention explicit. The direct probe tests matrix construction, not the complete image-flow result.

The unmodified coordinator at raw `0xffc30` dispatches `+0x20` with the solved delta and a temporary 3x3 output descriptor (`solver+0x108`). Immediately afterward it calls raw `0xfdf50` with a two-entry descriptor pair ordered `{temporary_increment, existing_rotation}` and an output descriptor aliasing `existing_rotation`. `0xfdf50` delegates to the matrix product helper at `0xfe16c` and copies the product back to the existing-rotation buffer. Static descriptor order and aliasing imply left composition under the native column-major descriptor convention: `R <- Exp((dx,-dy,-dz)) * R`; this coordinator product order was not independently executed in Unicorn. The inference matches the current Rust update's multiplication order and delta signs, subject to normal numerical differences from the native float32 operations versus the Rust f64 path. The direct probe's raw row-major buffer view agreed with the transposed Rodrigues formula within `3.81e-8` for the noncommuting test vector.

The coordinator then rebuilds projected source points from the updated matrix before its `+0x28` norm and `+0x30` threshold calls. The stop-probe confirms the first possible convergence exit is after update five, not after a solve produces a small step earlier.

## Frozen native source coefficients versus Rust target gradients

The native call sequence is `FUN_001f3848` preprocessing, then `FUN_001ff1c8` constraint construction, then repeated `FUN_001ffc30` iterations with `FUN_001ffab0` sample/compact before `FUN_001fdcc0` forms equations.

- `FUN_001f3848` produces the two signed float32 gradient planes once for a pyramid image. Its previously recovered separable filters use derivative `[-1,0,1]` and smoothing `[3,10,3]`; the observed FOV path leaves the sums unnormalized.
- `FUN_001ff1c8` consumes the prepared gradient planes and feature coordinates to retain source-side three-float coefficient rows. In its threshold path it compares `abs(gx)+abs(gy)` against the threshold scaled by 16; retained gradients are divided by 16 and scaled by the positive camera focal factors. The resulting coefficient rows are constructed before the iterative coordinator starts.
- Each `FUN_001ffab0` call uses `FUN_001ff7dc` to sample target intensities at the newly projected coordinates and compacts those intensities, temporal differences, and the original coefficient rows together. It does not regenerate or read a target gradient plane.
- `FUN_001fdcc0` reads the compacted point/coefficient/intensity arrays and emits the three rotational equation columns. Its data path contains no image-gradient reads.

The current Rust `refine_camera_rotation_model` in `engine/src/alignment.rs` computes `native_flow_gradients(target)` once for the target image, then samples those target gradients at rounded target projections during the iterative solve. Rust therefore has a fixed target-plane gradient field for that call; native flow rows retain coefficients computed from the source-plane gradients and source feature coordinates. The native arrangement is a frozen source-coefficient approximation with target intensity residuals, while the Rust arrangement uses target gradients at each current warped location. That is a concrete algorithmic difference and a safe next parity target; it does not by itself identify which variant improves captured-session output.

## Bounded Rust research-copy experiment

Copied the clean-room `engine` crate into `research/flow_followup/experiment/crate`; the experiment did not edit `engine/`. In the copied `alignment.rs`, the only solver-algorithm edits replace target-gradient extraction/warped-position sampling with one source-gradient extraction and fixed `(px,py)` sampling, scaled by the source camera's positive `fx` and `fy`. Target intensity sampling, Jacobian, solve, update, stopping and acceptance are unchanged. A diagnostic unit test was added in the copy to report exact errors on analytic synthetic pairs. The copied crate's first `ffi.rs` snapshot was truncated during a concurrent edit; it was replaced by the complete shared `engine/src/ffi.rs` before the passing runs.

Using Rust 1.99.1 with `RUSTUP_HOME=/workspace/scratch/a2ee55373e22/toolchain/rustup` and `CARGO_HOME=/workspace/scratch/a2ee55373e22/toolchain/cargo`, the comparison test produced:

| Analytic pair | Target-gradient baseline | Frozen source-gradient experiment |
|---|---:|---:|
| Pure roll, truth 0.012 rad | accepted; residual rotation error 0.007419497709611596 rad | accepted; residual rotation error 0.0074695464447904975 rad |
| Mixed axes `(0.009,-0.007,0.012)` rad, truth angle 0.016575708 rad | rejected (`None`) | rejected (`None`) |

For pure roll, the frozen-source variant is 0.0000500487351789015 rad worse in residual error (about 0.68% relative to baseline error). Both modes reject the mixed-axis case because the function returns no objective-improving estimate. The repository's existing pure-roll analytic assertion passed under the frozen variant (`analytic_camera_rotation_pair_refines_small_known_rotation`); this new mixed-axis diagnostic is an additional synthetic fixture, not an existing repository test. These are narrow math fixtures, not native image parity or a reason to change the production solver. The result is inconclusive for a port: source-gradient behavior is slightly worse on the pure-roll fixture and does not rescue the mixed-axis fixture.

## Files and limits

- Restored ELF: `research/native/liblightcycle.so`
- Stop-loop oracle: `research/native/tools/rotational_flow/unicorn_stop_probe.py`
- Direct Rodrigues oracle: `research/native/tools/rotational_flow/fd9ac_probe.py`
- Private probe source branch: `Persie0/decompile:research/photosphere-160-162`, directory `tools/photosphere/checkpoint168/`

The checkpoint 173/177 note files were not restored into this workspace; root later fetched them from the private branch at `docs/photosphere/google-camera-photosphere-checkpoint-173-flow-stop-and-sampling.md` and `docs/photosphere/google-camera-photosphere-checkpoint-177-port-and-oracle-results.md`. These results do not prove full source image sampling parity, image-pipeline equality, or Android device output parity. The stop-loop script intentionally stubs the numerical and image methods. The direct Rodrigues probe uses a narrowly hooked `sincosf` call and does not independently execute a full coordinator iteration with native images.

Addresses in this report are raw ELF virtual addresses. Prior Ghidra exports use a `0x100000` image-base rebase, so add that offset when comparing function names/addresses across raw ELF and Ghidra output.

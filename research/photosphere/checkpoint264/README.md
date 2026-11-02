# Checkpoint 264 — execute original native SVD and capture first return

## Purpose

Continue the **same original ARM64** path verified in checkpoint263:
two independently extracted shifted images, 25 native descriptor matches,
25 pairs of native world rays, and the first accepted sampled pair
`[0,24]` with **explicitly injected test-only** libc `rand()` values.

The earlier checkpoint stopped at genuine native SVD entry `0x31082c`
and archived its 3×3 binary32 covariance. This checkpoint records the
**actual LR in x30**, lets the **original ELF SVD run unmodified**,
then stops the first time that original return address is reached. It
captures the original input and return argument registers, complete 88-byte U/V/singular-value/status output and
input memory windows, and caller stack. It stops **before** the native
candidate determinant correction, scoring, support selection or refit.

No host SVD shortcut is provided. If the original native routine cannot
return in the bounded emulator, the CI check must fail; the absence of
a return is **not** evidence of parity.

## Commands

Run only in public `Persie0/Playground` CI after pinning this
research branch's exact commit SHA, not in private repository actions.

```bash
python3 -m pip install -r research/photosphere/checkpoint218/requirements.txt
# Place the original pinned liblightcycle.so under research/native after
# verifying the APK and ELF SHA256 values from checkpoint263.
python3 research/photosphere/checkpoint264/native_original_svd_return.py \
  > checkpoint264-original.log 2> checkpoint264-original.stderr
python3 research/photosphere/checkpoint264/validate_original_svd_return.py \
  checkpoint264-original.log
```

The original APK SHA256 must equal
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`,
and the ELF must equal
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Evidence fields

- `native_original_two_pair_svd_entry.registers.x30`: original caller return PC
- `native_original_two_pair_svd_entry.x1_96_bytes_hex`: original SVD input
- `native_original_two_pair_svd_entry.native_original_svd_return.pc`:
  first observed original return PC
- `x0_full_svd_88_bytes_hex`: complete native U(9), V(9), three singular
  values (binary32), and trailing native u32 status
- `x0_output_48_bytes_hex`, `x1_after_96_bytes_hex`, and
  `sp_after_512_bytes_hex`: additional native memory snapshots on return
- The validator compares input covariance bit-for-bit against checkpoint263
  and checks successful SVD status and finite orthonormal factor columns.

The control 96×72 frame has only five matches and must never enter
this native estimator/SVD path.

## Limits

This executes in Unicorn with a controlled `rand()` stream, synthetic
grayscale frames and identity pose, and previously declared host-libm/
single-thread mutex hooks. It does **not** establish Bionic RNG parity,
device calibration, SVD-to-Rust bit-exactness, winning RANSAC model,
support mask, refit or panorama parity. Those require independently
compared output values from a successful original run.

## Original ARM64 result

[Public Playground run #41371734458](https://github.com/Persie0/Playground/actions/runs/41371734458) **passed**
the original APK and ELF SHA checks, complete native two-image extraction,
25-match RANSAC sample with controlled [0,24] indices, original SVD execution
and return, and full 88-byte output validation.

The original native solver entered at `0x31082c` and returned to its caller
at `0x30fee4`. Status is **0**; all 9 U, 9 V and 3 singular floats are finite,
the singular values are descending, and both factor matrices satisfy the
orthonormality checks. The original SVD input matches the checkpoint263
covariance **bit for bit**. The 5-match control did not call the solver.

The exact 22 native u32 output words are preserved in
`native-original-svd-return-compact.json`, with source run and compiler
provenance. This proves the **original SVD call returned**, not that
production Rust factors or later model selection are equal.


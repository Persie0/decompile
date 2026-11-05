# Checkpoint 325 — native FOV estimator registration-result gate

Source: original Google Camera 8.8.225.510547499.09
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Whole function survey

`scan_original_attempt.py` decoded **223 original ARM64 instructions**
in the ELF `.eh_frame` FDE `0xf0fc8–0xf1344`, with **26
BL/BLR callsites** and **23 conditional/return/branch instructions**.

- `0xf0fd8`: initializes float output to zero before registration.
- `0xf0fe0`: stores incoming float32 seed at calibrator +0x1a0.
- `0xf1060–0xf1070`: loads original calibrator dimensions
  +0x1a4/+0x1a8 and calls linear-camera setup `0x331344`.
- `0xf10c4`: calls native registration `0xf1d48`.
- `0xf10cc`: tests bit 0 of native registration success and bypasses
  the result gate if registration failed.
- `0xf10e8`: invokes vector collection `0x318770`;
  the resulting pair status vector begin/end arrives at
  `[SP+0x18]`/`[SP+0x20]`.
- `0xf10f4`: derives the pair record count with a shift by 7,
  hence **128 bytes per record**.
- `0xf1100` and `0xf1120`: read the first and successive
  `uint32` status values at offset **+0x40** of each record.
  The first nonzero status enters diagnostic logging. The
  reported failed record index is zero-based.
- `0xf114c–0xf116c`: if there are no failing records, calls
  model vtable methods +0x20/+0x40 and writes the latter's
  float32 result to the caller's FOV output pointer.
- `0xf1174`: inverts a local status flag for successful return.
  The failed-record path enters diagnostics at `0xf1298`
  or `0xf12a0`, then rejoins cleanup.

## Source-executed original record checks

`native_original_pair_status_gate.py` executes the **unmodified
original instructions** from `0xf10ec` through the branch
decision with an original SHA-pinned machine-code oracle.

Controlled experiment:

- **11 scenarios** covering zero, one, two, three and four
  128-byte records, including failed first, middle and last
  records; **17 exact original opcode checks**.
- Synthetic pair memory is initialized with aligned `uint32`
  status values at each record's +0x40.
- On all-zero input, source executes both virtual method
  callsites `0xf115c` and `0xf1168` (RET-only synthetic
  method entries). The latter returns test `f32=72.25`;
  original `STR S0,[X19]` writes its exact IEEE754 bits
  to the output pointer before reaching `0xf1178`.
- On any nonzero status, source selects the **first failed
  record index** and reaches `0xf12a0`, *without* calling
  either virtual method.
- A zero-record input reaches the getter, **conditional on
  the earlier registration call having succeeded**. No
  conclusion about actual zero-image registration is drawn.

**Not executed**: the original registration solver
`0xf1d48`, the vector collector `0x318770`, the
actual camera model getter, diagnostic logging, original
cleanup, a complete FOV estimate or a phone device run.
These are isolated status/ABI branch experiments, not
end-to-end numerical calibration.

## Rust application mapping

The production app already used an adjacent-pair calibration
gate. `src/native_fov_pair_gate.rs` now carries the
source-verified **first nonzero status** logic, and the
actual Rust calibration path calls it using abstract
adjacent-pair status values (0 aligned, 1 unaligned).
This preserves existing acceptance behavior while returning
`first_failed_pair_index` on a rejected calibration seed.

Those Rust statuses are **not** native 128-byte records;
the original registration producer and camera-model estimator
remain different and are still numerical parity gaps.

CI executes only in public `Persie0/Playground`, with
private repository read-only checkout using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

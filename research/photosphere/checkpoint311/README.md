# Checkpoint 311 — original circular angular filtering, bounded native execution

## Source and original function ownership

Pinned original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Original line geometry helper `0x3145c8–0x3148b8` iterates through
angular bins. At original `0x314668–0x3146a0`, the original
unmodified ARM64 instructions perform:

1. `SCVTF s0,w23`, `FADD s0,s0,s11` with original `s11 = 0.5f`.
2. `FMUL s0,s0,[x22+0x14]` (single-precision bin step).
3. `FADD s0,s0,s1` where original `s1 = -π`, bits `0xc0490fdb`.
4. `FABD s0,s0,s9` (difference to target phase, absolute).
5. `BL 0x3fbf70` — confirmed in original `.rela.plt` as **`fmodf`**,
   modulus from `s10 = 2π`, bits `0x40c90fdb`.
6. `FSUB s1,s10,s0`; `FCMP s1,s0`; `FCSEL s0,s1,s0,mi`:
   choose the shorter circular difference between **remainder** and
   **2π − remainder** (with source's f32 arithmetic).
7. `FCMP s0,s8`; `B.GT 0x314658` when **strictly above**
   tolerance. Otherwise fall through to `0x3146a4`, then
   `BL 0x313524` for the affine coordinate-to-index lookup
   ported in checkpoint310.

Equality **qualifies**: source uses `B.GT`, not `B.GE`.
The original 2π and −π constants are source-bit-pinned, not
computed dynamically using another runtime's trigonometric functions.

## Executed ARM64 and evidence

`verify_original_angular_filter.py` checks 21 source-exact ARM64
instructions, the original `fmodf` imported PLT and
`.eh_frame` function ownership (8,546 FDEs).

`native_original_angular_filter.py` genuinely executes the original
ARM64 `SCVTF`, `FADD`, `FMUL`, `FABD`, `BL`, `FSUB`,
`FCMP`, `FCSEL` and conditional branch on 20 controlled test
inputs. Its only intervention is **a RET-only stub at the imported
`fmodf` PLT**, which supplies a declared synthetic nonnegative
single-precision remainder rather than calling the Android libc.

The oracle records exact original float32 bits for the pre-`fmodf`
argument, divisor and post-`fmodf` shorter arc, plus the original
branch target and every executed original PC. Cases cover near-zero,
nonzero angle, 2π wrap, exact-boundary equality, π, negative
target angle, negative tolerance, and selected bin indices.
The source output is freshly regenerated and compared to the
checked-in Rust fixture in the public Playground workflow.

## Rust boundary and remaining uncertainty

The companion PhotosphereCleanroom
`native_line_angular_filter_with_remainder` precisely reproduces
the *source-confirmed finite pre-/post-`fmodf` f32 operations*,
with an **explicitly supplied** remainder. It neither emulates nor
calls the original Android libc `fmodf`, and rejects invalid
synthetic/nonfinite inputs rather than claiming unsupported parity.
The helper is isolated, not called by production stitching.

The complete 0x3145c8 vector/population loop, Android Bionic
`fmodf` numerical behavior on actual devices, original
process-global Bionic `rand/srand` state, other-thread
interleaving, camera capture/intrinsics, seam provenance and
final pixel parity remain **unverified**. The 20 tests do not
establish full numerical or output parity.

All GitHub Actions exclusively in **public `Persie0/Playground`**.
Read-only private source checkout:
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private Actions.

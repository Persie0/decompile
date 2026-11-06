# Checkpoint 332 — original registration-success handoff to FOV pair collection

## Source original and scope

Pinned Google Camera 8.8.225.510547499.09 ARM64
liblightcycle.so SHA256:
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

[Public Playground disassembly run #42234232063](https://github.com/Persie0/Playground/actions/runs/42234232063)
passed source-original ownership survey over the original FOV
estimator (`0xf0fc8–0xf1344`), registration function
(`0xf1d48–0xf213c`), collector (`0x318770–0x318990`),
alignment finalizer and model update functions.

## Exact pair-record vector owner

The original FOV estimator (`0xf0fc8`) allocates a
`0x1d0`-byte stack frame, initializes `X21=SP+0xd0` at
`0xf0ff8` and zeroes the **three 64-bit vector header words**
at original `X21+0x48` (`0xf103c–0xf1058` clears the
surrounding object state; subsequent setup initializes members).

At `0xf10b0` it passes `X0=SP+0xb0` as the registration
configuration object to `0xf1d48`. Consequently the original
pair-vector header read by the collector is simultaneously:

- FOV estimator's **`X21 + 0x48` = estimator SP+0x118**;
- registration config's **`X0 + 0x68` = estimator SP+0x118**.

This is **one and the same native memory address**, not two
independently reconstructed or copied record vectors.

After registration returns, source instructions:

~~~asm
0xf10c8  mov w20, wzr
0xf10cc  tbz w0, #0, #0xf11e0   ; failed registration skips collector
0xf10d0  add x0, x21, #0x48     ; actual 128-byte input pair vector
0xf10d4  add x3, sp, #0x18     ; output vector header
0xf10d8  mov w1, wzr           ; request image index 0
0xf10dc  mov w2, #1            ; selected-record constructor flag
0xf10e0  stp xzr, xzr, [sp, #0x18]
0xf10e4  str xzr, [sp, #0x28]
0xf10e8  bl #0x318770
0xf10ec  ldp x9, x8, [sp, #0x18]
~~~

Original `0x318770` scans the 128-byte **input** records,
selects matching endpoint 0, constructs the **output** records,
then the unmodified acceptance gate checks every selected
u32 status at offset `+0x40`. An upstream registration result
with bit zero **clear** skips both collector and gate. An upstream
result with bit zero **set** invokes the collector even if the
test-provided pair vector is empty. That last synthetic case
does not prove a real registration can succeed without any
produced pair records.

The producer that **populates** the shared original
`SP+0x118` input vector remains unverified. Finding the
vector's consumer address is necessary but not sufficient
to identify the producer or the numerical calibration result.

## Original ARM64 executable replay

[Public Playground run #42234947197](https://github.com/Persie0/Playground/actions/runs/42234947197)
**passed 16/16 source execution scenarios and 12 opcode pins**.

The harness at
`research/photosphere/checkpoint332/native_original_registration_to_collector.py`
starts **at original `0xf10c8`**, after the native registration
function returned. A test injects the registration W0 return
and an actual native-memory vector of synthetic 128-byte pair
records into the original source's configuration header slot.

On successful registration bit, **original machine instructions**
run continuously from `0xf10c8` through:

1. original caller `0xf10d0–0xf10e8`;
2. original complete collector `0x318770`;
3. original selection helper `0x3170a4`;
4. original record constructor `0x1246e8` and grower
   `0x318b28`, when an allocation is required;
5. original status check `0xf10ec–0xf1174` applied to
   the **same memory output by the original collector**.

The original code stops at:

| Outcome | Original boundary | FOV stub output |
| --- | --- | --- |
| Registration W0 bit 0 clear | `0xf11e0` | 0 |
| Registration W0 bit 0 set, all selected u32 statuses zero | `0xf1178` | `0x42908000` (synthetic float32 72.25) |
| Registration W0 bit 0 set, first selected status nonzero | `0xf12a0` | 0 |

The 16 cases cover even/high-bit statuses, successful
noncanonical returns, no pairs, single and several pairs,
first/last nonzero status, high-bit status preserved, and
unmatched pairs ignored. On failed registration the original
collector is never called, even when test records have a
passing or failing status.

**Test-only external stubs:** original collector's heap
allocation, free, memcpy, string/nested-vector member helpers,
and FOV virtual getter. Test inputs deliberately leave
opaque pair members empty. Actual original registration
and Ceres solver, original record writer, real camera
getters and Android device pixels are NOT executed.

The earlier discarded replay failed because a first-registered
Unicorn code hook stopped at the gate boundary before the
new observer could record the stop event. The harness was
corrected to reuse the existing hook's genuine source
stop PC; **run #42234947197 passed**.

## Rust companion

The companion `PhotosphereCleanroom` module
`src/native_fov_postregistration.rs` reproduces the
short-circuit branch and calls the existing verified
`native_fov_collect_records_and_gate` with original
requested image index **0** and initial capacity **0**.
It preserves full 32-bit statuses, selected input order,
source stop PCs, and acceptance getter-call counts.
A 16-case original-execution fixture and Rust tests
enforce this behavior, including skipping malformed
records on failed registration.

This isolated model is NOT connected to live production
FOV calibration and **must not** be used to claim full
numerical or pixel parity.

## Next target

Trace the actual source memory writer of the shared
configuration+0x68 pair vector. Determine whether original
`AlignmentEstimator::AddImage`, finalizer `0x11e87c`,
camera update `0x11ec84`, or their callees allocate/write
the 128-byte input status fields. Do not infer a direct
writer only from the current collector and consumer proof.

All Actions run exclusively in **public Persie0/Playground**;
private repositories use read-only checkout with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

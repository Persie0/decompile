# Photo Sphere checkpoint447 — original source-native point cost-data payload

## Verified inputs

The original GCam 8.8.225 ARM64 ELF is checksum-pinned at `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Checkpoint446 [public Playground #43330407859](https://github.com/Persie0/Playground/actions/runs/43330407859) verified, in one four-image native VM, original matcher-owned 28-byte point-row counts `[25,15,16,11,0,19]` and statuses `[0,0,0,0,2,0]`, 15 source native LinearCamera getters, original options init `0x11ed50/0x11ed64..0x11ed8c`, original solver prologue `0x1287e4` storing a declared test input X2 options owner, five source-executed `0x128e3c` W0 selector reads naturally returning 1, original Huber `0x128e40 BL 0x129e80` returning native `HuberLoss(35)` pointers at `0x128e44`, and four original finalizer FOV deep copies. Source images are synthetic test-shifted pixel buffers; these results are not original Android camera capture parity.

## Original point-cost ABI and source bytes

The standalone exact-ELF [public Playground opcode scan #43332864976](https://github.com/Persie0/Playground/actions/runs/43332864976) passed after correcting an inherited logfile display name in [public PR #39](https://github.com/Persie0/Playground/pull/39). The original source instructions are:

```text
0x128e44    mov   x26, x0          source-native loss object pointer
0x128e48    mov   w0, #0x28        request 40-byte cost-data buffer
0x128e4c    bl    #0x3f19f4       original allocator call boundary
0x128e50    movi  v1.2d, #0
0x128e54    add   x8, x28, x25    first source-owned 28-byte matcher row
0x128e58    mov   x27, x0         newly allocated native cost-data buffer
0x128e5c    ldr   s0, [x8,#0x18]  original record weight/scale at +24
0x128e60    stp   q1, q1, [x0]
0x128e64    ldr   d1, [x8]        first 2 source f32 coordinates
0x128e68    fcvtl v1.2d, v1.2s   widen f32 pair to f64
0x128e6c    str   q1, [x0]
0x128e70    ldr   d1, [x8,#8]     second 2 source f32 coordinates
0x128e74    str   s0, [x0,#0x20] preserve original f32 scale
0x128e78    fcvtl v1.2d, v1.2s   widen second f32 pair
0x128e7c    str   q1, [x0,#0x10]
0x128e80    mov   w0, #0x38       STOP BEFORE this second cost-functor allocation
0x128e84    bl    #0x3f19f4       56-byte owner, NOT EXECUTED in checkpoint447
```

Thus the **first 36 bytes** of this allocated 40-byte cost-data block are exactly four native-widened binary64 coordinates followed by **one unmodified binary32 observation scale**. The final padding bytes at offsets 36..39 are not assumed zero or part of cost semantics. This is **original numeric payload initialization**, not Ceres residual evaluation.

## New same-original-VM execution

Opt in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_COST447=1`. This enables checkpoint446 source-native options, the original solver handoff, checkpoint445 original Huber constructor, checkpoint444 point setup, checkpoint443 nonempty point branch, checkpoint442 native camera getters, checkpoint441 source status gate, and original graph/postgraph/FOV copy.

For **each of the five real status-zero matcher pairs**, immediately after original ARM64 Huber factory returned at PC `0x128e44`:

1. Continue from exactly the **original CPU state**, without restoring source-register values, editing any source 28-byte observation, or inserting synthetic 28/36-byte rows.
2. Execute the original point-data producer instructions through `0x128e7c`, including original `0x128e4c` allocation call and its host-backed mapped malloc boundary. Require **one** allocator entry at `0x3f19f4`, original `X26` preserving the native loss pointer, `X27` equal to the actual 40-byte allocator return pointer, and exact instruction order.
3. Stop *before executing* `0x128e80` and the later 56-byte cost-functor allocation/constructor. For the source-owned **first row of each pair**, compare the native produced 36-byte payload byte-for-byte against independently widened Python `struct.pack('<4d',*struct.unpack('<4f',source_record[:16])) + source_record[24:28]`. This is only a test oracle; it **never writes computed values to VM memory**.
4. Require the original matcher-owned point vector SHA256 and first 28-byte row bytes unchanged, all six source statuses, source-owned camera/provider object bytes, five native Huber losses, and four source-native finalizer FOV deep copies. The source status2 pair 1→3 remains excluded at every solver/point stage.
5. Record actual native cost-data allocation and produced f64 bytes, exact original PC sequence, first 28-byte row ownership, and explicit `source_original_next_cost_functor_allocation_not_executed=True`. Do not call the Ceres residual evaluator/gradient or any unbounded registration/solve path.

**ABI limits:** The source-native options record is created by original ARM64 code, and W0 is obtained naturally, but the options X2 pointer is an explicit test-supplied inter-window input to original native prologue `0x1287e4`. The model sample table pointer remains an explicit bounded test input. The original import `sin` is host substituted. The original allocator ABI is executed using the fixture's mapped allocator handler rather than an Android Bionic runtime. Source cost **payload** parity alone does not prove original 56-byte Ceres AutoDiffCostFunction initialization, Problem registration, optimization, seam provenance, or device pixels.

## Validation and next work

Only the public `Persie0/Playground` repository may run Actions, with exact-SHA private code checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` before execution; delete both proprietary binary files before uploading source-only observations.

**Next frontier:** After `0x128e80`, trace the 56-byte original cost-functor owner allocation at `0x128e84`, original constructor `0x12e2fc` and ownership/registration at `0x128e90..` without confusing registration with Ceres numerical evaluation. Continue source-native ABI evidence before proposing production PhotosphereRust changes.

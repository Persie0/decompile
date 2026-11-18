# Photosphere checkpoint484 — second original 40-byte Ceres point cost-data payload

## Proven predecessor

[Checkpoint483](../checkpoint483/README.md) passed [public Playground run #44373470926](https://github.com/Persie0/Playground/actions/runs/44373470926), executing original GCam 8.8.225 ARM64 `0x128e40 BL #0x129e80` after the first source-native Ceres residual registration. The source-native factory used unmodified W0=1 from the original saved options record, requested a 24-byte allocation, and returned a genuine native **HuberLoss(35)** object with three 8-byte fields: original vptr `0x3fe228`, delta 35.0 and delta² 1225.0. The first Ceres cost/loss ownership trees (count one each), four registered parameter owners and first residual/vector remained unchanged. Original Android malloc/free are still host-substituted in this bounded VM.

Checkpoint482 had also proved original `0x128e1c ADD X25,X25,#0x1c`, advancing the matcher point cursor by **28 bytes** after the first point observation. Checkpoint484 now continues that *same* live ARM64 VM at `0x128e44` to verify the **next original 28-byte matcher observation** is read and converted into cost data.

## Source ARM64 and verifiable state

The native code `research/photosphere/checkpoint484/live_second_point_cost_data.py` executes original caller `0x128e44..0x128e7c`, including original `0x128e4c BL #0x3f19f4` via the **pre-existing** VM host malloc substitute; it stops *before* `0x128e80 MOV W0,#0x38` and the subsequent unverified **56-byte owner allocation**.

The source sequence is pinned from the earlier original ELF [checkpoint447](../checkpoint447/README.md):

```text
0x128e44 mov   x26,x0          retain original 24-byte HuberLoss pointer
0x128e48 mov   w0,#0x28        original cost-data allocation request, 40 bytes
0x128e4c bl    #0x3f19f4      source caller BL; host malloc substitute
0x128e50 movi  v1.2d,#0
0x128e54 add   x8,x28,x25     source next 28-byte matcher row after cursor +28
0x128e58 mov   x27,x0         native 40-byte cost-data buffer
0x128e5c ldr   s0,[x8,#0x18] source original f32 weight/scale at row+24
0x128e60 stp   q1,q1,[x0]     initialize first 32 bytes by source ARM64
0x128e64 ldr   d1,[x8]
0x128e68 fcvtl v1.2d,v1.2s   convert first pair of f32 coordinates to f64
0x128e6c str   q1,[x0]
0x128e70 ldr   d1,[x8,#8]
0x128e74 str   s0,[x0,#0x20] preserve original row f32 scale
0x128e78 fcvtl v1.2d,v1.2s
0x128e7c str   q1,[x0,#0x10]
0x128e80 mov   w0,#0x38       STOP before 56-byte owner allocation
```

The test oracle reads, but **never writes**, the original 28-byte row at the verified `X28+X25` native pointer after the first residual's 28-byte increment. It independently constructs `struct.pack("<4d",*struct.unpack("<4f",row[:16])) + row[24:28]`, and requires the *actual native ARM64 output* to match those **36 bytes** exactly in the newly allocated 40-byte block. The remaining 4 bytes of padding are recorded, but not assigned numerical semantics. The original requested allocation must be 40 bytes as captured **at the source BL** before the host hook; the resulting pointer is separately captured after substitution.

The source-owned first and second HuberLoss objects, first black Ceres cost-function ownership node, first black Huber-loss ownership node, four registered parameter owners and first residual/vector, and original matcher-owned 28-byte record and earlier camera/point/cost/provider predecessors must all remain byte-for-byte preserved. The native source writes and exact PC trace are recorded. **No second residual registration, 56-byte owner creation, Ceres optimizer or native Android heap behavior is claimed.**

## Public validation

Use **public `Persie0/Playground` Actions only**, never private repository Actions. Perform a read-only exact-commit checkout of `Persie0/decompile` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify the original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Check compilation, native source provenance, Ceres predecessor invariants and 36-byte exact f32→f64 payload before removing original binaries and uploading source-only diagnostics. Merge only after the pinned native CI passes.

The native second point cost-data payload should not be mistaken for completed registration of a second Ceres residual, native Ceres numeric cost/evaluation, exposure-uniformity matching, blending or final panorama pixel parity. PhotosphereRust requires evidence of an app-visible parity improvement before porting internal Ceres object construction.


## Public source-native validation — 18 November 2026

[Public Playground run #44404651030](https://github.com/Persie0/Playground/actions/runs/44404651030) **PASSED every stage**, including read-only exact private source commit `88b10f77bba22683909bd3d9dc5dc708eb217ca7`, original GCam 8.8.225 APK and ARM64 ELF SHA256, Python source compilation, original `free` PLT import resolution, full 474–483 source-native predecessors, original second point 40-byte buffer construction, proprietary binary cleanup and source-only artifact upload. Only the public `Playground` repository ran Actions. The original native numerical writer executed without source memory injection.

The original ARM64 input was the **next original matcher point record** at fixture address `0x7822e21c`, with source X25 cursor `0x1c` (28 bytes). The 28 bytes of the native-owned observation were:

```text
000074420000044200007042000004420000000001000000085c583f
```

The original first four source `f32` values decode to `[61.0,33.0,60.0,33.0]`. The original source scale's `f32` bit pattern at source row `+0x18` is `0x3f585c08`. The exact native cost-data allocation request, read from original source PC `0x128e4c` before the preinstalled host allocator substitutes the call, was **40 bytes**. That malloc substitute returned fixture pointer `0x7829e0b0`.

Source ARM64 `0x128e60` initialized the first 32 bytes of the allocated block to zero, `0x128e6c` wrote the first two widened f64s, `0x128e74` preserved the original 4-byte f32 scale at offset `+0x20`, and `0x128e7c` wrote the second two widened f64s. Native source writes to the new 40-byte block alone were:

```text
0x128e60  +0x00/+0x08/+0x10/+0x18  four x 8B zero stores
0x128e6c  +0x00 8B 0x404e800000000000  61.0 f64
0x128e6c  +0x08 8B 0x4040800000000000  33.0 f64
0x128e74  +0x20 4B 0x3f585c08        original f32 scale
0x128e7c  +0x10 8B 0x404e000000000000  60.0 f64
0x128e7c  +0x18 8B 0x4040800000000000  33.0 f64
```

The **36 meaningful bytes** from original native ARM64 match the independent f32→f64 test oracle exactly:

```text
0000000000804e4000000000008040400000000000004e400000000000804040085c583f
```

The full native allocated 40-byte block ended in four zero padding bytes in this fixture (`00000000`), **without assigning meaning to padding or assuming it universally initializes to zero**. The source record SHA256 is `52f443eddd27177292028d6845fafede607ea3cd76e8c4b5dd6ad9f9593adf51`.

The original source executed 16 instructions/entry events including the existing malloc substitute, and stopped at the unexecuted `0x128e80 MOV W0,#0x38` before the **next 56-byte point-cost owner**. The first native black Ceres cost/Huber ownership trees both remain count 1, the earlier four parameter owners/native tree nodes, single registered residual/vector, original matcher row, source camera/matcher/provider predecessors, original point/cost/loss objects and newly allocated 24-byte `HuberLoss(35)` remain unmodified. **Protected-source writes: none.**

**Next checkpoint485:** run original `0x128e80 MOV W0,#0x38; 0x128e84 BL #0x3f19f4`, native 56-byte AutoDiff point-cost owner construction at `0x12e2fc..0x12e314`, return `0x128e90`, and verify original vptr/fields while protecting this second point's native 40-byte buffer and both first ownership trees. Earlier checkpoint448 confirmed this constructor on the first-row, bounded five-pair path; it has **not yet** been executed after the first Ceres residual in this continuous chain. Later wiring at `0x128e90` still requires stack provenance and cannot be guessed from the Ceres vptr. Full Ceres optimizer, Android `malloc/free`, exposure normalization, seam/blender and panorama pixel parity are unverified.

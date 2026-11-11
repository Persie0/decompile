# Photo Sphere checkpoint434 — original high-level matcher temporary pair constructor

## Source-original high-level matcher output-owner producer

Google Camera 8.8.225 ARM64 native `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

[Public Playground original static ELF scan #43059756862](https://github.com/Persie0/Playground/actions/runs/43059756862) passed the source-highlevel disassembly and recorded exact original ARM64 instructions and unwind-controlled source ranges. The original AddImage caller and high-level source matcher form a concrete pointer flow:

```asm
0x11db78  ldr x7, [sp, #0x28]  ; load AddImage caller's pair-output argument
0x11db88  bl  0x120600        ; actual original high-level matcher
0x120624  mov x23, x7         ; retain actual native output vector receiver
...
0x120984  add x0, sp, #0xe0   ; temporary native 128-byte pair record
0x120988  add x3, sp, #0x160  ; native original rotation source
0x12098c  mov w1, w28         ; previous candidate image index
0x120990  mov w2, w27         ; current image index
0x120998  bl  0x316d94       ; distinct native temporary-pair constructor
0x12099c  add x1, sp, #0xe0  ; source temporary pair record
0x1209a0  mov x0, x23         ; original vector owner
0x1209a4  bl  0x3171cc       ; native 128-byte record vector append
...
0x120eb8  ldr x10, [x23, #8] ; original vector end
0x120ec4  sub x0, x10, #0x80  ; owner of last appended 128-byte pair
0x120edc  bl  0x122384       ; native 28-byte point-row append
```

This is a stronger original-source explanation than the checkpoint433 negative raw-register comparison. The later native accepted pair owner is **indirectly obtained from X7's output vector, via the last 128-byte element**. It is not expected to equal X7 itself. Note that the original second constructor at `0x316e24` (used in earlier synthetic registration pair records) is a **different** function and must not be conflated with `0x316d94`.

### Original initial status is 10, not 0

Source-original pinned `0x316d94` disassembly (archived in the public #43061234114 source-only static artifact) establishes the native temporary-pair constructor:

```asm
0x316da0  mov w8, #0xa
0x316dc4  stp w8, w1, [x0, #0x40]  ; status=10, endpoint_a=w1
0x316dc8  str w2, [x0, #0x48]      ; endpoint_b=w2
0x316dcc  stp q0, q0, [x0, #0x50] ; zero-initialize point-row owner
```

The native `0x3171cc` vector append then advances its vector end by 128 bytes:

```asm
0x3171e8  ldp x20, x8, [x0, #8]
0x317200  add x8, x20, #0x80
0x317208  str x8, [x19, #8]
```

Both accepted original matcher-owned pair records are source-observed as status0 **before** their first 28-byte point row (checkpoint432). Therefore their status transitions **from constructor-assigned 10 to pre-first-row 0** somewhere after construction. Static source alone does not yet prove the mutation instruction, or whether the vector append copies status10 unchanged. The updated checkpoint434 dynamic probe separately watches the actual temporary and appended pair status words and their native write PCs; it does not assume constructor output status0.

## Native dynamic execution and boundary

The companion opt-in original four-image native probe `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CONSTRUCTOR434=1` continues all prior original fourth-image source execution, including checkpoint432 owner.status observation. It captures each source-native `0x316d94` constructor entry and return status, original native memory-write PCs to the *temporary* pair's `status+0x40`, original `0x3171cc` append return, and the exact vector-end-minus-128 owner later passed to `0x122384`.

This is **real original ARM64 code executed in Unicorn** with test-controlled imported `rand()` values. No register, source graph memory, status or control-flow patch is introduced by checkpoint434. Imported Bionic services and native image input are synthetic; no original global Ceres optimization, production camera capture or final panorama pixels execute.

The corrected [public Playground original native replay #43064077192](https://github.com/Persie0/Playground/actions/runs/43064077192) **PASSED** (earlier attempts #43061234114 and #43062975345 did not pass). It verified the pinned APK/ELF, static opcode scan, source-original three native matcher paths and the final fourth-image graph exit. Original native memory-write events in the successful run:

| Fourth-image pair | Constructor writer PC | Temp status written | Appended-record writer PC | Appended status transition | Final result |
| --- | --- | ---: | --- | --- | --- |
| `0↔3` | `0x316dc4` | **10** | **`0x120bd4`** | **10 → 0** | original 11 point rows; accepted |
| `1↔3` | `0x316dc4` | **10** | **`0x120b9c`** | **10 → 2** | robust rejection, no accepted graph edge |
| `2↔3` | `0x316dc4` | **10** | **`0x120bd4`** | **10 → 0** | original 19 point rows; accepted |

The temporary constructor's **actual native ARM64 `STP`** sets 10 before the native vector append, and each observed appended-record status write had **before-u32=10**. This proves that the append preserves the temporary status up to the native success/rejection status writer in this original four-image fixture. For accepted pairs, checkpoint432's subsequent first-point-row and high-level return status remained **0**, without any additional status writes. The original fourth AddImage retained both reciprocal native 0↔3 and 2↔3 graph links, traversed `0x11dc18 → 0x11dd64 → 0x11e014`, and returned without running the original relative constructor or global Ceres.

The new status2 branch is evidence for the **source-original rejected 1↔3** pair record in this specific fixture; it is not a universal status taxonomy. Original APK/ELF are deleted before source-only artifacts are archived; private repo checkout is SHA-pinned read-only and all Actions run only in public `Persie0/Playground` with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Remaining parity boundaries

Source-native finalization `0x11e87c`, native graph `0x3172a4`, optimizer wrapper `0x122fcc`, global-focal adjuster `0x1287c0`, Android process-global RNG and pixel output are separate unverified runtime boundaries. The accepted matcher local output-vector record cannot be asserted to have already been copied to the global solver's estimator-owned `+0xf8` pair vector.

# Photo Sphere checkpoint453 — original Ceres 192-byte Problem PImpl, bounded source-native construction

## Original evidence and previous checkpoint

The [public original GCam ARM64 constructor scan #43480299210](https://github.com/Persie0/Playground/actions/runs/43480299210) and extended [public auxiliary-ctor scan #43481030575](https://github.com/Persie0/Playground/actions/runs/43481030575) **passed**, checksum-pinning original Google Camera 8.8.225 APK `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` ARM64 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Only public `Persie0/Playground` Actions ran; the original APK and ELF were deleted before source-only receipts. Research is in `scan_original_problem_internal_ctor.py`.

Checkpoint452 had proven by source opcode analysis that the point-cost call `0x128e04 BL 0x133ba0` enters a two-instruction wrapper (`LDR X0,[X0]; B 0x134720`). The native `0x134720` body checks the four parameter-block sizes and enters residual-registration-like code. But the original Ceres `SP+0x4a0` Problem wrapper/PImpl had **not** been constructed in the bounded fixture. Checkpoint451 [public native run #43365471165](https://github.com/Persie0/Playground/actions/runs/43365471165) still stopped before calling `0x133ba0` on five real matcher-owned status0 pairs, with 86 original 28-byte point observations untouched and native status2 pair skipped.

## Original PImpl constructor path

Source-native Ceres constructor `0x133b48` stores the stack owner pointer at the caller's `SP+0x4a0` **only after returning from the internal constructor**:

```text
0x133b48  stp/str saved registers
0x133b50  mov x19,x0             Problem wrapper address (SP+0x4a0)
0x133b54  mov w0,#0xc0          192-byte PImpl allocation
0x133b58  bl #0x3f19f4
0x133b5c  mov x20,x0            PImpl owner
0x133b60  bl #0x1342ec         original internal PImpl constructor
0x133b64  str x20,[x19]        wrapper pointer attachment (AFTER constructor)
```

Original `0x1342ec..0x134380` has **two further source-native allocations**:

```text
0x1342ec  native stack prologue / PImpl fields initialized
0x13433c  bl #0x3f19f4        original 56-byte auxiliary allocation
0x134340  ... initializes aux56 bytes, null, and internal PImpl pointers
0x134360  mov w0,#0xd8         original 216-byte allocation request
0x134378  bl #0x3f19f4
0x13437c  mov x20,x0            216-byte aux owner
0x134380  bl #0x1399c0        STOP before executing auxiliary initializer
0x134384  stur x20,[x19,#-0x88] (attachment not yet executed)
0x134390  ret                  (not yet executed)
```

The [original source auxiliary scan #43481030575](https://github.com/Persie0/Playground/actions/runs/43481030575) shows `0x1399c0` calls `0x139a30` and tail-branches to `0x17f494`, an additional dependency; **this checkpoint stops before executing `0x1399c0`**. Do not assume fresh uninitialized 216 bytes constitute a usable Ceres object.

## New original same-VM bounded execution

Enable `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES453=1`. This reuses the complete source-native four-image matcher/postgraph fixture and all native verification through checkpoint451.

Within the same existing ARM64 VM, on its existing synthetic fixture solver stack, give the original `0x133b48` entry an explicitly **test-supplied** original caller destination `X0=SP+0x4a0`. Execute the unmodified original native `0x133b48` wrapper constructor, original native `0x1342ec` PImpl constructor, and its original **192**, **56**, **216** byte mapped allocations. Stop at original native `0x1399c0` before executing its unknown helper/tail. No host-written PImpl fields, synthetic internal object layout, or direct register substitution for allocator returns. Observe original requested sizes at **source BL callsites** `0x133b58/0x13433c/0x134378` before the mapped allocator changes `X0`, and separately read the actual source-native returned heap pointers at `0x133b5c/0x134340/0x13437c`. Confirm allocator alignment strides 192 and 64 bytes between the three allocations.

Assert native-generated first 192-byte PImpl field constraints directly grounded in original ARM64 opcodes: `P+0=0x100000001`, `P+8=1`, `P+0xd=0`, `P+0x18=0`, `P+0x20=1`, `P+0x30=P+0x38`, `P+0x38=0`, `P+0x40=0`, `P+0x48..0x67=0`, `P+0x68` binary32 bits `0x3f800000`, `P+0x70` holds native 56-byte allocation pointer, `P+0x78=0`, 56-byte auxiliary object entirely zero, `P+0x80..0x8f=0`, `P+0x90=P+0x98`, `P+0x98=0`, `P+0xa0=0`, `P+0xa8=P+0xb0`, `P+0xb0=0`, `P+0xb8=0`. Original 216-byte pointer owner has been allocated but is **not yet written** to `P+0x28` because the source auxiliary initializer has not returned. Original `SP+0x4a0` wrapper pointer attachment at `0x133b64` also has not executed.

This is an isolated bounded call-entry **on the same existing source-native VM**. It does **not** execute the whole earlier original solver's camera getter/sensor initialization leading to `0x128a44`; the `X0` join is explicitly test-supplied. The tester saves/restores its original CPU context and borrowed test stack/owner entry around this probe, without modifying any newly native-allocated PImpl or aux bytes. Subsequent existing original matcher, five first-point cost-data/HUBER/native 56-byte wrapper/parameter-block size/callsite and FOV checks must still pass and leave original source pairs/cameras unchanged. This bounded constructor probe alone cannot be used to claim any actual Ceres Problem registration.

## Limitations and next step

Original auxiliary initializer `0x1399c0`, its native tail `0x17f494`, subsequent PImpl `P+0x28` pointer store `0x134384`, final wrapper attachment `0x133b64`, real forwarded AddResidualBlock `0x134720`, all 86 observation residual creations, actual Ceres residual/Jacobian computations, complete nonlinear optimization, natural camera capture/exposure and device panorama pixels remain unverified.

**Next:** pin and execute the source `0x17f494` auxiliary continuation and finish the actual source 192-byte Problem constructor, then carry genuine PImpl ownership to `0x133ba0`. Only after all that should original native residual registration be attempted. Do not port speculative cost or solver state to PhotosphereRust.

Run Actions **only public** `Persie0/Playground`, using read-only exact-SHA private `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; source APK and ELF are hash-checked and deleted before source-only artifacts.

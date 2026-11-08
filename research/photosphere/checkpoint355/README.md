# Checkpoint355 — Real original estimator AddImage caller resolved

Source-original Google Camera 8.8.225.510547499.09 ARM64
liblightcycle.so SHA256
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Source APK SHA256
9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Concrete original chain: estimator factory -> wrapper -> AddImage

[Public Playground original provenance #42445528725](https://github.com/Persie0/Playground/actions/runs/42445528725):
**PASSED 30 original ARM64 opcode pins and 1 exact original ELF
R_AARCH64_RELATIVE (type 1027) vtable relocation**.

This resolves the ambiguity left by checkpoint354's 168
generic +0x28 BLR patterns. It proves one actual
source-original virtual callsite with the concrete estimator
as receiver, using original constructor and wrapper source
argument assignments, not matching +0x28 by coincidence.

Source original construction:

    0x10f39c ldr x8,[x0]
    0x10f3a0 ldr x8,[x8,#0x10]
    0x10f3a4 blr x8            ; upstream +0x10 CALLEE unknown
    0x10f3a8 mov x22,x0       ; returned model-source handle
    0x10f3ac mov w0,w24
    0x10f3b0 bl #0x11ccf4     ; real estimator factory thunk
    0x11ccf4 mov x1,xzr
    0x11ccf8 b #0x11c86c     ; real estimator ctor
    0x11c8d0 adrp x8,#0x3fd000
    0x11c8d4 add x8,x8,#0xca0
    0x11c8e0 str x8,[x0]     ; estimator vptr 0x3fdca0
    0x10f3b4 mov x4,x0       ; constructed estimator
    0x10f3c4 mov x3,x22      ; upstream virtual model-source
    0x10f3cc bl #0x11a204    ; wrapper constructor

In source-original wrapper constructor 0x11a204:

    0x11a224 mov x20,x4       ; incoming estimator
    0x11a228 mov x24,x3       ; incoming model-source
    0x11a248 bl #0x3f19f4    ; allocate 0xa0-byte wrapper
    0x11a268 stp x20,xzr,[x0,#0x48]
    0x11a298 str x24,[x0,#0x58]

Destructor source 0x11a52c clears both wrapper+0x48
and wrapper+0x58, reinforcing distinct lifecycle ownership.

The actual source-original wrapper AddImage invocation
in function FDE 0x11be38–0x11bffc:

    0x11bed8 ldr x0,[x20,#0x48]  ; concrete estimator
    0x11bedc add x4,x19,#0x18    ; input 36-byte metadata
    0x11bee0 ldr x3,[x20,#0x58]  ; original model source
    0x11bee4 mov x1,sp
    0x11bee8 mov x2,x19
    0x11beec ldr x8,[x0]
    0x11bef0 ldr x8,[x8,#0x28]
    0x11bef4 blr x8               ; ORIGINAL AddImage 0x11d570

The exact original estimator vptr is 0x3fdca0,
original ELF R_AARCH64_RELATIVE at vptr+0x28
VA 0x3fdcc8 resolves to AddImage 0x11d570.
Thus this is an ACTUAL original AddImage caller,
not just an ABI-shaped virtual call.

The wrapper function 0x11be38 is directly invoked
from source original 0x11b2ac and 0x11b730,
within its original image-input/processing path.
Its upstream model-source producer vptr and real
+0x10 CALLEE at 0x10f3a4 remain unresolved.

## Actual native source execution at AddImage boundary

[Public Playground original native ABI #42445661468](https://github.com/Persie0/Playground/actions/runs/42445661468)
**PASSED 7 synthetic wrapper/estimator/model-source cases**,
8 exact callsite opcode pins, one original ELF
R_AARCH64_RELATIVE relocation and 9 PC hooks per case
(including final AddImage STOP hook).

Unicorn runs actual original 0x11bed8..0x11bef4
instructions from original liblightcycle.so using
the real source-proven estimator vptr 0x3fdca0
and source ELF relocation at 0x3fdcc8->0x11d570
with TEST-SUPPLIED, distinct wrapper/estimator/model
pointer values. It observes original ADDIMAGE
entry 0x11d570 without executing that entry instruction.

For all 7 inputs:
- X0 = exact synthetic original estimator pointer;
- X1 = original native SP;
- X2 = original input record pointer;
- X3 = original model-source pointer from wrapper+0x58;
- X4 = original X2+0x18 36-byte metadata pointer;
- wrapper fields, estimator header and 36-byte metadata
  remain byte-identical (no native caller writes).

The full original wrapper constructor, original upstream
model virtual CALLEE, original AddImage body,
matcher/RANSAC, Ceres and real panorama pixels are not
executed in this probe. It verifies the ORIGINAL caller
and actual source ABI, not real image processing.

## Rust isolated ownership-safe ABI subset

PhotosphereCleanroom adds src/native_addimage_wrapper.rs.
A typed wrapper owns generic estimator/model-source handles,
returns ONLY borrowed X0/X2/X3/X4 equivalents and
the exact 36-byte source metadata subview at record+0x18.
It cannot create a real C++ source class or model child,
nor execute original native callbacks, and never modifies
production stitching or registration.

The source-native fixture has 7 distinct original pointer
case markers, source 8 opcode/9 hook counts and source
30-opcode constructor provenance. Input records less
than 60 bytes fail closed before reading metadata.
This short-record guard is Rust safety behavior,
NOT a claimed native C++ error-code equivalent.

## Remaining specific source targets

Track the runtime object used as X0 at original upstream
0x10f39c, resolve its vptr +0x10 actual CALLEE at
0x10f3a4, then follow returned X22 concrete class
into wrapper+0x58. Identify the X22.vptr+0x10
real AddImage model clone, and returned
X28.vptr+0x10 provider-child creator. Only then
resolve actual child +0x30/+0x28 solver callbacks.
Checkpoint354's existing 11 source-original
preallocated provider appends with test-only
model callbacks remain the next bounded boundary;
no full AddImage entry-to-return is established.

Native full 0x1287c0 solver/Ceres, actual status5→0,
original random sampler/refit, calibration/correction,
seam/provenance and device pixels remain unverified.

All GitHub Actions ONLY in public Persie0/Playground.
All private source/app checkouts SHA-pinned read-only,
token secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. No proprietary APK/ELF
included in artifacts.

# Checkpoint354 — original estimator vtable and AddImage source handoff

Source original: Google Camera 8.8.225.510547499.09 ARM64.
Original ELF SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Original APK SHA256 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Concrete original estimator vtable

[Public original ELF / constructor run #42443927888](https://github.com/Persie0/Playground/actions/runs/42443927888)
PASSED.

Original estimator constructor FDE 0x11c86c–0x11ccf4
allocates a 0x278-byte estimator and writes
original vptr **0x3fdca0**:

    0x11c8d0 adrp x8,#0x3fd000
    0x11c8d4 add  x8,x8,#0xca0
    0x11c8d8 mov  x19,x0
    0x11c8e0 str  x8,[x0]

Original destructor FDE 0x11d2d0–0x11d530 also resets
vptr 0x3fdca0 at 0x11d2e8. The original ELF RELATIVE
vtable relocations prove the exact slot/function rows:

| Offset from 0x3fdca0 | Slot VA | Source function |
|---|---|---|
| +0x00 | 0x3fdca0 | 0x11d2d0 |
| +0x08 | 0x3fdca8 | 0x11d530 |
| +0x10 | 0x3fdcb0 | 0x11d548 |
| +0x18 | 0x3fdcb8 | 0x11d550 |
| +0x20 | 0x3fdcc0 | 0x11d558 |
| **+0x28** | **0x3fdcc8** | **0x11d570 AddImage** |
| +0x30 | 0x3fdcd0 | 0x11e3e4 |
| +0x38 | 0x3fdcd8 | 0x11e86c |
| **+0x40** | **0x3fdce0** | **0x11e87c finalizer** |

This PROVES original source AddImage and finalizer are
virtual methods on the SAME concrete estimator.
The vptr+0x28 AddImage slot is NOT the native provider
object's +0x28 8-byte child-pointer vector.

> **Checkpoint355 update:** The original indirect AddImage caller is now
> source-proven at 0x11bef4, with estimator constructed by
> 0x11ccf4 -> 0x11c86c, passed as X4 to wrapper constructor
> 0x11a204, stored at wrapper+0x48, then invoked through
> concrete estimator vptr 0x3fdca0+0x28. Source X3 is
> the upstream virtual+0x10 output stored at wrapper+0x58.
> See checkpoint355/README.md. The 168 generic candidates
> remain an accurate prior *unresolved* survey, not an
> assertion that the newly traced actual caller is unknown.

## Original AddImage indirect caller survey

[Public direct caller run #42443795034](https://github.com/Persie0/Playground/actions/runs/42443795034)
confirmed ZERO direct BL/B callers in original .text
and one source ELF AddImage relocation at VA 0x3fdcc8.

[Public indirect caller scan #42444084840](https://github.com/Persie0/Playground/actions/runs/42444084840)
verified 14 opcode pins and found **168 generic
vtable+0x28 indirect BLR candidates**. Do NOT infer
a concrete estimator receiver from the numeric +0x28
offset alone. The owning original indirect callsite,
its input X3 concrete class and child vptr are not
identified by this scan.

## Source-original bounded two-stage AddImage execution

[Public original ARM64 two-stage run #42444206431](https://github.com/Persie0/Playground/actions/runs/42444206431)
PASSED 5 cases, 11 append operations, **45 exact
source original opcode pins**, SAME native VM memory.

1. The first bounded original AddImage caller
   0x11d5b4–0x11d5cc loads X3.vptr+0x10 and
   executes original BLR 0x11d5c4. Its CALLEE is
   an explicit TEST-ONLY RET stub supplying a
   synthetic X28 source object. Original
   0x11d5cc MOV X28,X0 executes and the source
   hook stops BEFORE 0x11d5d0 runs.
   Exactly 9 original PC hooks per append,
   including the last hook-only stop PC.
2. The second source-original caller
   0x11d794–0x11d7a8 loads estimator+0x70
   provider, forwards X28 via X1 and original
   X4-derived 36-byte X25 metadata via X2.
   Native 0x11d7a8 BLR dispatches through
   source provider vptr 0x40dc10 +0x60 to
   original full provider append 0x3450dc.
3. That original append source method calls
   X28.vptr+0x10 at 0x345108; this SECOND
   virtual CALLEE is another TEST-ONLY RET
   stub supplying an indexed 8-byte child
   pointer. Source 0x3450dc appends this
   pointer and copies all 36 bytes of metadata
   to the provider's two vector owners
   at +0x28 and +0x10, respectively,
   checks source vector lengths and invokes
   a THIRD TEST-only config count virtual.
   Original normal return at 0x34532c
   rejoins AddImage; source hook stops
   BEFORE 0x11d7ac executes.
   Exactly 66 source PC hooks per append,
   including the final stop PC.

The test-supplied 8-byte pointers and 36-byte
metadata inputs match all 11 source-original
outcomes exactly; previous rows and native
vector headers remain unchanged.
Capacities PREALLOCATED 5 elements.
Real C++ vector growth/allocator NOT executed.
Original full AddImage body entry-to-return
NOT executed, nor the estimator constructor
in this joined VM (vptr test-supplied from
verified source constructor).

## Safe Rust compatibility subset

PhotosphereCleanroom adds src/native_addimage_source.rs
with exact source estimator AddImage/finalizer
virtual method lookup and test-only bounded
two-stage handoff to the checkpoint353
source-backed provider append state.
Fixture tests/fixtures/native_original_addimage_source_354.json
contains 5 native cases / 11 verified pointer
and metadata outcomes, with 9/66 PC hook counts,
45 source opcode pins and strict unknown classes.
Three focused Rust tests validate provenance,
source byte-for-byte matching and typed fail-closed
capacity/configuration guards.

Real X3+0x10 and X28+0x10 CALLEES, actual child
constructor and child +0x30/+0x28 vtable methods,
full native solver/Ceres, matching/RANSAC,
status5→0 transitions and Android device
pixel-level parity remain UNVERIFIED.
No production stitching/calibration changes.

All GitHub Actions ONLY in public Persie0/Playground.
Private repo checkout SHA-pinned, read-only via
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. No proprietary APK/ELF
archived.

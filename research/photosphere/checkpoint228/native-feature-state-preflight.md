# Checkpoint 228 — original AddImage feature-record and vector preflight

## Goal and method

Checkpoint227 verified actual execution of `AlignmentEstimator::AddImage`
`0x11d570` through `0x11d5f0` (exclusive), including native clone and
width normalization, not the complete feature extractor. Checkpoint228
extends execution past the former stop using the **original** C++ feature
state initialization and vector-accounting instructions.

The reproducible `native_addimage_lifecycle_probe.py` inherits
checkpoint227's pinned VM and enters original `0x11d570`; it
stops at `0x11d728`, before the next original per-image feature
provider method call. Test fixtures vary decoded source size, index,
and estimator matching width. Its only permitted native method-path
shim is the already declared Android diagnostic logging bypass at
`0x11e0b0–0x11e144`; the original camera clone and resize
execute unchanged. The index provider and imported `tanf` remain
synthetic as in checkpoints226–227. The controlled estimator's other
fields are zero-initialized and must not be mistaken for a full
constructed camera tracker.

## Native control flow under investigation

The recovered AArch64 block, now supported by successful original-code runs,
contains the following operations:

| Entry range | Original operations |
|---|---|
| `0x11d5f0–0x11d624` | allocate 0x30-byte feature-state object; initialize index, vtable, two null vector pointers and a trailing flag; invoke original `0x11f2c8` with estimator offset +0x90 |
| `0x11d628–0x11d650` | traverse and release previous record handles under estimator +0xb0, then start another length/count calculation |
| `0x11d654–0x11d728` | reconcile a 24-byte record vector at +0x38/+0x40 with the returned provider count; optionally grow with `0x11f4f0` and shorten while releasing referenced memory |
| `0x11d728+` | call child `estimator+0x78` virtual +0x48 with original image pointer; insert cloned camera into downstream tracker at `estimator+0x68` virtual +0x60; then second image provider +0x80 and camera child +0x70 |

The synthetic estimator is limited to the *first* AddImage. The original C++ vector methods accepted an empty first-image state in all four cases. Later index
values require actual prior image/feature state and must not be
described as successful native second-frame integration merely from
declaring an index.

## Strict limits

Even if execution reaches `0x11d728`, no descriptor has been
extracted, no per-image matcher virtual `+0x48` has run, and the
native camera pointer is not yet inserted into a real StandardRosette
child. Later work requires the original estimator's object and vector
layout, valid feature ownership, and bounded child objects before
calling those methods. Do not replace them with arbitrary pointers.
Native camera correction metadata, full feature rays, C++/Rust
descriptor equality, multi-image seam and physical-device pixel
equality remain unproved.

Public runner: [Checkpoint228 original AddImage lifecycle probe](https://github.com/Persie0/Playground/actions/workflows/photosphere-addimage-lifecycle-228.yml).

## First observed results

The pinned original ELF was verified and executed in [public run 40913585447](https://github.com/Persie0/Playground/actions/runs/40913585447) and the instrumented [run 40914560473](https://github.com/Persie0/Playground/actions/runs/40914560473). Both succeeded for four first-image cases; every original entry reached `0x11d728` and retained its native camera clone. The instrumentation proves the original `malloc(0x30)` returned a nonzero record pointer `0x78180040` in the deterministic VM, and its six 64-bit words at the post-insertion boundary were `[0x3fdd80,0,0,0,0,0]`. Native state near the estimator's `+0x90` field was `[0,0x78180070,0x78180078,0x78180078,0,0]` for each first-image case.

**Correction to initial observation:** The pointer at estimator offset `+0x90` is *zero* and is not the allocated feature record. A separate vector-like descriptor at `+0x98/+0xa0/+0xa8` has begin/end/capacity pointers for one 8-byte element, with the begin at `0x78180070` and end at `0x78180078`. The follow-up rosette-handoff probe explicitly dereferences this vector's first element to verify that it equals the newly allocated record. Do not present this as proved until that assertion succeeds.

The original methods after `0x11d728`, including image-provider updates and actual StandardRosette camera insertion, have not been established by these two passing runs.

## Follow-up: actual StandardRosette camera/pose insertion ABI

The first bounded [original rosette test 40915050968](https://github.com/Persie0/Playground/actions/runs/40915050968) executed the AddImage caller through original `StandardRosette::+0x60` at `0x3450dc`, but faulted at `0x345300`. The trace shows original cloning and both native vector pushes happened before the fault. A [second diagnostic run 40916129140](https://github.com/Persie0/Playground/actions/runs/40916129140) captured the actual disassembly and the unmapped target, proving that the synthetic rosette had an incomplete internal interface pointer. The C++ address `0x3452f8` loads `[rosette+0x08]`; `0x3452fc–0x345304` dispatch that provider's virtual `+0x20` method to compare the number of camera entries with the source count. The zeroed synthetic rosette had no such provider.

The original `0x3450dc` routine's dynamic object members are now recovered sufficiently for bounded first-frame injection: `+0x08` provider pointer (count vcall `+0x20`), `+0x10/+0x18/+0x20` orientation/pose vector (36-byte elements), `+0x28/+0x30/+0x38` camera-pointer vector (8-byte elements). The controlled follow-up supplies two independent count/append provider mocks and actual `StandardRosette` camera insertion functions, avoiding any bypass of the count-invariant instruction. Even a successful follow-up would **not** execute real image descriptors or matching, because the image providers remain mocked.

A separate observation in that test confirms that the original C++ vector's first element at `[estimator+0x98]` equals the allocated native 48-byte feature record pointer. The member at `estimator+0x90` is zero and must not be confused with that vector element.

## Completed four-case original native camera/pose insertion

[Public run 40917777851](https://github.com/Persie0/Playground/actions/runs/40917777851) passed all four first-image cases up to `0x11d7d8` with **both original StandardRosette +0x60 methods executed**. Every child stores one independent native camera clone (native `LinearCamera` vptr, null correction pointer) and one 36-byte pose. The two declared image providers each append once, and original count consistency calls complete without bypass.

The native output `native-addimage-rosette.json` retains 4 × 2 complete nine-word camera states, record pointers, native camera vector descriptors and 36-byte pose vector descriptors. A key difference not provable by pointer-copy simulation: a portrait 3024×4032 source normalized to 1600×2133 enters the rosette with native estimator `fx` bits `1150521223`, but both original rosette clones have `fx` bits `1150521222` due to stored-FOV reconstruction. Never simply copy the native estimator camera when inserting it into a rosette.

The complete native feature extraction and registration still do not execute. Image providers' `+0x48` append/count are explicit callbacks, not C++ image processing; real device calibration, correction objects, feature rays and final pixels remain open.

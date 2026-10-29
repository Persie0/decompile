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

The recovered AArch64 block, *not yet an observed successful run*,
contains the following operations:

| Entry range | Original operations |
|---|---|
| `0x11d5f0–0x11d624` | allocate 0x30-byte feature-state object; initialize index, vtable, two null vector pointers and a trailing flag; invoke original `0x11f2c8` with estimator offset +0x90 |
| `0x11d628–0x11d650` | traverse and release previous record handles under estimator +0xb0, then start another length/count calculation |
| `0x11d654–0x11d728` | reconcile a 24-byte record vector at +0x38/+0x40 with the returned provider count; optionally grow with `0x11f4f0` and shorten while releasing referenced memory |
| `0x11d728+` | call child `estimator+0x78` virtual +0x48 with original image pointer; insert cloned camera into downstream tracker at `estimator+0x68` virtual +0x60; then second image provider +0x80 and camera child +0x70 |

The uninitialized synthetic estimator can model a *first* add only
if the original vector methods accept an empty vector. Later index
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

# Checkpoint 314 — original ARM64 vector-growth behavior

## Exact original binary and limits

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoints 310–313 verified the numeric angular/affine
candidate selection, including 41,414 source-C-derived float32
Bionic `fmodf` reference results. Checkpoint312 ran the
entire original helper `0x3145c8..0x314864` with **both output
vectors preallocated**, bypassing original growth branches.

This checkpoint deliberately starts the paired original output
vectors with zero or limited capacity. A source-executed ARM64
harness retains the original vector-growth implementation while
intercepting only the **external memory service boundaries** and
original imported `fmodf` result.

## Distinct native vector grow branches

The original invokes its actual compiled function body for
each capacity decision. At a vector append, if size equals
capacity it selects a new capacity in **i32 elements**:

`next_capacity = max(current_len + 1, 2 * old_capacity)`

The original passes `next_capacity * 4` bytes to its local
allocation helper, writes the new value at the end of
the new buffer, copies the preceding `current_len * 4`
bytes from the old buffer when nonempty, updates the
begin/end/capacity vector descriptor and releases the
previous buffer when non-null.

| Original operation | Mapped affine indices | Bin indices |
| --- | --- | --- |
| Growth decision | `0x3146c0` | `0x314780` |
| Grow branch begins | `0x3146d0` | `0x314784` |
| Call local allocation helper | `0x31471c` | `0x3147c8` |
| Call imported `memcpy` | `0x314748` | `0x3147f4` |
| Store vector header | `0x314750, 0x314768` | `0x314804, 0x314808` |
| Release old buffer | `0x314774` | `0x314814` |
| Fast-path append | `0x3146c4` | `0x314650` |

The mapped-affine vector is appended **before** the
corresponding bin-index vector. They grow independently;
both may have the same accepted logical length but
different capacity when the caller supplied differing
previous capacities.

The original allocator call target `0x3f19f4` and release
target `0x3f1a98` are **local functions in the GCam ELF**,
not imported `.rela.plt` entries. The source-original
verifier explicitly distinguishes them from genuine imported
`memcpy` (`0x3fbb60`) and `fmodf` (`0x3fbf70`).
The actual internal helper bodies and platform malloc/free
are excluded from this bounded emulator test and replaced
by test-only ABI-correct alloc/free stubs at their entry.

## Native execution and Rust model

`native_original_vector_growth.py` runs the exact original
`0x3145c8–0x314864` helper and its genuine affine lookup at
`0x313524`, including original slow-path allocate/append,
optional copy, vector descriptor rewrite and delete callsites.
Tests use 0, 1, 2, 4, 8 or 12 candidates, alternating
selection, no selection, empty outputs, preallocated outputs
with 1/3 slots and previously populated descriptors whose
length is reset at function entry.

Its oracle records source-executed allocation requests in
bytes, copy sizes and exact old i32 contents, release call
counts, updated vector capacity/length at original PCs
and the final paired vectors.

The companion PhotosphereCleanroom
`native_line_vector_growth_trace` is an **isolated
source-derived model**, with full original-vs-Rust differential
tests. It is NOT wired into live Photo Sphere stitching;
no production vector allocator is changed.

## Remaining unverified behavior

The original Android Bionic `libm.so` binary used by a
specific device has not been obtained or executed;
checkpoint313 established reference-source parity only.
The original local memory allocation wrappers and actual
Android malloc/free implementations have not been executed,
although source-original vector branching and growth are
exercised with test-only stubs.

Original captured masks/camera intrinsics, Ceres seed and
process-global `rand/srand` interleaving, seam ownership,
JPEG metadata and final image pixels also remain unverified.
Full 1:1 Photo Sphere parity **is not established**.

All GitHub Actions run exclusively in **public
`Persie0/Playground`**, with private sources accessed
read-only using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

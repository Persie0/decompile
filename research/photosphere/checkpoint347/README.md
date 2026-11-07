# Checkpoint347 — original postgraph zero-status filter and solver receiver provenance

Original Google Camera 8.8.225 ARM64 liblightcycle.so:
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Original APK SHA256
9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Original source postgraph helper executed

The verified original finalizer calls graph first:

    0x11e920 add  x22, x19, #0xf8  ; estimator graph member
    0x11e928 fmov s0, #10.0
    0x11e930 bl   #0x3172a4

The original NEXT finalizer fragment sets a two-f32 tuning
argument and invokes the full original postgraph helper:

    0x11e940 ldr  x0, [x19, #0x68]
    0x11e944 mov  x1, x22
    0x11e950 bl   #0x11ccfc

In the original helper itself, a 128-byte record walk reads
the full 32-bit status from each estimator-owned source pair:

    0x11cf0c add  x10, x9, x23, lsl #7
    0x11cf10 ldr  w11, [x10, #0x40]
    0x11cf14 cbnz w11, #0x11cefc  ; nonzero -> skip
    0x11cf18 ldrsw x22, [x10, #0x44]
    ...
    0x11cfa8 str  s0, [x10, x29]  ; nested 28-row weight

This is an eligibility FILTER for status exactly zero,
NOT a proven transition that assigns status zero.
The later STR S0 targets a nested 28-byte weight element,
not the pair's +0x40 status. Source status zero requires
model sample counts, endpoint bounds, residual angles and
opaque virtual callbacks, so it cannot be safely simulated
as an ordinary unconditional "success" marker.

[Public Playground source original run #42331280965](https://github.com/Persie0/Playground/actions/runs/42331280965):
**15/15 original ARM64 native cases, 39 exact opcode pins**.

The original native source execution uses a SINGLE Unicorn
VM for:
1. original AddImage constructor+append into estimator+0xf8;
2. original finalizer graph BL 0x3172a4, with 10.0f;
3. original finalizer 0x11e934..0x11e954, CALLING the
   actual 0x11ccfc full native postgraph helper and
   returning to 0x11e954;
4. original finalizer four native FOV vector-copy helpers
   (pair128, node24, pair triplets12, image triplets12);
5. original later post-registration 0x318770 collector
   and full all-zero status gate, on the copied records.

**Controlled ABI boundary:** the model virtual +0x18 count
callback invoked by 0x11ccfc returns test-only ZERO (one
callback invocation); imported math 0x3fbcb0 returns finite
test value, and other original imports retain the earlier
test shims. No native model point samples or real camera
features/registration execute in this probe.

Original observation for all 15 synthetic source graphs:
- All 128-byte pair records initially have status 5 from
  the original AddImage producer; graph selection may mark
  some status 6.
- Source helper executes 0x11cf10 and 0x11cf14 EXACTLY once
  per source pair record. All observed full-u32 status
  values are 5 or 6.
- Source status-zero nested weight writer 0x11cfa8 is NEVER
  entered. Native memory-write hooks find ZERO writes to
  the estimator's original pair-record backing buffer.
- BEFORE/AFTER original record bytes are equal, including
  score, status, endpoints and native nested descriptors.
- The subsequent four original FOV copies and the source
  post-registration gate preserve the original 13 rejects
  / 2 vacuous accepts under synthetic registration W0=1.

This is a genuine additional executed ORIGINAL function in
the same-memory source chain, but only verifies the
no-model-point, nonzero-pair-status branch. It does not
prove a real nonempty-camera model would leave statuses
unchanged on other execution paths.

## Next original solver receiver to trace

The downstream finalizer 0x11eaf4 calls original 0x122fcc
(see scan_original_solver_virtual_receiver.py), which
then dispatches a virtual callback whose concrete
implementation has not yet been identified. Critical
pointer provenance:

    0x11eaec mov  x0, x19     ; estimator
    0x11eaf0 mov  x1, x20
    0x11eaf4 bl   #0x122fcc

Inside original 0x122fcc:

    0x122fe4 mov  x22, x0    ; estimator
    0x122fe8 ldr  x0, [x0, #0x68]
    0x122ffc blr  x8         ; model provider +0x10
    0x123008 ldr  x4, [x22, #0x70]
    0x12300c add  x1, x22, #0xf8  ; estimator pair VECTOR
    0x123010 mov  x0, x21    ; original solver receiver
    0x123014 mov  x2, x20
    0x123018 ldr  x8, [x8, #0x18]
    0x12301c mov  x3, x19
    0x123020 blr  x8         ; untraced virtual implementation
    ...
    0x1232b4 and  w0, w20, #1

The same public Playground source run verified 17 additional
exact ARM64 opcode pins for this 35-instruction solver
receiver/call/return survey, separately from the 39
source-executed postgraph and FOV opcode pins.

This identifies the next high-value target: the actual
receiver vtable +0x18 implementation of original 0x123020.
It receives the exact estimator+0xf8 pair vector as its X1
argument, and may be a missing source pair-status mutator.
**This is a candidate, not proven.** Do not introduce
a synthetic 5/6→0 conversion in the Rust port.

The original middle finalizer 0x11e954–0x11ebfc and
registration producer 0xf1d48/Ceres remain unexecuted.
The original virtual receiver target, native model
residual computation, matcher/RANSAC/refit, full Bionic
libm and real device pixel outputs are unresolved.

## Rust side

PhotosphereCleanroom/src/native_postgraph_status0.rs
models only the validated no-model-points, full-u32
status-nonzero skip branch: it reads full u32 statuses,
returns skipped record indices, leaves every owned pair
record immutable, and explicitly REJECTS a status-zero
input in this zero-model-points compatibility mode rather
than fabricating residuals or calling arbitrary native
C++-owned pointers. It does not modify production code.

Fixture tests/fixtures/native_original_postgraph_status0_filter_347.json
contains all 15 source-produced status sequences and native
read/write counts. Public Playground CI independently
compares fixture rows to original ARM64 source-run JSON
then executes focused + complete Rust/integration tests.

Scripts:
- native_original_postgraph_status0_filter.py
- scan_original_solver_virtual_receiver.py

Original binaries are checksum-verified from decompile
private release and NEVER published in a workflow artifact.
All GitHub Actions execute ONLY in PUBLIC Persie0/Playground
with exact SHA-pinned read-only private-repository checkout,
using secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN.

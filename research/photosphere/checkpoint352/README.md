# Checkpoint352 — original model-provider getter executes inside the solver

Original Google Camera 8.8.225 ARM64 liblightcycle.so:
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Original APK SHA256:
9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Evidence — real source, no first-callback RET stub

[Public Playground original source run #42406717286](https://github.com/Persie0/Playground/actions/runs/42406717286)
**PASSED 15/15 original AddImage/graph cases with 104 exact ARM64 opcode pins**.
The same run source-executed **69 standalone original getter boundary cases**:
**17 valid lookups, 52 rejected indices, 13 getter opcode pins**.

Checkpoint351 established source-original estimator constructor
0x11c86c, model-provider factory 0x343d24, constructed provider
object 0x343e74 and vptr **0x40dc10**. Original ELF
R_AARCH64_RELATIVE relocation at vptr+0x28 **0x40dc38**
resolves to native original function **0x3448d0**.

For checkpoint352 the Unicorn source VM now relocates this
exact source-backed vtable slot in place and constructs a
TEST-ONLY provider child-vector header at provider+0x28 with
**20 distinct test child pointer entries** (8 bytes each).
The actual source-original solver BLR at **0x128b54** dispatches
into the ENTIRE ORIGINAL native **0x3448d0–0x344900**
getter function, returning to source-original solver
0x128b58/0x128b5c with the pointer selected by first
signed image endpoint.

Original getter source instructions:

    0x3448d0 sub  sp,sp,#0x40
    0x3448d4 str  x30,[sp,#0x30]
    0x3448d8 tbnz w1,#0x1f,#0x344904  ; signed negative index
    0x3448dc ldp  x8,x9,[x0,#0x28]    ; child pointer begin/end
    0x3448e0 mov  w0,w1                ; zero-extend u32 index
    0x3448e4 sub  x9,x9,x8
    0x3448e8 lsr  x10,x9,#3           ; element count / 8
    0x3448ec cmp  w10,w1
    0x3448f0 b.le #0x34493c          ; index >= count
    0x3448f4 ldr  x0,[x8,x0,lsl #3]  ; source exact child lookup
    0x3448f8 ldr  x30,[sp,#0x30]
    0x3448fc add  sp,sp,#0x40
    0x344900 ret

Exactly **38** eligible status5 source-produced pairs execute
these original getter instructions in the same native memory
as source AddImage constructor/append, source full graph,
postgraph status filter, bounded 128-byte solver cursor and
status predicate, source three-callback caller, original
two nested-empty residual tests, four FOV vector transfers,
and source postregistration FOV status gate.

The source-original getter returns a DIFFERENT test child
receiver for distinct source first-image indices. The
second and third virtual calls at 0x128b70 and 0x128b80
still dispatch to explicit **TEST-ONLY RET** child methods.
This test does NOT create or identify real child vtables,
does NOT execute original child model/residual math, and
does NOT establish genuine status5-to-status0 conversion.
The source original pair records remain byte-identical.

## Signed bounds and original diagnostic entrypoints

The separate source-original native 0x3448d0 boundary
probe executes 69 cases with controlled pointer-vector
lengths 0,1,2,3,5,20 and signed image indices including
-2147483648, -5, -1, -index, zero, last, length,
length+1, 19, 20, INT32_MAX.

17 source cases return exact pointer at
begin + signed_index * sizeof(void*), each
returning through original 0x344900 RET. 52 reject:
- source-negative signed W1: original TBNZ at
  0x3448d8 branches to diagnostic entry **0x344904**;
- index >= vector length: source original
  CMP/B.LE at 0x3448ec/0x3448f0 branches
  to diagnostic entry **0x34493c**.

The hooks STOP BEFORE executing diagnostic entrypoint
instructions, so original native C++ exception/error
message generation is unverified. Native source
pointer-array entries and provider vector headers
remain unchanged for all 69 inputs.

## Ownership and next child-vtable research

The original provider constructor 0x343e74
initializes provider+0x28 child-vector begin/end/cap
and copies *child-pointer slot values* from the
factory's temporary 8-byte pointer vector. The original
0x343d24 factory initially zero-fills that vector;
nonzero model-child pointers are populated later by
original AddImage provider+0x60 method 0x3450dc
(checkpoint353). The source getter
0x3448d0 does not construct new child objects or
change their vtables; it only selects an existing
8-byte child pointer. This is why its complete
native execution still does NOT resolve the
real returned child's concrete vtable.

The next source investigation must trace actual
child-pointer production from the provider's
config input into the stored vector, then resolve
the child's vtable +0x30 and +0x28 targets before
executing model residual construction. No synthetic
child receiver identity may be promoted to source
truth.

### Original provider-child pointer provenance (static source)

Original provider constructor 0x343e74 stores its
provider+0x28 child-pointer vector header and copies
8-byte child-pointer slots from the factory-provided
X1 temporary vector, saved as X19 at 0x343ecc.
**These slots start as zero**, not real child pointers:

    0x343eb4 str q0,[x21,#0x28]!  ; provider child header
    0x343ecc mov x19,x1           ; source child-pointer vector
    0x343f54 ldr x8,[x19]        ; source vector first
    0x343f7c ldr x10,[x8]        ; source first child ptr
    0x343f84 ldr x11,[x21]       ; provider vector first
    0x343f8c str x10,[x11]       ; copy original pointer
    0x343f9c ldr x11,[x19]       ; source vector first
    0x343fa4 ldr x12,[x21]       ; provider vector first
    0x343fac ldr x11,[x11,x10]   ; load later child ptr
    0x343fb0 str x11,[x12,x10]   ; copy later child ptr
    0x3448dc ldp x8,x9,[x0,#0x28] ; original getter header
    0x3448f4 ldr x0,[x8,x0,lsl #3] ; original getter element

This source dataflow explains why the getter returns an
ALREADY-STORED child-pointer slot rather than allocating
a new model object. The original factory first MEMSETs
its slots to zero; actual child pointers are appended
through the source AddImage+0x60 path (checkpoint353). It does NOT identify the caller that
constructed those child objects or their actual vtables.
Source original +0x30/+0x28 child implementations remain
unverified; no fake child class is promoted to production.

Research scripts:
- native_original_provider_getter_join.py
- native_original_provider_getter_boundary.py
- trace_original_child_pointer_origin.py

All GitHub Actions run only in public Persie0/Playground,
with SHA-pinned private research checkout read-only via
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. Original proprietary APK/ELF
is checksum-pinned, kept ephemeral and NEVER archived.

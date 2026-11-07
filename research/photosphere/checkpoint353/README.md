# Checkpoint353 — original AddImage actually populates provider child pointers

Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so:
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Original APK SHA256 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Source-original factory correction

Checkpoint352 correctly established original estimator constructor
0x11c86c, factory 0x343d24, provider constructor 0x343e74,
original vptr 0x40dc10 and native getter+0x28 0x3448d0.

The provider constructor copies child POINTERS from the
factory's X1 temporary vector, but that temporary vector
is **allocated and MEMSET to ZERO** in original factory
0x343d24. Source original:
- 0x343d68 LSL X22,X8,#3: desired image count *8 bytes;
- 0x343d70 BL original native malloc;
- 0x343d78 MOV W1,WZR: zero fill value;
- 0x343d7c MOV X2,X22: zero fill length;
- 0x343d8c BL original native memset;
- 0x343d90 store temporary vector end;
- 0x343e1c X1=SP+0x18 (temporary zeroed child-pointer vector);
- 0x343e2c BL source 0x343e74 constructor, which copies
  those entries to provider-owned +0x28 vector.

Consequently, a newly constructed provider does NOT
have proved real child instances merely because its
vector length is nonzero. Prior checkpoint352 language
about “existing configured child objects” must be read
as source pointer COPY, not proof of non-null objects
or usable concrete vtables at construction.

[Public original vtable/candidate scan #42413023109](https://github.com/Persie0/Playground/actions/runs/42413023109)
passed 19 source factory/copy opcode pins and inspected
all **18 concrete provider vtable methods**.
A separate original scan found **38 raw vtable +0x60 BLR
candidates**; most are unrelated classes and cannot
be treated as concrete provider callbacks by offset alone.

## Actual original AddImage → provider append

The original AddImage owner FDE 0x11d570–0x11e3e4 contains
an unambiguous concrete callsite:

    0x11d794 LDR X0,[X20,#0x70]   ; estimator.provider
    0x11d798 MOV X1,X28           ; child-model source
    0x11d79c MOV X2,X25           ; 36-byte metadata
    0x11d7a0 LDR X8,[X0]          ; provider vptr
    0x11d7a4 LDR X8,[X8,#0x60]    ; provider vtable+0x60
    0x11d7a8 BLR X8               ; **0x3450dc**
    0x11d7ac ...                  ; AddImage caller resumes

The original ELF provider vptr 0x40dc10 has relocation
at slot VA 0x40dc70 to concrete method **0x3450dc**.
Other +0x60 BLR callsites are NOT automatically the
same provider class; this one loads estimator+0x70.

Original concrete method:
- 0x345104 LDR X8,[source.vptr+0x10]
- 0x345108 BLR X8 (gets a child pointer from X1 source)
- 0x34510c loads provider+0x30 child-vector end/cap;
- 0x34511c STR child pointer into vector (8-byte element);
- 0x345120 updates the provider child vector end;
- 0x3451bc stores the resulting child pointer at the new end-8;
- 0x3451c0 checks 36-byte metadata vector end/cap;
- 0x3451cc–0x3451dc copies a full 36-byte input X25 row;
- 0x3451e0 updates metadata vector end;
- 0x3452c4–0x3452f4 verifies child and metadata counts;
- 0x3452f8–0x345310 calls configuration vtable+0x20
  to verify the number of configured image records;
- 0x34532c RET.

## Source-original ARM64 dynamic execution

[Public Playground native original run #42413263187](https://github.com/Persie0/Playground/actions/runs/42413263187)
PASSED **5 synthetic source cases, 11 full native append
calls and 34 exact ARM64 opcode pins**.

Each append executes **source ORIGINAL AddImage**
0x11d794–0x11d7a8 through the original ELF
vtable+0x60 relocation into the actual complete
0x3450dc normal-return function; execution stops
BEFORE source AddImage 0x11d7ac continues.
For each append the source VM observes **66 instruction
PC hooks**, including the hook-only final stop PC,
and verifies all previously appended pointer/metadata
entries and their exact original vector headers
remain unchanged.

Cases contain 0,1,2,3,5 inserted child pointers,
using five-element PREALLOCATED vector capacities.
Every valid insert produces one exact 8-byte pointer
and a byte-for-byte identical 36-byte metadata record.

**Explicit test seams:** The source X1 child's
vtable+0x10 producer method is a test-only RET stub
supplying a distinct synthetic child pointer per image.
The provider configuration vtable+0x20 image count
method is also test-only RET. The original provider
normal-return code is real. Real child constructors,
C++ vector growth/malloc paths (which are NOT taken
with preallocated capacity), error diagnostics, and
the remaining real child vtable methods are unknown.
The complete original AddImage body is NOT executed
from entry to return.

## Rust isolated compatibility port

PhotosphereCleanroom src/native_provider_append.rs
models ONLY the verified successful preallocated
source append of an ALREADY-OBTAINED owned Rust
child handle alongside one exact [u8;36] metadata
row. It validates preallocated capacity and
source configured count before mutating state;
unverified growth/config mismatch paths are
typed errors, NOT source C++ exception parity.

tests/fixtures/native_original_provider_append_353.json
contains all 5 native cases and 11 exact original
child-pointer/36-byte payload outcomes.
Public Playground Rust CI independently compares
these outcomes against the source-original ARM64
run, then focused and full regression tests.

All Actions run ONLY in public Persie0/Playground,
checking out private original research/app repos
at exact SHAs read-only using
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN fallback. Proprietary
APK/ELF never archived.

## Original AddImage argument provenance: X3/X4

[Public source-original AddImage owner research #42413791600](https://github.com/Persie0/Playground/actions/runs/42413791600)
PASSED **9 exact original opcode pins** across the
**143-instruction** 0x11d570–0x11d7ac original
AddImage entry and provider callsite window.

Original AddImage FDE 0x11d570–0x11e3e4:

    0x11d590 mov  x20,x0          ; this estimator receiver
    0x11d598 mov  x25,x4          ; input 36-byte metadata
    0x11d59c mov  x19,x3          ; input model-source receiver
    0x11d5b4 ldr  x8,[x19]       ; X3's actual vptr
    0x11d5bc mov  x0,x19
    0x11d5c0 ldr  x8,[x8,#0x10]
    0x11d5c4 blr  x8             ; original X3.vtable+0x10
    0x11d5cc mov  x28,x0         ; returned cloned(?) source
    ...
    0x11d794 ldr  x0,[x20,#0x70] ; estimator's provider
    0x11d798 mov  x1,x28         ; returned X3 clone
    0x11d79c mov  x2,x25         ; original input X4 metadata
    0x11d7a4 ldr  x8,[x8,#0x60]
    0x11d7a8 blr  x8             ; original provider +0x60

Concrete provider+0x60 0x3450dc AGAIN calls
X28.vtable+0x10 at 0x345108 to obtain the
8-byte child pointer appended to provider+0x28.
This is **two source virtual +0x10 stages**:
AddImage's incoming X3 -> X28, then X28 ->
provider's new child pointer. The word "clone" is
a functional inference from callsite usage and
does NOT prove the actual class or semantic deep copy.

The concrete X3 provider object's constructor,
its first virtual +0x10 method, X28's class
and the resulting child vtable +0x30/+0x28
are still NOT identified or source-executed.
The real AddImage function is not executed
continuously, and image-feature parity remains open.

Static research file:
trace_original_addimage_child_source.py.

## Next: real child vtable

Establish what runtime X28 source object is at the
original 0x11d798 AddImage callsite and resolve
its virtual +0x10 implementation, which produces
the appended child pointer. Then find the returned
child's real vptr to resolve the solver's original
+0x30 / +0x28 model callbacks. Do NOT confuse
concrete provider vptr 0x40dc10 with child vptr.

No source-verified status5→0 transition, full
1252-instruction original 0x1287c0 solver,
actual 0xf1d48/Ceres, matcher/RANSAC/refit or
device panorama pixel parity is yet established.

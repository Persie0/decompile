# Checkpoint349 — original solver 128-byte pair cursor with real graph-owned records

Original Google Camera 8.8.225 ARM64 liblightcycle.so:
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
APK SHA256 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Source-original execution

[Public Playground #42387587447](https://github.com/Persie0/Playground/actions/runs/42387587447)
PASSED 15/15 synthetic native cases and 57 exact original opcode pins.

The same unmodified 128-byte records are built by original
AddImage 0x11de1c..0x11de4c through 0x316e24 constructor
and 0x3171cc grow/append, marked by source-original
0x11e920 -> 0x3172a4 graph (f32 10.0 threshold), read
by the actual 0x11ccfc postgraph helper, and then passed
to the real 0x128b10..0x128b38 bounded solver loop
and native 0x31701c status predicate. Finally original
0x11ec00..0x11ec3c FOV copies and the source postregistration
collector/all-zero gate consume the same pair record bytes.

The new solver loop is run once per original pair record and
once for the exhausted vector, using X25=estimator+0xf8 and
X20=index-1 at the actual solver loop ABI. No original source
pair-record memory is synthesized or altered at this join.

Original native source instructions:

    0x128b10 ldp   x21, x8, [x25]          ; vector begin/end
    0x128b18 add   x20, x20, #1           ; next record
    0x128b1c sub   x8, x8, x21            ; vector bytes
    0x128b20 cmp   x20, x8, asr #7        ; stride 128
    0x128b24 b.hs  #0x128ee0             ; exhausted
    0x128b28 add   x26, x21, x20, lsl #7  ; record
    0x128b30 bl    #0x31701c             ; source 7-insn predicate
    0x128b34 tbz   w0, #0, #0x128b0c     ; ineligible
    0x128b38 ldpsw x23, x22, [x26, #0x44] ; signed endpoints

The original 0x31701c full-u32 eligibility rule is
status <= 10 and bit(status) set in 0x6a1. Therefore
status5 from original AddImage enters the original signed
i32 endpoints load at 0x128b38, while status6 marked by
the original graph branches to 0x128b0c and DOES NOT
read endpoints. Bounds exhaustion branches to 0x128ee0
without calling the predicate.

Across the 15 native synthetic topologies:
- 51 original pair records;
- 38 eligible status5 records with byte-exact original endpoints;
- 13 graph-marked status6 records skipped;
- 15 exhaustion branches, one for each native vector;
- zero writes to any original 128-byte pair buffer.

The native hook stops before executing 0x128b3c / 0x128b0c
/ 0x128ee0, so the source instruction counts INCLUSIVE OF
stop-PC hook are 19 eligible, 18 skipped and 7 exhausted.
This is a controlled original instruction segment, NOT
a source-executed full 1252-instruction 0x1287c0 solver.
The prior native postgraph uses synthetic zero-point virtual
model count and imported libc/libm test shims; original
registration success W0 is test-supplied at the later gate.

## Provenance and limits

Original finalizer constructs a receiver at 0x128780,
the ELF R_AARCH64_RELATIVE vtable relocation at
0x3fdfa0 resolves its +0x18 virtual implementation to
0x1287c0, and source-original 0x128b30 calls 0x31701c
with X0=the original 128-byte pair record. Checkpoint349
tests the literal emitted pair address, status and return
branch *on those original producer/graph records*.

Status5 reaching endpoint load is NOT a successful
status0 registration. The complete 0x1287c0 solver
body, actual model residual callbacks (0x128b54,
0x128b70, 0x128b80), native 0xf1d48/Ceres,
matching/RANSAC/refit, FOV calibration and output
device pixels remain unverified. No source evidence
of status5->0 assignment has been established.

## Rust parity model

PhotosphereCleanroom src/native_solver_pair_loop.rs
owns an isolated, read-only step over the previously
ported NativeFovOutputRecord slice. It composes the
checkpoint348 full-u32 status predicate and returns
the exact source branch and signed image endpoints.
The source fixture is
tests/fixtures/native_original_solver_pair_loop_349.json,
containing 15 original graph cases and 66 native
loop cursors (51 records + 15 exhaustions).
Public Playground Rust CI independently compares
each cursor against the original native source-run JSON,
then runs focused Rust and all library/integration tests.

No production image stitching, camera, Ceres or
rendering was modified. All GitHub Actions run in
public Persie0/Playground with SHA-pinned private
read-only checkout, using secrets.PRIVATE_REPO_TOKEN
|| secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN.
No original APK/ELF is committed or archived.

## Next checkpoint

Trace original eligible status5 branch AFTER
0x128b38, particularly the three virtual model
calls at 0x128b54, 0x128b70 and 0x128b80;
verify original receiver/vtable ownership and
follow residual construction and status9 special
case without inventing a status0 transition.

# Checkpoint350 — source-original solver model callback caller

Source: Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so.
ELF SHA256: 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
APK SHA256: 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Source-original execution

[Public Playground original source run #42389780423](https://github.com/Persie0/Playground/actions/runs/42389780423)
PASSED **15/15 original synthetic graph cases with 79 exact opcode pins**.

The source VM maintains original AddImage-created 128-byte pair
records across original graph 0x3172a4 with f32 10.0f, original
postgraph 0x11ccfc, actual bounded solver pair cursor and native
status predicate 0x31701c, all four FOV vector transfers and the
later postregistration FOV collector and gate.

Checkpoint350 executes a NEW original ARM64 stage 0x128b3c..0x128b90
AFTER original 0x128b38 loads eligible status5 pair endpoints:

    0x128b3c ldr   x8,[x24]              provider vptr
    0x128b40 mov   x0,x24
    0x128b44 add   x19,x26,#0x50         native nested 28B vector
    0x128b48 add   x29,x26,#0x68         native nested 36B vector
    0x128b4c ldr   x8,[x8,#0x28]
    0x128b50 mov   w1,w23                first signed image index
    0x128b54 blr   x8                    provider vtable +0x28
    0x128b58 ldr   x8,[sp,#0x4c8]        model sample array base
    0x128b5c mov   x27,x0                returned child model receiver
    0x128b60 ldr   x9,[x0]               returned child vptr
    0x128b64 add   x23,x8,x23,lsl #5     sample offset first*32
    0x128b68 add   x22,x8,x22,lsl #5     sample offset second*32
    0x128b6c ldr   x8,[x9,#0x30]
    0x128b70 blr   x8                    child vtable +0x30
    0x128b74 ldr   x8,[x27]
    0x128b78 mov   x0,x27
    0x128b7c ldr   x8,[x8,#0x28]
    0x128b80 blr   x8                    same child vtable +0x28
    0x128b84 ldr   w8,[x26,#0x40]       full-u32 pair status reread
    0x128b88 add   x21,x21,x20,lsl #7
    0x128b8c cmp   w8,#9
    0x128b90 b.ne  #0x128d84           status5 branch

The original solver model provider is X4 passed to 0x1287c0
from source [estimator+0x70]. The first virtual +0x28
method receives W1=first image index and returns a child receiver.
The second/third virtual methods target its +0x30/+0x28 slots.
The original solver sample table uses a 32-BYTE stride.
This does not establish what sample values or residuals mean.

**CRITICAL TEST ABI LIMITATION:** X24 model provider, returned
child receiver and a 20x32-byte model sample array are synthetically
supplied at this bounded stage. All THREE virtual callback CALLEE
bodies are TEST-ONLY RET stubs; the first returns the child.
The caller ARM64 instructions, vtable pointer loads, address
arithmetic, full-u32 pair status reload and branch are all REAL
source-original instructions. Actual callback implementations
and real calibration model values are NOT executed.

## Native outcomes

Across 15 source-original input graphs:
- 51 original pair records; 38 status5 eligible, 13 status6 skipped
  before the first callback;
- 38 status5 records execute three original BLR callsites each,
  **114 BLR calls** total to the explicit TEST stubs;
- first callback receiver X0 is the supplied model provider X24,
  W1 is original pair first image endpoint;
- second and third callback receivers X0 are both the returned child;
- first/second source sample offsets equal exact original signed
  endpoint image index multiplied by 32;
- all 38 cases re-read source status5 after callbacks and branch
  to 0x128d84, where the source hook stops BEFORE target execution;
- 26 source PC observations per callback stage including the final
  hook stop PC; NO source 128-byte pair record write is observed.

Native status9 also passes the earlier eligibility predicate,
but the status9 path after 0x128b90 is NOT source-executed here.
No status5->0 transition is proven anywhere in this bounded path.

## Rust subset and next task

PhotosphereCleanroom src/native_solver_model_callbacks.rs
models only the verified **caller** vtable dispatch order and
source 32-byte sample offsets over Rust-owned pair records.
Other statuses, negative/out-of-range synthetic sample indices
and real callback semantics are explicitly not implemented.
No production image stitching/calibration changes.

Fixture tests/fixtures/native_original_solver_model_callbacks_350.json
records 38 original status5 callback rows across 15 graph cases.
Public Playground Rust workflow independently verifies the fixture
against exact original ARM64 source run and tests all Rust regressions.

Next: identify original model provider initialization at
estimator+0x70 and actual concrete vtable implementation targets
for the three callbacks. Then trace model residual construction,
actual status9 handling and any real status0 writer.
Full 1252-instruction 0x1287c0 solver, Ceres, real matching/RANSAC
and actual device panorama pixels remain unverified.

All GitHub Actions execute ONLY in public Persie0/Playground,
checking out private repos read-only at exact SHA with
PRIVATE_REPO_TOKEN || GH_TOKEN || GH_RELEASE_TOKEN fallback.
No proprietary ELF or APK is uploaded as an artifact.

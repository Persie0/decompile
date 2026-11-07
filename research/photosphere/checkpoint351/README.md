# Checkpoint351 — source-original 28/36-byte empty-residual branch after solver model callbacks

Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
Source APK SHA256 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

[Public Playground source-original run #42403472903](https://github.com/Persie0/Playground/actions/runs/42403472903)
PASSED 15/15 native source cases with **91 exact original opcode pins**.

## New original execution

This extends source checkpoint350 with a native stage immediately
following original 0x128b90 B.NE status!=9 branch to 0x128d84.
The original 0x128b3c..0x128b90 caller has just performed three
virtual model dispatches with explicit **TEST-ONLY RET callbacks**;
the original native AddImage-produced 128-byte pair remains live
in the same Unicorn memory (status5 or graph-marked status6).

Native original status5 path:

    0x128d84 LDR  X8,[X21,#0x70]     pair+0x70 nested36 end
    0x128d88 LDR  X9,[X29]           pair+0x68 nested36 begin
    0x128d8c SUBS X8,X8,X9
    0x128d90 B.NE #0x129a64         not taken when nested36 empty
    0x128d94 STR  W28,[SP,#0x3c]    stack scratch only
    0x128d98 LDR  X28,[X19]         pair+0x50 nested28 begin
    0x128d9c LDR  X8,[X21,#0x58]!  pair+0x58 nested28 end
    0x128da0 CMP  X8,X28
    0x128da4 B.EQ #0x128ed4         taken when nested28 empty
    0x128ed4 MOV  W19,WZR
    0x128ed8 LDR  W28,[SP,#0x3c]
    0x128edc B    #0x128b10
    0x128b10                        hook STOP before instruction

**Do not conflate the pair's +0x70 nested vector END field
with estimator+0x70 model-provider pointer**. At this point
X21 is an original source 128-byte pair base, while X19
and X29 point to its +0x50 and +0x68 nested-vector fields.

All **38 eligible original status5 pairs**, across the
15 native graph topologies, execute this exact source
branch. Each path visits 13 PC hooks including the stop
PC, preserves all pair source record bytes, and adds
zero 28-/36-byte nested residual rows because test
virtual callbacks are no-op stubs. All 13 original
graph-marked status6 pairs were excluded earlier by
original 0x31701c predicate.

The source run comprises bounded original fragments
in a SINGLE Unicorn VM: AddImage constructor+append,
direct finalizer graph call (native 10.0f), postgraph
0x11ccfc, solver pair-vector cursor and eligibility
predicate, three model callback CALLER BLR sites,
new residual empty-vector tests, four original native
FOV vector copies and postregistration FOV collector/gate
with test-supplied registration W0=1. The original native
pair record bytes are never synthesized between fragments.

## Explicit execution boundary

All three actual model virtual callback CALLEES are **TEST
STUBS** and original sample base comes from a synthetic
20×32-byte table. A real model may populate the nested
28-/36-byte source residual vectors, taking original
nonempty branches 0x128da8 or 0x129a64 instead of this
empty path. These branches, original Ceres registration
0xf1d48, 1252-instruction original solver entry→return,
native registration success, real matcher/RANSAC/refit,
camera calibration and device output pixels remain
unverified. No native status5→0 transition is proven.

## Port and next research

PhotosphereCleanroom/src/native_solver_empty_residual.rs
models only the source verified status5, empty-nested-vector
case as an isolated, read-only branch. Nonempty nested row
vectors are typed errors. It never forges source residual
math, native vector pointer ownership or successful status0.

Fixture tests/fixtures/native_original_solver_empty_residual_351.json
includes original 15 topologies, 38 indexed native branches,
91 exact instruction pins and source 13-PC hook order.
Public Playground Rust CI independently compares every
fixture row with original ARM64 source report and runs
focused and full app library/integration tests.

Next checkpoint should trace ACTUAL estimator+0x70 model
provider creation, original provider vtable +0x28 target,
and the returned child vtable +0x30/+0x28, then execute
real model-populated residual branches; no bogus source
behavior should be inferred from test-only RET callbacks.

All GitHub Actions only in public Persie0/Playground,
with exact SHA private read-only checkout and approved
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. Original binary never archived.

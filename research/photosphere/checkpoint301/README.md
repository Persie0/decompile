# Checkpoint 301 — original ARM64 seed-entry chain and input sentinel

## Pinned source

GCam 8.8.225.510547499.09 original ARM64 `liblightcycle.so`:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The verifier `verify_seed_caller.py` checks original bytes and actual
Capstone-decoded instructions; `native_seed_argument.py` executes those
unchanged instructions up to Android's `srand` import boundary.

## Verified seed-argument chain

```asm
0x2d70a4  mov  w8, #0x10e1
0x2d70a8  cmn  x0, #1
0x2d70ac  csel x0, x8, x0, eq
0x2d70b0  b    #0x2cbb90
0x2cbb90  b    #0x2d80d8
0x2d80d8  b    #0x3fbf20    ; imported srand
```

This means **only a full-width `x0 == UINT64_MAX`** takes the
`4321` fallback; other input values pass their low 32-bit word to the
`srand` argument register `w0`. A 32-bit `0xffffffff` zero-extended
into `x0` does **not** satisfy the 64-bit sentinel check.

`0x2cbb94` is a **separate** random-number consumer calling
`0x2d80dc`, which invokes imported `rand()` twice and combines
two returns before signed division/remainder. The RANSAC sampler at
`0x30fd60/0x30fd6c` calls `rand` directly, so the combined-word
wrapper must **not** be substituted into that production path.

## Reachability and limits

The direct-branch chain into the imported `srand` PLT exists in the
original ELF. Exact `+0x70` and RNG call ownership are separate problems:
identifying this chain does **not** establish that it executes during
a normal capture, or that this module is the only user of Android's
process-global random state.

The static audit inventories exact `BL`/`B` references and
`R_AARCH64_RELATIVE`-style addends at the known wrapper and entry
addresses. Indirect calls, computed addresses, dynamically loaded
code, JNI, concurrent native libraries, and the true device seed/state
remain unproven. The native eight-input probe intercepts *before* the
Android `srand()` implementation: it checks argument ABI, not the
actual libc RNG sequence.

**Production RNG remains unchanged** pending dynamic device evidence
and original native sampling comparisons.

## Public-only validation

Only the public `Persie0/Playground` repository runs GitHub Actions.
Private source checkouts use
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

- Bounded static original chain: [Playground #41739502916](https://github.com/Persie0/Playground/actions/runs/41739502916).
- Original exact wrapper reference scan: [Playground #41739681212](https://github.com/Persie0/Playground/actions/runs/41739681212).
- Original predecessor disassembly: [Playground #41739867277](https://github.com/Persie0/Playground/actions/runs/41739867277).

- Original eight-case ARM64 seed input oracle: [Playground #41740140827](https://github.com/Persie0/Playground/actions/runs/41740140827), **passed**.

The exact native output `w0` words are `[4321, 0, 1, 4321,
4294967295, 0, 2309737967, 0]` for the eight declared inputs.

The entry at `0x2d70a4` has direct `BL` callers at `0x2d41d8`
and `0x2d4e3c`. Their **runtime** arguments and normal-capture
reachability remain next steps; an original import wrapper's existence
alone does not justify changing the production RNG.

Companion Rust port: [PhotosphereCleanroom PR #122](https://github.com/Persie0/PhotosphereCleanroom/pull/122).

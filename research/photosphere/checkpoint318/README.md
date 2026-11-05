# Checkpoint 318 — original second-line cleanup and unaccumulate diagnostic

Original SHA-pinned Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original counter-loop exit: cleanup

Checkpoint317 executed the original second line-bin counter-consumption
loop at `0x314298–0x3142ec` and stopped before either diagnostic
`0x3142f0` or cleanup `0x314340`.

`native_original_secondary_cleanup.py` continues through the **real
source-original ARM64 instructions** `0x314340–0x314364` to
`0x314218`. The only substituted instruction body is the internal
release helper `0x3f1a98`, replaced by a **RET-only test shim**;
this does not validate the implementation of the release allocator.

The original implementation:

1. Loads the mapped-vector begin at `[sp+0x188]`.
2. If it is non-null, stores that begin at `[sp+0x190]`
   (sets logical end = begin), then invokes release at `0x314350`.
3. Reads the bin-vector begin at `[sp+0x1a0]`, *or*, if the
   mapped-vector pointer was null, uses the original bin begin already
   retained in `X0` by the earlier caller path.
4. If bin begin is non-null, stores it to `[sp+0x1a8]`,
   then invokes release at `0x314360`.
5. Branches back to second candidate processing at `0x314218`.

It **does not zero either begin or capacity-end field** in the original
vector descriptors before release. Those retained pointers must
therefore never be treated as safe usable allocations after a
successful native free. The source-native emulator verifies descriptor
bytes immediately at the exit, but its RET shim does not free memory.

11 original executions cover both null, each singly allocated,
both allocated, nonzero contents, spare capacities and unequal
descriptor lengths/capacities. There are **16 calls** to the
shimmed original release site, with mapped allocation always passed
first. The harness seeds the caller-provenance `X0` bin-begin register,
which is required when the mapped vector is null.

## Original diagnostic source and control-flow provenance

`native_original_secondary_diagnostic.py` disassembles the complete
19 original instructions `0x3142f0–0x314338`, pins 12 exact source
opcodes and **executes the first five source instructions** through
the argument state at `0x314304` (without entering the external
callee) across three stack addresses.

The original instruction `MOV W2,#0x1bd` gives **445**, and source
`.rodata` via original ELF `PT_LOAD` mappings yields:

- File: `cityblock/portable/vision/image_features/line_finder.cc`
- Message: `Trying to unaccumulate from an already empty bin, for pt: `

Original direct calls in that diagnostic block are
`0x3b69a4`, `0x3b6e30`, the internal formatter
`0x3148b8` (own `.eh_frame` range `0x3148b8–0x314964`),
and `0x3b6b58`. If all those calls return, the original
instructions at `0x314334–0x314338` branch to `0x3142dc`,
the regular counter-loop increment: **not** an unconditional
abort instruction at the branch site. The actual external helpers,
full native formatter and diagnostic continuation are **not executed**,
so unconditional resumption or severity semantics are **not proven**.

The original description identifies the counter operation as a
line-feature accumulator **unaccumulation**; this evidence comes
from the source-original diagnostic string, not a name inferred
from synthetic table data.

## Port and limitations

PhotosphereCleanroom has an isolated bounded
`native_line_secondary_cleanup` descriptor-state and release-order
parity model, with the original source-native fixture and diagnostic
provenance fixture. It **does not free raw pointers**; ordinary Rust
owners continue to manage real allocations. This model is not
connected to production stitching.

Original Android Bionic allocator behavior, the original diagnostic
handlers, end-to-end caller, physical capture, masks, camera
calibration, seams and pixel outputs remain unverified.
**Full 1:1 parity is not established.**

Only public `Persie0/Playground` GitHub Actions are used, with
private read-only source checkouts through
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

# Checkpoint 323 — original fwrite output and atomic fast path

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This checkpoint follows checkpoint322's logger-output targets
`0x3b86fc` and `0x3bb4b0` in the hash-pinned original ELF.

## Original standard-library write

The original 5-instruction function `0x3b86fc–0x3b870c`
sets `W2=1`, loads the output stream pointer via global
data, then tail-branches to PLT `0x3fbdc0`. Original
ELF `.rela.plt` resolves this exact destination to
**`fwrite`**.

The original outer caller at `0x3b81b8–0x3b81dc`
loads two fields at `[message+0x48]`:

```asm
0x3b81c4  ldp x0,x8,[x19,#0x48]
0x3b81d4  sub x1,x8,#1
0x3b81dc  b   #0x3b86fc
```

The original `fwrite` ABI is thus
`fwrite(buffer_pointer, stored_length_plus_one - 1, 1, stream)`.
**The second stored field is not an end pointer.**
Checkpoint322's synthetic memory used a pointer-like second
value for a register-boundary test, so its `X1` should not
be interpreted as a realistic byte count; this test corrects
that provenance.

`native_original_fwrite_cas.py` executes the original
caller and wrapper instructions for **four** synthetic message
lengths (0, 1, 17 and 512 bytes) and stops exactly at the
`fwrite` PLT entry. Its register assertions verify
`X0` buffer, `X1` byte count, `X2=1`, `X3` stream.
**Actual libc `fwrite` is not executed**; this is a source ABI
test, not real device output validation.

## Original synchronization / atomic fast path

`0x3bb4b0–0x3bb510` is a 25-instruction function acting
on a word `[X0]`. It checks `word & 0x15 == 1`, then
computes:

`desired = word - (word >= 0x200 ? 0x100 : 0x101)`
with machine-word wrapping.

The function passes `expected=word`, `desired`, and
`address` to original ARM64 helper `0x3f7800`.
When the atomic compare succeeds, `0x3bb4fc` returns.
On an ineligible tag or a failed compare, source execution
takes the fallback at `0x3ba490` with `X0` pointing to
the owner and `X1=0`.

The original helper `0x3f7800–0x3f7834` has an atomic
feature-flag test at `0x4317c0`:

- Feature nonzero: source has a **`CASL`** instruction
  at `0x3f7810`;
- Feature zero: source executes `LDXR`/`STLXR`
  compare-and-exchange at `0x3f781c–0x3f782c`.

The Unicorn runner **does not support the library's `CASL`**
instruction and raises `UC_ERR_EXCEPTION` there. The
opcode is checked against the real ELF but **that branch was
not source-executed**.

The zero-feature exclusive path **was actually executed
unmodified** for **11 cases**, including eight source
atomic-helper executions. Tag eligibility, exact wrapping
desired word, success mutation, injected contention
(nonmatching stored word), retained competing word, and
fast return/fallback branch all match the source ARM64.
The large slow fallback function, original ELF
`.eh_frame` range `0x3ba490–0x3bad88`, is only
disassembled at its entrance; it was **not executed**.

Source original opcode pins: **27** in the executable
fwrite/exclusive differential, plus 23 from initial
bounded original output-tail investigations. The original
ELF function-body scan covers 5+25 instructions and
the source context disassembles 109 further instructions
from selected caller/helper regions.

## Port and limitations

Companion PhotosphereCleanroom model uses a **bounded**
fwrite-argument trace and an owned Rust `AtomicU64`
compare-exchange observation for the source-tested lock words.
It never performs disk writes, native virtual receiver calls
or raw memory operations. The existing app stitcher is
unchanged.

Further verification would require real device/bionic stream
state, LSE CPU execution, slow synchronization fallback,
and exact original logging side effects. Those are
orthogonal to the larger remaining Photo Sphere parity
gaps: capture/camera calibration, source masks/aligner
integration, seams, JPEG metadata and final pixels.

All Actions validation runs **exclusively in public
`Persie0/Playground`**. Private repositories are checked
out read-only with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

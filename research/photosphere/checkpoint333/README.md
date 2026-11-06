# Checkpoint 333 — original ARM64 alignment graph status-6 writer

Source: original Google Camera 8.8.225.510547499.09 ARM64
liblightcycle.so, SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

## Original source callsite provenance

[Playground original-owner scan #42238538824](https://github.com/Persie0/Playground/actions/runs/42238538824)
and [candidate caller scan #42238857661](https://github.com/Persie0/Playground/actions/runs/42238857661)
verify original native function FDE ranges:

| Source function | Original FDE | Instructions |
| --- | --- | ---: |
| Registration setup | `0xf1cd0–0xf1d48` | 30 |
| Registration producer | `0xf1d48–0xf213c` | 253 |
| Setup tail-call thunk | `0xf213c–0xf214c` | 4 |
| AlignmentEstimator finalization | `0x11e87c–0x11ec84` | 258 |
| AlignmentEstimator camera update | `0x11ec84–0x11eef4` | 156 |
| Graph pair-status helper | `0x3172a4–0x317b28` | **545** |

The original setup function `0xf213c` only reads the model
pointer at configuration `+0x10` and branches to its
virtual method `+0x20`. The original model factory vptr
`0x3fdca0+0x20` resolves through a checked ELF RELATIVE
relocation to `0x11d558`. It is **not directly an ordinary
pair-record constructor**.

More importantly, the original alignment finalizer contains:

~~~asm
0x11e920 add  x22, x19, #0xf8
0x11e928 fmov s0, #10.0
0x11e92c mov  x0, x22
0x11e930 bl   #0x3172a4
~~~

The source graph helper receives a pointer to the estimator-owned
`+0xf8` record collection. Its original `0x3172e4`
reads the begin/end pointers from that argument; `0x31730c`
derives a **128-byte** record count by shifting seven bits.
Later the helper selects a source record using a record index
times 128 (original `0x317994`) and examines that selected
record's status at `+0x40`.

This proves a **specific original status mutator**, not yet the
complete upstream record constructor or that the estimator's
`+0xf8` vector is identical to the FOV registration configuration's
`+0x68` vector. That ownership/transfer edge remains open.

## Exact source-original status mutation

[Public Playground source execution #42239803698](https://github.com/Persie0/Playground/actions/runs/42239803698)
**passed 19/19 cases and 15 exact original opcode pins**.

The isolated native execution runs the **actual original ARM64**
from `0x317994` to the original stop PC `0x3179e0`, with
a synthetic selected 128-byte pair record at the original
register X8 address, original graph record index X10=0,
and synthetic marker count 3 at SP+0xc. It checks the entire
128-byte record before/after, not just the status.

~~~asm
0x317994 add   x8, x8, x10, lsl #7   ; selected 128-byte record
0x317998 mov   w11, #1
0x31799c mov   x9, x8
0x3179a0 ldr   w10, [x9, #0x40]!    ; full u32 old status
0x3179a4 lsl   w11, w11, w10
0x3179a8 cmp   w10, #0xa
0x3179ac mov   w10, #0x6a1
0x3179b0 and   w10, w11, w10
0x3179b4 ccmp  w10, #0, #4, ls
0x3179b8 b.eq  #0x3179e0            ; skip mutation
0x3179bc mov   w11, #-0x40800000    ; f32 -1.0 bits 0xbf800000
0x3179c0 ldr   x10, [x8, #0x50]
0x3179c4 str   w11, [x8, #0x24]    ; score := -1.0f
0x3179c8 ldr   w11, [sp, #0xc]
0x3179cc str   x10, [x8, #0x58]    ; nested28.end := nested28.begin
0x3179d0 mov   w8, #6
0x3179d4 add   w11, w11, #1
0x3179d8 str   w8, [x9]           ; record.status := 6
0x3179dc str   w11, [sp, #0xc]   ; local marked-pair count++
~~~

**Original condition**:
`old_status <= 10 AND ((1 << old_status) & 0x6a1) != 0`.

| Input original u32 status | Original output u32 status |
| --- | --- |
| **0, 5, 7, 9, 10** | **6** |
| 1, 2, 3, 4, 6, 8, 11, 12, 31, 32, 33, 0x80000000, 0x80000005, 0xffffffff | Unchanged |

For eligible selected statuses, source additionally writes the
literal 32-bit float value `-1.0` at `+0x24`; changes
the 28-byte nested vector's logical end pointer to its begin
without freeing its capacity; and increments the original 32-bit
counter from 3 to 4. Source verified **all other record
bytes unchanged** for each of 19 cases, including endpoints
`+0x44/+0x48` and separate nested36 descriptor `+0x68`.

The source executes **20 original instruction PCs** for a
mutation, and **11** when the mutation branch is skipped.
Source uses unsigned comparison on original W10 status; high-bit
statuses are NOT treated as eligible, despite lower five
bits potentially matching the bit mask.

### Critical interpretation boundary

The native function `0x3172a4` selects graph members by
several earlier steps (score/weights/grouping). This experiment
**starts only after selection at `0x317994`**. It does
**NOT** assert that any given original input status 0 will
necessarily be overwritten during a real registration.

The original parent graph traversal, producer of original
128-byte records, full calibration solver, FOV vector ownership
join, and physical-device output are **not source executed**
in this checkpoint.

## Rust companion

The isolated Rust
`PhotosphereCleanroom/src/native_graph_pair_status.rs`
models mutation of **one already graph-selected** pair
using an ownership-safe `NativeFovOutputRecord`:
the original score bytes at prefix `+0x24` are changed to
`0xbf800000`; status to 6; nested28 rows logically
cleared while Rust `Vec` capacity is retained; nested36
and endpoints unchanged. The local 32-bit marker increment
uses wrapping arithmetic matching ARM64 W11.

The 19-case fixture and focused regression tests compare
all tested source mutations. This code is **not**
wired into production calibration, and must not be applied
to every status-zero pair without original graph-selection proof.

## Reproduction and next work

In public `Persie0/Playground`:
[original writer workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-checkpoint333-pair-writer.yml).

~~~bash
python3 -m pip install capstone unicorn pyelftools
python3 research/photosphere/checkpoint333/trace_pair_record_writer.py original.so
python3 research/photosphere/checkpoint333/scan_original_pair_writer_candidate.py original.so
python3 research/photosphere/checkpoint333/native_original_graph_status_writer.py original.so
~~~

The proprietary original executable is checked against SHA-256
in public Playground and never committed. No private repo
Actions are run. Private checkouts use
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

Next trace the native parent graph index/eligibility decisions,
the constructor of the estimator-owned `+0xf8` record vector,
and the still-unverified transfer into the FOV registration
configuration's `+0x68` record vector.

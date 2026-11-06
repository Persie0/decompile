# Checkpoint 334 — original ARM64 graph group winner and status-6 marking

## Source and scope

Source original Google Camera 8.8.225.510547499.09
`liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

[Public Playground original ARM64 execution #42246733177](https://github.com/Persie0/Playground/actions/runs/42246733177)
passed **25 source-executed group winner cases and 18 exact opcode pins**.

This extends checkpoint333's verified `0x317994–0x3179dc`
status-6 mutation back to the preceding original
`0x317920–0x317994` graph-group winner selection.

The *graph-group indices are test-supplied*. The original
graph partitioning/group construction in the earlier part of
`0x3172a4`, the original 128-byte record producer, the
original FOV registration result and camera optimizer
are **not source-executed** by this checkpoint.

## Original source group-winner path

Input ABI at original `0x317920`:

- `X26`: begin of one native vector of signed 32-bit **pair-record indices**;
- `X25`: end of that vector, 4 bytes per index;
- `[SP+0x28]`: pointer to the estimator's 128-byte pair-record vector header, whose begin is loaded by `LDR X8,[X19]` at `0x317940`;
- `[SP+0x0c]`: native W32 graph-mark counter;
- pair-record score is exactly IEEE754 binary32 at `record+0x24`; original status is full u32 at `record+0x40`.

Unmodified ARM64 instructions:

~~~asm
0x317920 cmp   x26, x25
0x317924 b.eq  #0x3179f0          ; empty group, no mutation
0x317934 ldr   w9, [x26]        ; group's first pair index
0x317940 ldr   x8, [x19]        ; original pair-vector begin
0x31794c b.lo  #0x317994        ; one-index group: skip score comparisons
0x317950 add   x10, x8, x10, lsl #7
0x317964 ldr   s0, [x10, #0x24] ; first pair score
0x317970 ldrsw x12, [x10], #4  ; subsequent group index
0x317974 add   x13, x8, x12, lsl #7
0x317978 ldr   s1, [x13, #0x24]
0x31797c fcmp  s1, s0
0x317980 fcsel s0, s1, s0, mi  ; lower f32 score wins
0x317984 csel  w9, w12, w9, mi ; index changes only for lower score
0x317990 sxtw  x10, w9
0x317994 add   x8, x8, x10, lsl #7 ; selected native record
...
0x3179a0 ldr   w10, [x9, #0x40]!
...
0x3179d8 str   w8, [x9]        ; conditional status := 6
~~~

**Verified selection semantics** for finite float32 scores:
the winning record is the first **minimum-score** record
in the **provided graph-group order**. Equal values keep
the first group position, even when that is a higher
native record index. The source comparison is strictly
less-than; positive zero and negative zero are tied.

The winning status is subsequently subjected to the
checkpoint333 source predicate:
`status <= 10 && ((1u32 << status) & 0x6a1) != 0`.

Only selected winner records with prior statuses
`{0, 5, 7, 9, 10}` are changed to 6. Other group members
remain byte-identical, even when their own status would
have been eligible for mutation if they had won.

## Original execution matrix

The original emulator runs `0x317920` until
`0x3179e0` (nonempty group) or `0x3179f0`
(empty group), without modifying the original
instructions. It uses test-controlled native 128-byte
records, a signed-i32 group-index vector and the
real native float32 comparison and status-6 writer.

25 cases include:

- empty group, singleton, 2/3/4 item groups;
- first/middle/last minimum, reversed and noncontiguous
  group order, repeated record indices;
- ties (including ±0) retain the first group member;
- near-equal distinguishable binary32 values;
- negative scores and noneligible winner statuses;
- every byte of all source records checked for untouched
  fields except the winning status, score and nested28
  end pointer when applicable;
- original W32 graph-mark counter increments by one
  only on an actual status change.

Original control-flow instructions validated by 18
source opcode pins. Empty group stops before the
native cleanup/free branch; the full helper does
**not** execute here.

Nonfinite floating-point scores, invalid/out-of-range
group indices, full earlier graph grouping, real
registration metadata, actual device graphics and
Ceres numerical calibration are outside the tested set.

## Extended source execution: max-degree candidate cohort

[Public Playground original ARM64 run #42248221648](https://github.com/Persie0/Playground/actions/runs/42248221648)
passed **24 additional cases and 18 opcode pins**, starting
earlier at original `0x3177c4` and executing through the
same group-score comparison and status-6 writer.

The experiment provides synthetic input records, an **ordered
candidate pair-index vector** at original X24..X22, and a
synthetic **signed 32-bit per-record graph count array**
at original [SP+0x68]. The original ARM64 instructions
create the *maximum-count cohort* dynamically, with test-only
native malloc/free/memcpy ABI callbacks (returning ordinary
test memory rather than altering source instructions).

The exact observed bounded cohort rule is:

1. Start maximum signed W21 count at **0** and an empty
   group of selected candidate pair indices.
2. If candidate count is **greater** than the maximum,
   discard the prior cohort and keep just that index.
3. If candidate count **equals** the maximum, append
   the candidate index in its original order. The
   original vector growth performed actual native
   instruction-level copies using test-only malloc/memcpy.
4. If candidate count is **less** than the maximum,
   do not add that candidate.
5. Choose the **lowest binary32 score** among the
   resulting maximum-count indices, preserving the
   first cohort member on ties. Apply checkpoint333's
   status-6 predicate **only to that winner**.

Consequences: a count of **0** can win when no positive
count exists; negative counts cannot win with initial max
zero. A lower-scoring record with a lower graph count is
not eligible to become the winner.

| Original bounded branch | Original stop PC |
| --- | --- |
| No input candidate indices | `0x317a0c` |
| Candidates exist but all counts are negative | `0x3179f0` |
| One or more maximum-degree candidate records | `0x3179e0` |

The 24 source cases cover empty, zero, negative, positive
and maximum i32 counts, group order, duplicate candidates,
reallocation/growth up to 16-byte group-index buffers,
strict float32 ties, a noneligible status on the winning
record, and complete 128-byte record byte preservation.
The native sample report contains the exact original
memory-service request sizes and executed instruction PCs.

This **does not yet reproduce the earlier native graph
candidate/degree computation**; both inputs were synthesized.
It only proves how the source consumes an already constructed
candidate-index and degree array. The original full graph
function is not source executed to return.

The Rust companion now includes a separate
`native_graph_choose_max_degree_cohort_and_mark` wrapper,
a 24-case original source fixture at
`tests/fixtures/native_original_graph_cohort_334.json`,
and defensive validation of both the candidate and count
array. Nonfinite float values and malformed indices are
not claimed to reproduce native crashes or FP unordered
branches.

## Rust companion

The isolated app module
`src/native_graph_group.rs` implements
`native_graph_choose_group_winner_and_mark` and uses
checkpoint333's existing
`native_graph_mark_selected_pair`. It prevalidates
group indices and finite binary32 score words before
mutating any record, returns an explicit error for
unsupported input, preserves source group order and
retains all opaque/nested pair fields unchanged
except the proven mutation fields.

Tests and source-execution fixture:
`src/native_graph_group_checkpoint334_test.rs` and
`tests/fixtures/native_original_graph_group_334.json`.

This is compatibility research **not wired into production
stitching or camera/FOV calibration**. It must not be
invoked on an arbitrary set of record indices without
reconstructing the source graph-group builder.

## FOV owner pointer provenance — separate source check

[Public Playground original ARM64 run #42250316660](https://github.com/Persie0/Playground/actions/runs/42250316660)
passed **12 source-executed original owner-pointer stores
and 15 original opcode pins**.

The source caller and constructor chain is concrete:

~~~asm
0xf0ff8  add  x21, sp, #0xd0   ; FOV's local owner/context
0xf1014  add  x5, sp, #0xd0   ; pass that owner to model setup
0xf105c  bl   #0xf1cd0
0xf1cf8  mov  x1, x5         ; forwarded to estimator factory
0xf1cfc  bl   #0x11c86c
0x11c888 mov  x21, x1        ; original factory saves owner
0x11c9ac str  x21, [x19, #0x270] ; estimator+0x270 := FOV owner
~~~

The exact original `STR X21,[X19,#0x270]` instruction
was source-executed with 12 synthetic owner addresses.
It preserved the entire synthetic estimator object apart
from those eight stored bytes. Source-original FOV
`0xf10d0: ADD X0,X21,#0x48` identifies the caller-owned
128-byte pair-vector header at **FOV owner+0x48**,
which is the registration configuration's **+0x68**
header (checkpoint332).

**This establishes pointer reachability** from estimator
`+0x270` to the caller's pair-vector header, *not*
an alias between that header and the estimator's
separately allocated `+0xf8` record-vector header.
Source-original factory initializes its own +0xf8
member at `0x11c94c`. A separate writer or transfer
must still be traced to establish exact record ownership.

The native vtable `+0x20` method is also identified
precisely by original relocation target `0x11d558`:

~~~asm
0x11d558 ldr  x8, [x0, #0x28]
0x11d55c ldr  w9, [x1, #0x10]
0x11d560 ldr  q0, [x1]
0x11d564 str  w9, [x8, #0x14]
0x11d568 stur q0, [x8, #4]
0x11d56c ret
~~~

This method performs a **20-byte configuration transfer**
from the caller-provided X1 buffer into an estimator-owned
auxiliary object at `[model+0x28]+4`. It is **not**
a getter for the model's `+0x270` owner pointer, and
is not evidence that the original pair vectors alias.
This method was disassembled and opcode-linked,
not executed in the original owner-store fragment.

Reproduce the source owner-store probe with
`research/photosphere/checkpoint334/native_original_fov_owner_bridge.py`
on the checksum-verified original ELF in public
`Persie0/Playground`.

## Next work

Trace source candidate and graph-count generation at
`0x3172a4–0x3177c4`, including the edge-score threshold
and original ordered candidate vector. Maximum-degree
cohort and minimum-score winner are now source executed. Then separately
establish the relationship (if any) between
`AlignmentEstimator+0xf8` and the FOV estimator's
registration configuration `+0x68`, before claiming
upstream pair-status provenance or numeric parity.

All CI and original executable source validation are
run in public `Persie0/Playground` only; private repository
checkouts use the token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

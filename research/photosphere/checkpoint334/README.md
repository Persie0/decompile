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

## Next work

Trace `0x3175b0–0x317920` to establish how original
graph groups/indices are constructed, including the
edge-score threshold and grouping order. Then separately
establish the relationship (if any) between
`AlignmentEstimator+0xf8` and the FOV estimator's
registration configuration `+0x68`, before claiming
upstream pair-status provenance or numeric parity.

All CI and original executable source validation are
run in public `Persie0/Playground` only; private repository
checkouts use the token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

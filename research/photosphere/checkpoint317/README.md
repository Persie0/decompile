# Checkpoint 317 — second line-bin caller counter consumption

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint316 identified the second `BL 0x3145c8` at `0x314294`
behind the `0x96` mask gate. Checkpoint317 follows its **actual native
vector consumers**, rather than identifying the callsite alone.

## Source-original vector consumption

After returning from `0x3145c8` the caller reads a
`std::vector<int32_t>` bin-index descriptor at `sp+0x1a0`
and the mapped affine-index vector at `sp+0x188`.
Both vectors were initialized immediately before the call.

The original program at `0x314298–0x3142ec` performs:

1. Skip to `0x31433c` when bin begin == bin end.
2. For each paired entry, load **signed** bin (`0x3142b4`) and
   mapped index (`0x3142c0`).
3. Read a counter-table descriptor through `[sp+0x148]`:
   `[desc+0]` is the table base address and `[desc+0x14]`
   is a signed row **byte stride**.
4. Compute `address = table_base + bin*row_stride_bytes + mapped*4`
   via original `MADD` at `0x3142c8` and indexed `LDR W11` at
   `0x3142cc`.
5. Execute `SUBS W11,W11,#1` then signed `B.LT 0x3142f0`.
   When the original count is nonpositive, branch to the
   diagnostic before writing. Otherwise store decremented count at
   `0x3142d8` and advance to the next pair.
6. Once all pairs have been consumed, branch to `0x314340`
   (the start of vector-buffer cleanup).

The source executes each successful update in-place, in the source
bin order. A later diagnostic **does not roll back earlier writes**.
If the original counter is `INT_MIN`, `SUBS` wraps the W register
but its signed overflow flags still cause `B.LT` to be taken;
the original table cell remains unchanged.

## Original machine-code verification

`native_original_secondary_consumer_entry.py` disassembles
**66 original instructions**, records eight original entry-gate cases
(zero/allocated-empty/nonempty descriptors), pins four entry opcodes,
and stops before downstream counter work.

`native_original_counter_consumption.py` executes the
unmodified original ARM64 counter loop under Unicorn, starting
at `0x314298` and stopping **before** the original diagnostic
(`0x3142f0`) or cleanup (`0x314340`). Twelve exact opcodes
are pinned. Sixteen synthetic scenarios cover:

- Null and allocated empty vectors;
- Valid counter values 1, 2, larger and `INT_MAX`;
- Initial values 0, negative and `INT_MIN`;
- Duplicate coordinates and consecutive decrements;
- A later failing pair after earlier successful in-place writes;
- Different rows and columns, padded byte strides and cell order.

The source-executed corpus comprises **16 cases, 27 attempts,
21 committed counter writes and 6 diagnostic branches**.
Each original trace records the loaded old counter and post-`SUBS`
W11 result, final table contents, and original exit PC. The Rust
companion holds a compact oracle that omits only the full per-case
instruction trace (kept in the public-runner artifact), retaining
the trace start/end PC and instruction count.

The original diagnostic handler body, vector frees, complete caller,
original captured masks and camera inputs, imported Bionic RNG/math,
and final stitching output are **not executed**. The Rust counterpart
is a bounded isolated parity model; it has additional safe pointer
bounds checks beyond the original. **Full 1:1 Photo Sphere parity is
not established.** Live stitching is unchanged.

All GitHub Actions are executed in public `Persie0/Playground`;
private checkout is read-only using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

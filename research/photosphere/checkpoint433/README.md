# Photo Sphere checkpoint433 — original fourth matcher ABI does not pass its final pair owner directly

## Checked source execution receipt

[Public Playground source-only validation #43056729743](https://github.com/Persie0/Playground/actions/runs/43056729743) passed the recorded original ARM64 four-image receipt from [checkpoint426 #43046378909](https://github.com/Persie0/Playground/actions/runs/43046378909), pinned Google Camera 8.8.225 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint395–426 already captured the **actual original `X0..X7` registers at AddImage's `0x11db88` callsite** into the original `0x120600` high-level pair matcher for all three fourth-image candidates 0, 1, 2. The same source-native execution captured the real accepted 128-byte pair-owner C++ addresses from the original `0x122384` point-row writer for candidates **[0,3]** (11 rows) and **[2,3]** (19 rows). Checkpoint433 compares these numeric original VM addresses **directly**, with no made-up pointer identity.

Original source-only `CHECKPOINT433_ORIGINAL_MATCHER_PAIR_OWNER_ABI_PASS` result:

```json
{"0": [], "2": []}
```

For both accepted native fourth-image pairs, **none** of the eight raw original ARM64 `X0..X7` input register values at `0x11db88` equals its later actual 128-byte owner address at `0x122384`.

This is a precise **negative ABI finding**, not proof that no indirect pointer/reference exists. The accepted output owner may be allocated, built, stored in an existing container, nested in a passed struct, or reached through a different register/stack slot. Determining that producer requires an earlier dynamic owner-construction trace. The xN values from a single VM are not meaningful real-device pointers and are not to be ported to production Rust.

## Relation to checkpoint432

[Original ARM64 replay #43054974183](https://github.com/Persie0/Playground/actions/runs/43054974183) established status0 **before the first 28-byte point-row append** for both accepted fourth pairs and no later native writes to their `owner+0x40` status field. Checkpoint433 shows that the exact accepted pair owner was **not directly equal to any original high-level X0–X7 input register**. Thus, simply moving the checkpoint432 status observer to `0x11db88` and watching one of those eight register values as though it were the pair owner would be incorrect.

The next useful source target is the creation/return of the accepted pair record within `0x120600` and its native helper call chain, with source instruction-level receiver provenance, **not** an unsupported assumption that an input register aliases the final pair owner. This checkpoint executes no new proprietary native code, no real Ceres, no device-level capture; it only performs an independent numerical comparison of an earlier verified source trace.

All GitHub Actions were in public `Persie0/Playground`; no private repository actions. The original proprietary APK and ELF were not accessed in this source-only check and are not archived. No production Rust changes.

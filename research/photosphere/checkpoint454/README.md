# Photo Sphere checkpoint454 — original 216-byte Ceres auxiliary continuation, bounded static CFG

## Scope

Checkpoint453 [public source-original native execution #43484003007](https://github.com/Persie0/Playground/actions/runs/43484003007) proved that the original 0x133b48 wrapper / 0x1342ec internal constructor really requested 192, 56 and 216 bytes, filled the 192-byte PImpl prefix and all-zero 56-byte auxiliary object, and stopped **before** 0x1399c0. Its wrapper/pointer attachments and all AddResidualBlock calls were not executed.

The next actual source dependency is the original ARM64 auxiliary entry **0x1399c0**, with a **0x139a30** helper and a separate **0x17f494** continuation. Executing any of them requires identifying indirect targets, allocator/callback dependencies, return/stack behavior and ownership effects first.

## Added original binary scanner

`scan_original_auxiliary_continuation.py` pins the exact original GCam 8.8.225 arm64 `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
It verifies original ARM64 ELF segments and original owner-attachment opcodes, decodes the source ranges:

- `0x133b48..0x133b74` — Ceres Problem wrapper.
- `0x13435c..0x134394` — 216-byte allocation, native auxiliary handoff, pending owner attachment.
- `0x1399c0..0x139ad0` — auxiliary entry and nested helper.
- `0x17f494..0x17fc94` — bounded auxiliary continuation inventory.

The scanner reports all original opcodes, direct calls, conditional branches, returns, indirect transfers and jumps outside the scanned ranges. Its bounded control-flow graph follows direct in-window branches but **never assumes** that an out-of-window edge returns. It does **not** execute source code, insert heap fields or claim fully traced control flow.

## Verified original source-static auxiliary path

[Public source-only run #43613088327](https://github.com/Persie0/Playground/actions/runs/43613088327) **passed** with original APK and ELF SHA256 checks; a second [public opcode detail run #43613222859](https://github.com/Persie0/Playground/actions/runs/43613222859) also **passed**. The native original instruction sequence is:

```text
0x1399c0  save LR/X19; preserve 216-byte X0 pointer
0x1399c8  BL 0x139a30   native helper writes initial +0 vtable
0x1399cc  ADRP 0x3fe000
0x1399d0  ADD X8,X8,#0x528
0x1399d4  ADD X8,X8,#0x10
0x1399d8  STR X8,[X19],#8   overwrite final +0 vtable (0x3fe538)
0x1399dc  MOV X0,X19        pass original auxiliary +8
0x1399e0  restore LR/X19
0x1399e4  B 0x17f494       direct tail, no synthetic return
0x17f494  native vector zero + flag initializer
0x17f49c  STR XZR,[X0,#0x80]
0x17f4a0  STRB W8,[X0,#0x88] (W8=1)
0x17f4a4..0x17f4b8  native zero stores
0x17f4bc  RET               returns to 0x134384
0x134384  STUR X20,[X19,#-0x88]  PImpl+0x28 auxiliary attachment
0x133b64  STR X20,[X19]         wrapper = PImpl
```

The nested `0x139a30` is five instructions: it computes and writes the original initial vtable `0x3fe570` at the auxiliary base, then returns. The outer helper overwrites this with `0x3fe538`. The tail is a genuine **11-instruction leaf**, with no indirect transfers or calls; it zero-initializes the exact source instruction ranges `aux+8..aux+0x8f` and `aux+0x98..aux+0xd7`, and writes the original byte `1` at `aux+0x90`. The apparent uninitialized `aux+0x91..aux+0x97` gap is intentionally **not** assumed to be zero without native evidence.

These are decoded source instructions only. The separate opt-in `live_original_problem_constructor.py` follows this source path in the same original four-image VM and will only mark constructor completion on a natural source return and direct native owner-field checks. It retains checkpoint453's earlier stop-before-auxiliary probe as an independent regression control.

## Original vs. unverified

The proof obligation is to use the original source auxiliary code and complete `0x134384` and `0x133b64` owner pointer writes, preserving the source native six-pair records and their 86 observations. Only after confirming this is it legitimate to pass a native-owned `Problem` PImpl to `0x133ba0` / `0x134720`. Any unresolved import, allocator, vtable, helper, indirect branch or tail must remain fail-closed. The snapshot 453 performs neither native auxiliary execution nor actual residual registration.

Validation should run only in public `Persie0/Playground`. Use SHA-pinned, read-only private `Persie0/decompile` checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Do not upload original APK or ELF; source-only disassembly receipts can be uploaded after deleting proprietary binaries.

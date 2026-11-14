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

## Original vs. unverified

The proof obligation is to use the original source auxiliary code and complete `0x134384` and `0x133b64` owner pointer writes, preserving the source native six-pair records and their 86 observations. Only after confirming this is it legitimate to pass a native-owned `Problem` PImpl to `0x133ba0` / `0x134720`. Any unresolved import, allocator, vtable, helper, indirect branch or tail must remain fail-closed. The snapshot 453 performs neither native auxiliary execution nor actual residual registration.

Validation should run only in public `Persie0/Playground`. Use SHA-pinned, read-only private `Persie0/decompile` checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Do not upload original APK or ELF; source-only disassembly receipts can be uploaded after deleting proprietary binaries.

# Photo Sphere checkpoint454 — original ARM64 Ceres Problem constructor completed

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

These original opcodes were first decoded statically; the separate opt-in `live_original_problem_constructor.py` subsequently executed the real native helper and tail as part of the complete source-original constructor. It retained checkpoint453's earlier stop-before-auxiliary probe as an independent regression control.

## Verified original source-native constructor completion

[Public Playground run #43613814121](https://github.com/Persie0/Playground/actions/runs/43613814121) **PASSED** with checksum-verified original Google Camera 8.8.225 APK and `liblightcycle.so`, pinned private source commit `ed95f01a01205b4510861cd07bd6e767dcf11e17`, public-only workflow [PR #70](https://github.com/Persie0/Playground/pull/70), and no private GitHub Actions.

The exact-original four-image VM independently ran both checkpoint453's bounded stop-before-auxiliary prefix and then a **second, full source-original Problem constructor** with declared test-supplied `X0 = original solver SP+0x4a0`. It executed the original wrapper `0x133b48`, PImpl `0x1342ec`, native helper `0x139a30`, auxiliary `0x1399c0`, tail `0x17f494..0x17f4bc`, and returned through original `0x134384` and `0x133b64` to the caller's test return sentinel. The test **did not patch heap-owned Ceres fields** or replace the native auxiliary body, and observed requested allocations `[192,56,216]` at actual source BL callsites (not at allocator entry hooks).

Validated source-native values: temporary auxiliary vtable `0x3fe570`, final vtable `0x3fe538`, verified initialized byte ranges and `aux+0x90 = 1`, `PImpl+0x70 = aux56`, **`PImpl+0x28 = aux216`** and **`[SP+0x4a0] = PImpl`**. Native-produced source object checksums, fixed to this same VM fixture:

```text
192-byte PImpl SHA256: b945968ccc48a53ea2fde69bf94f181296409fc5b9e37ca98c36f553747a37de
216-byte auxiliary SHA256: ae4545a88e29f789970220486491b0bb1581fb05a3c76e0aa312f3c9b5b33bc4
```

All 6 original matcher-owned pair records remained source-owned and untouched, original statuses `[0,0,0,0,2,0]`, genuine point counts `[25,15,16,11,0,19]` (86 total), original provider child cameras unchanged, no modification of matcher-owned nested point or line vectors. Checkpoint453's independent stopped prefix still passed, preserving proof of what was *not* previously executed. The old owner attachments are now proven native-executed **only on this bounded test-supplied constructor entry**, not through the naturally initiated entire solver camera/sensor prologue.

**Not executed or proven:** Calling `0x133ba0` / `0x134720` with this newly constructed source Ceres Problem PImpl; original `0x133bd0` parameter-block lookup/creation on all four parameter pointers; the native 32-byte residual owner insertion; 86 source point residual AddResidualBlock registrations; native residual/Jacobian numerical evaluation; complete Ceres solve, original Android capture/exposure or panorama output. The source PImpl is constructed, but the production `PhotosphereRust` optimizer must not claim full GCam parity.

**Next checkpoint455:** Feed the truly native-owned wrapper/PImpl into the *first* original `0x128e04 BL 0x133ba0` registration on the existing same-VM source first-point handoff, explore `0x134720` only to an independently pinned bounded source branch, and fail closed on unresolved parameter-block owners, Ceres internal state or imported helper behavior. Do not fake PImpl fields or bypass source-native ownership.

Validation must run only in public `Persie0/Playground` with SHA-pinned, read-only `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The original APK and ELF were deleted before source-only artifacts, as confirmed by the public workflow.

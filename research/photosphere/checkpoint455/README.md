# Photo Sphere checkpoint455 — original first AddResidualBlock native entry

## Original binary source and starting evidence

Uses original Google Camera 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` ARM64 SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Public original static run [#43630885081](https://github.com/Persie0/Playground/actions/runs/43630885081) verified exact original source opcodes for the previously stopped first Ceres handoff:

```text
0x128e04  BL   0x133ba0    original first native cost registration call
0x133ba0  LDR  X0,[X0]     read original constructed stack wrapper's PImpl
0x133ba4  B    0x134720   native implementation (not a synthetic shim)
0x13473c  CBZ  X1,0x134c50     reject null cost owner
0x134740  LDP  X9,X8,[X1,#8]  source four-int32 parameter size vector
0x13475c  CMP  X24,X0     compare sizes vector count to W4=4
0x134760  B.NE 0x134c70  reject mismatch
0x13476c  LDRB W8,[X19,#0xd]  source native Problem flag
0x134770  CBNZ W8,0x134804
0x13477c  CBZ  W22,0x1347f4    zero count branch
0x134780  TBNZ W22,#31,0x134cac  invalid negative count
0x134784  LSL  X26,X27,#1
0x134788  MOV  X0,X26
0x13478c  BL   0x3f19f4  FIRST UNRESOLVED ALLOCATOR BOUNDARY
```

The original parameter lookup path begins at `0x134854 BL 0x133bd0` after additional 32-byte allocation, copy/sort and temporary parameter object operations. This checkpoint does *not* skip these native dependencies.

## Bounded same-VM execution design

Enable `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES455=1` to activate every previous original four-image matcher, source option, camera getter, first-point wrapper, and separate 454 constructor proof.

The original first eligible `0→1` pair reaches `0x128e04` with source-written 56-byte cost wrapper, original HuberLoss(35), 40-byte point observation cost data, source-owned four parameter addresses and four parameter sizes `[4,4,2,1]`. With the original 451 caller ABI still preserved, construct the original `SP+0x4a0` Ceres Problem wrapper using the already *source-executed* checkpoint454 `0x133b48` constructor, retaining native pointer attachment only for this bounded experiment. Its original opcode paths, 192/56/216-byte allocations and native PImpl/auxiliary field invariants are verified.

Run `0x128e04` and its **unmodified source-original** forwarder and Ceres entry, with an exact expected-PC whitelist. Stop at `0x13478c` **before** the scratch allocator actually executes, to avoid silently bypassing an unverified copy/sort/parameter-object pipeline. Observe the native PImpl reference, original cost and loss pointers, four accepted size entries, source option flag, original 32-byte upcoming allocator request, and unchanged 86 matcher-owned observations, original six-pair statuses and four cameras.

Only the 0→1 pair is evaluated beyond checkpoint451. The other accepted pairs retain their previous source-first-point handoffs; the status-2 pair remains skipped. All fixture register context, borrowed caller stack and previous stack wrapper contents are restored after the bounded call. The new heap objects are produced by unmodified source-native constructor code, never fabricated or patched by Python.

**This does not prove native residual allocation/registration or any Ceres numerical optimization.** In particular, `0x13478c` itself is not executed and `0x133bd0` parameter lookup is still untouched. Android capture/exposure and panorama pixels remain outside the fixture.

## Validation protocol

Use only public `Persie0/Playground` GitHub Actions, checking out exact private `Persie0/decompile` commit read-only via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK and ELF hashes. Delete proprietary APK and ELF before source-only receipts, including on failure. No private Actions.

## Verified public original native execution — 14 November 2026

[Public Playground run #43631465155](https://github.com/Persie0/Playground/actions/runs/43631465155) **PASSED** original GCam 8.8.225 APK/ARM64 ELF SHA256 checks, original four-image source-native matcher/graph/postgraph and camera regressions, checkpoint453 bounded PImpl, checkpoint454 complete source Problem constructor and first checkpoint455 Ceres entry. Public workflow [PR #74](https://github.com/Persie0/Playground/pull/74) uses a read-only exact research checkout SHA `4563b49d9194e1fcc1926b8dd3e59026ff61ec69`; no private Actions ran.

The original native 451 callsite `0x128e04` genuinely executed its source BL; `0x133ba0` dereferenced the native 454 stack-wrapper PImpl; `0x133ba4` transferred to the original `0x134720` implementation. All **31 source instruction-entry PCs** matched the verified whitelist, through `0x13478c` and no further. On the source path, the native cost owner was nonnull, the size-vector check passed with `[4,4,2,1]`, four parameter pointers remained identical to source-original 451, the PImpl option byte `+0xd` read zero, and the native upcoming allocation request was exactly **32 bytes**. The 32-byte allocator at `0x13478c` was **not executed**. The source first `0x133bd0` parameter-block lookup and any Ceres registration remained unexecuted.

The source native 192-byte PImpl remained unchanged within the bounded entry, source 216-byte auxiliary retained native checksum `ae4545a88e29f789970220486491b0bb1581fb05a3c76e0aa312f3c9b5b33bc4`. Original six pair statuses were `[0,0,0,0,2,0]`, 28-byte source-owned row counts `[25,15,16,11,0,19]` (86 total), first original matcher row bytes unchanged, original native cameras/provider snapshots and FOV preservation regressions passed.

**Parity scope:** Proven source-native AddResidualBlock dispatch and pre-allocation validations only; *not* residual creation, four parameter block registration, numerical residual/Jacobian evaluation, a complete Ceres solve, device capture/exposure or final panoramic image equivalence.

## Next

Complete original 32-byte scratch allocation, original `0x3fbb60` copy and `0x3cedb0` sorting behavior with real source evidence, then continue to the first original `0x133bd0` parameter-block lookup. Do not port speculative Ceres behavior into PhotosphereRust.

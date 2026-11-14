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

## Next

Complete original 32-byte scratch allocation, original `0x3fbb60` copy and `0x3cedb0` sorting behavior with real source evidence, then continue to the first original `0x133bd0` parameter-block lookup. Do not port speculative Ceres behavior into PhotosphereRust.

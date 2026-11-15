# Photosphere checkpoint461 — original second Ceres parameter through nonempty tree

## Scope and starting evidence

Checkpoint460 [public native run #43655761978](https://github.com/Persie0/Playground/actions/runs/43655761978) **passed** original source ARM64 first Ceres parameter-keyed red-black-tree insertion, first native root rebalance, first auxiliary owner vector write, first parameter-block `0x133bd0` return, and real caller handoff `0x134858`. The original first 80-byte node has dimension 4; its 48-byte RB tree root and one 8-byte auxiliary pointer are source-original, not synthesized. Original six pair statuses are `[0,0,0,0,2,0]` with 86 total original matcher-owned 28-byte points `[25,15,16,11,0,19]`.

The original source instruction scanner in checkpoint459 checked `0x133bd0..0x133f10` and `0x134840..0x134a10`. The checkpoint460 source scanner covered `0x133ddc..0x133fbc` and rebalance `0x110170..0x1103b0`. The original pointer-overlap helper was independently verified in [public Playground static run #43658333161](https://github.com/Persie0/Playground/actions/runs/43658333161): both candidate nonempty-tree callsites `0x133d68` and `0x133d84` branch to native `0x134004`. On non-overlapping parameter buffers the original helper executes `0x134004..0x134048` and returns without entering the error arm at `0x13404c`. These source scans verified the original Google Camera 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and native ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New bounded native source continuation

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES461=1` to enable original prerequisite stages 454–460 and run the new checkpoint461 native probe in the **same four-image source VM**.

Starting exactly at the source original `0x134858` first-parameter lookup return:

- Execute `0x134858..0x134868` to advance the four-element parameter loop and write the original first Ceres 80-byte object pointer into the source-created 32-byte temporary result buffer.
- Execute the original next `0x134840..0x134854` caller arguments: `X0` is the original Ceres Problem PImpl, `X1` is the original *second* camera parameter-data pointer, and `W2=4`. The source Ceres PImpl and all parameter byte pointers come from the previous genuine native construction and graph-owned cameras.
- Execute original `0x133bd0` Ceres parameter-owner search through the **nonempty**, pointer-keyed Ceres red-black tree (one entry). Verify source original comparison against the first parameter pointer; no artificial tree or branch bypass.
- Execute the original `0x134004` parameter-span overlap checker through its source-original no-overlap return before taking the second object allocation branch. The helper compares the original 4-double memory ranges of the first and second camera parameters, and its exception/error branch is forbidden on this verified distinct-parameter fixture.
- For a genuinely distinct, non-overlapping second parameter, execute the original `0x133d88/0x133d8c` second 80-byte Ceres parameter-owner malloc call and the original `0x133d90..0x133dd0` source metadata writes. **Stop immediately before `0x133ddc`**, so this second parameter object is initialized but not registered in the tree.

Native source instruction identity and a whitelist of source-original caller and tree-search addresses are required. Any unexpected original callsite, exception branch, allocation or incorrect 80-byte size fails closed. The existing host VM implements the imported allocator (not native Android Bionic), while every Ceres caller/lookup/metadata instruction is from the original ELF. No 80-byte Ceres object, tree link, camera pointer or source metadata is injected by Python.

At the bounded stop the verified first RB root (48 bytes), first 80-byte parameter object, original auxiliary owned pointer-vector, PImpl tree header/count=1, source input four-pointer words, first matcher-owned 28-byte observation and source cost/loss objects must remain unchanged. The result 32-byte temporary vector must now contain exactly `[first_parameter_owner,0,0,0]` from genuine caller `0x134864`.

## Limits

This checkpoint does **not** execute second owner tree insertion, its native return, third/fourth parameter lookup (remaining dimensions 2 and 1), full residual ownership or registration, nonlinear Ceres solver or final panorama. It does not establish Android native imported allocator behavior. PhotosphereRust should not be changed based only on these ownership-side observations.

## CI

Only run original SHA256-checked four-image native work in public `Persie0/Playground` Actions. Private `Persie0/decompile` research must be checked out at an **exact pinned source SHA**, read-only, with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Delete original APK/ELF before any source-only diagnostic artifact. All earlier native matcher and Ceres ownership checkpoints must pass alongside the new second parameter receipt. **Do not merge** until public native validation succeeds.

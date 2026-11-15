# Photo Sphere checkpoint462 — second original Ceres parameter ownership

## Source baseline

The previous [public original-native checkpoint461 #43658701165](https://github.com/Persie0/Playground/actions/runs/43658701165) verified 103 ARM64 source-PC visits from caller `0x134858`, through the second Ceres parameter's nonempty-tree lookup and original non-overlap checker `0x134004`, into a second source-initialized 80-byte parameter object. It stopped BEFORE `0x133ddc` source RB-tree insertion. First 80-byte parameter ownership is already registered in the original PImpl red-black tree and original auxiliary vector (checkpoint460).

The unchanged original GCam 8.8.225 APK SHA256 is `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, and `liblightcycle.so` SHA256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Earlier public SHA-gated ARM64 static scans 459–461 identified the original source `0x133ddc..0x133f5c` Ceres tree-insertion body, `0x110170` balancing helper, and host-import callsites.

## Checkpoint462 source-original native execution

Opt in using `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES462=1`; this automatically enables the original 454–461 prerequisite stages in the SAME four-image VM.

This stage resumes exactly at the second original parameter's `0x133ddc` source-PC stop, after the second 80-byte Ceres object was created and verified:

1. Follow the genuine nonempty-tree insertion branch: existing first parameter data pointer is strictly less than the second pointer, so the source code takes the right-child slot `first RB node+8` of the existing black root. Original `0x133e4c BL #0x3f19f4` requests a **48-byte** second tree node; original `0x133e50..0x133e60` constructs and links the node with original key and 80-byte Ceres object pointer.
2. Call source original `0x133e84 BL #0x110170` red-black-tree rebalance. The original root is already black and the new right child becomes red; original `0x1101a4..0x1101ac` takes the black-parent early-return branch, with **no rotation** in this exact two-node fixture.
3. Original `0x133e88..0x133e94` writes original tree count=2. The first root/leftmost pointers are unchanged; only the source first root's right-child link and PImpl tree size change.
4. Original `0x133eb4..0x133f34` grows the source parameter-owner auxiliary vector from capacity one to **two 8-byte pointers**. The original code requests a 16-byte vector allocation at `0x133ef8`, places the second source 80-byte parameter-object pointer at new vector index one, runs source `0x133f28 BL #0x3fbb60` imported 8-byte memmove for first ownership pointer, updates original begin/end/capacity, and invokes original `0x133f3c BL #0x3f1a98` imported free on the old 8-byte array.
5. Execute source original `0x133f40..0x133f5c` restoring caller registers and original `RET` to caller `0x134858`; STOP BEFORE caller instruction executes or third (dimension=2) lookup begins.

An exact source-PC trace, source instruction opcode signatures, original 48-byte child-parent/color/key/value bytes, original PImpl tree size, both original 80-byte Ceres objects, updated auxiliary owner vector, real imported malloc/memmove/free callsites and source output-pointer array are checked. Source camera four-pointer input array, matcher 28-byte point, native cost/loss, original PImpl fields outside size and first-child link remain identical. No Ceres object or data structure is synthesized by the probe.

## Verified original-native execution — 15 November 2026

[Public original native Playground run #43661121871](https://github.com/Persie0/Playground/actions/runs/43661121871) **PASSED**, including original GCam APK and ELF SHA256 integrity, source-original native checkpoints 454–461, original six matcher statuses `[0,0,0,0,2,0]`, 86 source-owned original 28-byte matcher points, all four provider camera invariants, first source point, Ceres cost/loss owners and original parameter input pointers. The public-only workflow was introduced by [Playground PR #98](https://github.com/Persie0/Playground/pull/98), with read-only private source pinned to SHA `6ddb9bf21a2b034cdd064ec4fa5f2255a754f654` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private-repository Actions ran; original APK/ELF deleted before source-only artifacts.

The original ELF executed **93 real ARM64 instruction entry points** from `0x133ddc` to caller stop `0x134858`. Source `0x133e4c` allocated a new 48-byte second tree node, `0x133e60` installed it as original first RB root's right child, and real source balancing helper `0x133e84 BL #0x110170` used the **existing black parent's fast return** through original `0x1101a4..0x1101ac`, making the second child red with no rotation. The original Ceres PImpl maintained the first root and leftmost pointer, updated the tree count from one to two, and had no other changed bytes.

The source-native `std::vector` path allocated **16 bytes** at `0x133ef8` for `[first 80-byte Ceres owner, second 80-byte Ceres owner]`, executed original `0x133f28 BL #0x3fbb60` to host-mapped copy the prior eight-byte pointer, and source `0x133f3c BL #0x3f1a98` to host-mapped free the old eight-byte buffer. The native routine returned to original `0x134858` by executing source `0x133f5c RET`, but caller `0x134858` itself remains unexecuted.

Fixture second 48-byte RB-tree node address `0x7829de80`, SHA256 `c32a0c91d3df61536cb745fca68b92e0c7a1035238ca4fac26b645c1e955ceaf`. Source-created two-owner 16-byte auxiliary vector address `0x7829deb0`, SHA256 `567365f39febea679e054cf0cafc959b8495b22a98bbd6e0aeb86eb41a6aeeba`. These are **fixture-specific pointers**, not fixed native ABI addresses. Both source-created 80-byte Ceres owner objects, original cost/loss and first 28-byte observation, four source camera parameter pointer words and the 32-byte first-only caller result array remained unchanged at the bounded stop.

The second dimension-4 native Ceres parameter is therefore now registered alongside the first in original Ceres ownership structures, under declared host-import assumptions. Third/fourth native parameter registration (`[2,1]`), real Ceres residual registration and numerical optimizer remain outside this verified boundary.

## Limits and validation

Imported malloc, memmove and free are the **existing declared VM host-service substitutes**, not proof of original Android Bionic behavior. No third/fourth source parameter lookup (dimensions `[2,1]`), Ceres residual block registration, actual nonlinear solver, exposure normalization or device panorama parity is claimed.

Native validation and prior-regression checks run exclusively via the public `Persie0/Playground` GitHub Actions repository with exact read-only private source SHA pinned by `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Both original APK and original ELF SHA256 are checked; proprietary original binaries are removed before source-only artifacts. No private GitHub Actions. No PhotosphereRust edits before genuine output-relevant source parity evidence.

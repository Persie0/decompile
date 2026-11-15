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

## Limits and validation

Imported malloc, memmove and free are the **existing declared VM host-service substitutes**, not proof of original Android Bionic behavior. No third/fourth source parameter lookup (dimensions `[2,1]`), Ceres residual block registration, actual nonlinear solver, exposure normalization or device panorama parity is claimed.

Native validation and prior-regression checks run exclusively via the public `Persie0/Playground` GitHub Actions repository with exact read-only private source SHA pinned by `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Both original APK and original ELF SHA256 are checked; proprietary original binaries are removed before source-only artifacts. No private GitHub Actions. No PhotosphereRust edits before genuine output-relevant source parity evidence.

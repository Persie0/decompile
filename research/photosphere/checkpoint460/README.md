# Photosphere checkpoint460 — original Ceres first RB-tree insertion and parameter-vector registration

## Verified prerequisites

[Checkpoint459 native original run #43649219242](https://github.com/Persie0/Playground/actions/runs/43649219242) proved the first source GCam Ceres 80-byte parameter object, its source-original pointer and dimension-4 metadata, and original `0x133ddc` tree-insertion boundary after **40 source-PC visits**. No tree insert, native return or Ceres residual execution was claimed at that boundary. Earlier original four-image matcher/constructor validations retain six matcher statuses `[0,0,0,0,2,0]`, source-owned point counts `[25,15,16,11,0,19]` (86 total), the first real cost/loss owners and all camera provider sources.

[Original source opcode scan #43654609745](https://github.com/Persie0/Playground/actions/runs/43654609745) **PASSED**, with exact original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and native `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Static windows: original first owner `0x133ddc..0x133fbc` and original red-black balancing helper `0x110170..0x1103b0`. No original ELF instructions are patched.

## Source original first-object insertion and return

The new opt-in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES460=1` continues the SAME live source four-image VM after checkpoint459 at original `0x133ddc`:

- Original empty-tree branch `0x133de0 -> 0x133e28 -> 0x133e48`; 48-byte native red-black map node requested at `0x133e4c BL #0x3f19f4`. Imported allocator is the explicitly declared VM host service, not the original Android Bionic implementation.
- Original `0x133e50..0x133e60` source writes the tree-node key, parent, and root pointer. The real `0x133e84 BL #0x110170` enters original balancing helper. For this verified empty first tree, `x1==x0`, and the original helper's first-root case `0x110170..0x11017c` marks the root black and returns via original `0x11030c RET`.
- Original source `0x133e88..0x133e94` increments the tree count to one and binds the genuine 80-byte parameter object to the 48-byte map node. Original `0x133e98..0x133f34` grows the original auxiliary parameter-pointer vector from empty to one entry with the source-requested 8-byte allocation, and appends the original object pointer.
- Original `0x133f40..0x133f5c` restores registers/stack and returns to source caller `0x134858`. The probe **stops before** caller `0x134858` executes, so parameter 2 and later Ceres residual registration remain unexecuted.

The probe enforces an exact source-PC sequence and pinned opcode identities, source-owned 48-byte first tree node children/parent/color/key/value, actual Ceres PImpl tree root/leftmost/count and original auxiliary begin/end/capacity, one source parameter entry of size=4, unchanged 80-byte object and unchanged original source camera parameter pointer array, first 28-byte point, cost/loss, and temporary result vector. All map/vector writes are executed by the source ELF; Python only observes and verifies them.

## Verified native execution — 15 November 2026

[Public Playground original native run #43655761978](https://github.com/Persie0/Playground/actions/runs/43655761978) **PASSED** exact APK/ELF SHA256 checks, 454–459 original matcher/constructor/registration regressions and the new 460 native first-tree receipt. This followed a failed first run [#43655140452](https://github.com/Persie0/Playground/actions/runs/43655140452): the new 460 source tree stage itself had finished, but the older checkpoint455 after-stage invariant still asserted the entire PImpl was unchanged. Checkpoint460 intentionally changes three PImpl tree-header words. [Public Playground PR #94](https://github.com/Persie0/Playground/pull/94) pinned corrected private source commit `b8547740552464fe22820326d8f6b3f0daa668ba`, which checks precisely that the original `PImpl+0x30/+0x38/+0x40` fields contain the newly source-allocated node/node/count=1 while all other PImpl bytes remain unchanged; older modes preserve their existing all-bytes-unchanged assertion. No original ELF instruction was modified or bypassed.

The actual original source executed **73 native ARM64 instruction entry points**, from `0x133ddc` to the original caller-return stop `0x134858`, including the source `0x133e4c BL #0x3f19f4` 48-byte map node allocation, real original `0x133e84 BL #0x110170` balancing helper and return `0x11030c`, source PImpl tree root/leftmost/count writes (first root marked black), native 8-byte auxiliary parameter pointer allocation at `0x133ef8`, source vector append, and original `0x133f5c RET` to caller. The source-original first 80-byte parameter block (size=4) is now linked both into the PImpl's parameter-keyed red-black tree and the auxiliary owner vector, without any host-synthesized Ceres fields or objects.

Native fixture tree-node address `0x7829ddf0`; 48-byte node SHA256 `0aec669ee7b896c44fd97d962ed95b148986169a89dc50d373dac4b7378da9aa`. Source auxiliary first-parameter vector address `0x7829de20`; eight-byte pointer SHA256 `6d93d562e0df48a609baf862d0a8c7793c2ee37760526efaf939b77332c79aa3`. These are original fixture memory addresses, **not** stable Ceres ABI constants. The original first 80-byte parameter-object bytes, four original camera parameter-pointer words, initial 32-byte result array, first original matcher-owned 28-byte point, cost/loss owners and all unchanged PImpl fields passed raw-memory checks.

The native first-parameter lookup **did execute and return**. Source caller `0x134858` is a stop boundary, however; the subsequent camera parameter owners of dimensions `[4,2,1]` and native Ceres residual registrations remain outside this checkpoint. The imported `malloc` implementation is still the established host VM service rather than original Android Bionic semantics. Proprietary APK and ELF were removed before source-only artifacts; all Actions ran exclusively in public Playground.

## Limitations

Original imported free, malloc, memset and memmove still rely on declared existing host VM services. The subsequent second, third and fourth parameter lookups (source dimensions `4,2,1`), source Ceres residual block creation/registration, numerical optimizer, Android image exposure and panorama output remain unverified. No application/Rust port changes are justified yet.

## Validation and repository policy

The native execution must pass a **public** `Persie0/Playground` Action using the private `Persie0/decompile` source pinned to an exact commit, read-only checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, both source original SHA256 assertions, all prior regression receipts, and original binary deletion before source-only artifacts. No GitHub Actions on the private research repository.

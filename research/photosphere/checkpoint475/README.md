# Photosphere checkpoint475 — native Ceres cost-ownership tree rebalance

## Source boundary

[Checkpoint474](../checkpoint474/README.md) established the original GCam 8.8.225 ARM64 creation of a 48-byte node at fixture address `0x7829e030`: the first residual-vector entry was retained, original PImpl `+0x90`/ `+0x98` linked that node, and node `+0x20` referenced the original cost-function owner. The previously verified native trace stopped **before** `0x134aa8 BL #0x110170`, with X0 and X1 pointing to the new node.

Checkpoint475 extends this *original instruction path* with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES474=1 PHOTOSPHERE_FOURTH_CERES475=1`. All prior native checkpoints are enabled by the checkpoint474 parent mode. It executes the original call and the actual ARM64 rebalance helper in a bounded source VM; it stops at caller return `0x134aac`, **before** executing that caller instruction.

The new `live_residual_ownership_tree_rebalance.py` records helper PCs, native node/PImpl writes, before/after hashes and root color. It asserts the root is the allocated node with the original cost-function owner payload, verifies the root is black, and requires all four registered parameter owners/tree nodes, copied pointer arrays, constructed residual, residual-vector entry, point, cost and loss state to remain unchanged. The original Problem PImpl prefix `+0x00..+0x8f` is byte-for-byte protected. No synthetic register, tree-link, color, or node write is permitted.

This is **not** a second residual append and does not establish all 86 residual blocks, nonlinear solver evaluation, Android Bionic parity, exposure consistency, or panorama pixel parity. No PhotosphereRust change is justified by the ownership-tree helper alone.

## Validation

Run the single integrated original-native regression using **public** `Persie0/Playground` Actions, checkout of an exact private source commit SHA with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and verify original APK/ELF hashes. Remove all proprietary binary content before uploading any source-only log. Treat CI failures as diagnostic; do not claim checkpoint475 verified or merge it into decompile main until a passing original-native receipt exists.

Expected source hashes: APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, ARM64 liblightcycle SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.


## Original native verification — 16 November 2026

The first public [Playground run #43968127583](https://github.com/Persie0/Playground/actions/runs/43968127583) passed exact source checkout, Python compilation, and both original binary SHA256 checks, then identified a missing Python `os` import in the new optional chaining code. It did **not** enter checkpoint475. The corrective research commit was `f755fece508291a929dfb8a663d6fe93639488d1`, adding the required standard-library imports without changing ARM64 execution.

The corrected [public Playground run #43969026102](https://github.com/Persie0/Playground/actions/runs/43969026102) **PASSED every stage** against that exact pinned, read-only private source SHA. It checked the original APK and ELF hashes, executed the original native chain and the first cost-ownership node rebalance, verified all predecessor state and root color, deleted proprietary binary files, and uploaded only a source diagnostic. No private GitHub Actions ran.

Original ARM64 instruction-entry trace (seven PCs):

```text
0x134aa8  bl    #0x110170             original cost-ownership rebalance call
0x110170  cmp   x1, x0               both point to new native 48-byte root
0x110174  cset  w8, eq
0x110178  strb  w8, [x1, #0x18]      original source marks root black
0x11017c  b.eq  #0x11030c
0x11030c  ret
0x134aac  STOP                        caller continuation unexecuted
```

Observed native write: **one byte** at fixture address `0x7829e048` (new node `+0x18`) from `0` to `1`. No Ceres PImpl bytes changed during the helper. The 48-byte node SHA256 changed from `48146729efefdae386785688cd9e3eaa418fb3dcf3ddcb5008ce2461b306bd23` to `199e63bd046d843be917fe3ab46ae5ae6beb39f9a35aa94a348a1427fdb3afb2`, entirely due to the original native color write. The cost-owner payload and node parent/links remained protected; the root still points to this node. All four registered parameter owners/tree nodes, first registered residual owner and auxiliary vector, copied parameter arrays, point/cost/loss and original matcher/camera/provider invariants passed.

**Next checkpoint476:** execute the original caller `0x134aac` onward, verify ownership-tree count and following registration callsites before expanding to additional cost/residual nodes. This is still not complete Ceres registration, optimization or GCam photo output parity.

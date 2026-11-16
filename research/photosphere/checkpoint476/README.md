# Photosphere checkpoint476 — original post-rebalance Ceres ownership caller

## Native predecessor

[Checkpoint475](../checkpoint475/README.md) passed public [Playground run #43969026102](https://github.com/Persie0/Playground/actions/runs/43969026102). The original GCam 8.8.225 ARM64 instruction at `0x110178` wrote `1` to the 48-byte cost-ownership node's color byte `+0x18`, making the first ownership-tree root black; original `0x11030c RET` returned to `0x134aac`. The verified four Ceres parameter owners, first residual-vector entry, cost/loss/point, camera, matcher, and provider state did not change.

## Source-native continuation

Use the opt-in variables `PHOTOSPHERE_THIRD_SHIFT407=2`, `PHOTOSPHERE_FOURTH_CERES474=1`, `PHOTOSPHERE_FOURTH_CERES475=1`, and `PHOTOSPHERE_FOURTH_CERES476=1`.

The new `live_cost_ownership_caller.py` enters the *same live native ARM64 VM* at `0x134aac` after 475's verified helper return. It decodes and executes only original caller instructions in `0x134aac..0x134cff`. It stops **before** any next `BL`, `BLR`, `RET`, `BR`, or unconditional branch leaving the bounded caller. The precise stop PC, opcode, call arguments, native writes, PImpl changed offsets, original cost-tree node hashes and candidate ownership count before/after are recorded. No imported call is emulated without prior verification and no Ceres memory is written by the Python observer.

The original ownership-tree header and root `PImpl +0x90/+0x98` must continue referencing the genuine allocated cost node, which retains its black root color and cost-owner payload. Mutations to the 192-byte PImpl may occur only in the independently observed ownership-tree region `+0x90..+0xbf`; the verified parameter tree and earlier PImpl prefix stay unchanged. The existing four 80-byte Ceres parameter owners, their four 48-byte parameter tree nodes, pointer arrays, first 32-byte residual metadata, first auxiliary residual-vector entry, point, cost, loss and camera/provider predecessor state must remain intact. The word `PImpl+0xa0` is recorded as **candidate ownership-tree count** by analogy with the verified parameter tree offset; do not infer its semantics until the original native trace confirms it.

An ownership map insertion is **not** proof all 86 residuals have been registered; it is not native Ceres residual evaluation or solver convergence. Nor does it imply exposure-brightness matching or panorama pixel parity. Do not modify PhotosphereRust solely to imitate internal Ceres tree bookkeeping.

## Validation policy

Use public `Persie0/Playground` GitHub Actions only, with the exact-source SHA pinned in a read-only private repository checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Always delete the original binaries before any artifact upload. Merge only after an exact-SHA public source-native run passes.

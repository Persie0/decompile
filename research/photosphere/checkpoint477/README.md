# Photosphere checkpoint477 — second source-native 48-byte ownership node

## Verified original ARM64 boundary

[Checkpoint476](../checkpoint476/README.md) passed in [public Playground run #43975233187](https://github.com/Persie0/Playground/actions/runs/43975233187). The native first cost-ownership tree count at original Ceres Problem PImpl `+0xa0` increased from 0 to 1, and the first 48-byte node metadata count at `+0x28` increased from 0 to 1. The original caller then took the second empty ownership-tree branch (`0x134ad8..0x134b28`) and stopped **before** `0x134b2c BL #0x3f19f4` with `X0=0x30` (48 bytes).

## Checkpoint477 scope

Use `PHOTOSPHERE_THIRD_SHIFT407=2` with `PHOTOSPHERE_FOURTH_CERES474=1`, `PHOTOSPHERE_FOURTH_CERES475=1`, `PHOTOSPHERE_FOURTH_CERES476=1` and `PHOTOSPHERE_FOURTH_CERES477=1`. This opt-in preserves the historical standalone stop behavior of checkpoints 474–476.

The new `live_second_ownership_node_allocator.py` continues **the same live original source ARM64 VM** at `0x134b2c`. It pins the original `BL #0x3f19f4`, executes that call with the existing declared **host-substituted malloc** import (not Android Bionic), and observes its native caller return to `0x134b30` and the actual second 48-byte allocation. It then executes only source instructions inside the bounded caller `0x134b30..0x134cff` until a new BL, BLR, BR, RET, or external unconditional branch. It records the original trace, PC, stop opcode and X0..X7; source writes to the second node and the native PImpl ownership tree; original payload bytes and SHA256; and whether the second node's `+0x20` payload refers to the known source Huber-loss owner. This is a **pointer-provenance comparison**; no loss-tree semantics are declared without observing native writes.

The first ownership tree (`PImpl +0x90/+0x98/+0xa0`) and its black original 48-byte cost-node (including the native count 1) are preserved byte-for-byte. Any source PImpl mutations must lie in the separate candidate second-ownership region `+0xa8..+0xbf`. Four registered Ceres parameter owners, four parameter-tree nodes, copied source pointer arrays, the first constructed residual and its vector entry, point observation, cost and Huber-loss owners, camera/matcher/provider state must remain unchanged. No bytes are synthesized by the Python observer.

The new node is **not assumed inserted** merely because allocation succeeded. Receipt fields separately report allocation, actual original native payload changes, pointer provenance, and whether the observed second root points to the node.

## Public validation and limitations

Run through **public `Persie0/Playground` GitHub Actions only**, read-only checkout of the exact private research commit SHA with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, remove proprietary binaries before uploading source-only diagnostics.

A second 48-byte ownership node is **not** proof that 86 source residual observations are registered, that Ceres evaluates the cost/Jacobian or executes nonlinear optimization, or that exposure-brightness and final panorama pixels match GCam. No PhotosphereRust port is justified until original source behavior connects to measurable app-visible output.

**Do not merge before exact-SHA public original-native validation passes.**

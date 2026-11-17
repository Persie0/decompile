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


## Source-native validation — 17 November 2026

The public [Playground run #44118233582](https://github.com/Persie0/Playground/actions/runs/44118233582) **PASSED every stage**, using read-only exact private research-source SHA `d6bd0980af168093ec2ed25d08e007650db145d5`. It verified the GCam APK and ARM64 ELF hashes, Python compilation, replayed the original 474–476 predecessor chain and this new checkpoint477, checked all protected source-state invariants, removed the proprietary original binaries and uploaded only the source diagnostic. No private repository Actions were run.

The verified original ARM64 **16 instruction-entry events**, including the declared VM malloc import, were:

```text
0x134b2c  bl  #0x3f19f4                 request 48 bytes, X0=0x30
0x3f19f4  host-malloc-import           declared VM substitute, not Bionic
0x134b30  str  x20, [x0, #0x20]       source writes Huber-loss owner pointer
0x134b34  mov  x21, x0
0x134b38  str  wzr, [x0, #0x28]       initialize node metadata
0x134b3c  stp  xzr, xzr, [x0]         clear both links
0x134b40  str  x23, [x0, #0x10]      source writes tree sentinel parent
0x134b44  str  x0, [x22]             source writes second tree root
0x134b48  ldr  x8, [x19, #0xa8]
0x134b4c  ldr  x8, [x8]
0x134b50  cbz  x8, #0x134b70
0x134b54  str  x8, [x19, #0xa8]     source updates second tree header
0x134b58  ldr  x1, [x22]
0x134b5c  b    #0x134b74
0x134b74  ldr  x0, [x19, #0xb0]
0x134b78  bl   #0x110170             STOP before original tree-rebalance helper
```

The original allocator returned an aligned 48-byte node pointer `0x7829e060` (fixture address). The source wrote node `+0x20 = 0x7829dae0`, **exactly matching the source Huber-loss owner pointer** propagated from the verified residual construction. Thus the native second ownership tree is proven to contain a node referencing the Huber-loss owner on this path. The node SHA256 changed from `17b0761f87b081d5cf10757ccc89f12be355c70e2e29df288b65b30710dcbcd1` to `ac2636cb6ac1b5f69d81efc742cec4b30bcb3c40717545cff15ffdec578c7f87` by original native writes only.

Exact original node/PImpl writes:

```text
0x134b30  [0x7829e080] +0x20 8B = 0x7829dae0   Huber-loss owner
0x134b38  [0x7829e088] +0x28 4B = 0             node metadata
0x134b3c  [0x7829e060] +0x00 8B = 0             first child link
0x134b3c  [0x7829e068] +0x08 8B = 0             second child link
0x134b40  [0x7829e070] +0x10 8B = 0x7829dc30    tree sentinel parent
0x134b44  [0x7829dc30] PImpl+0xb0 8B = 0x7829e060  second root
0x134b54  [0x7829dc28] PImpl+0xa8 8B = 0x7829e060  second header
```

The native PImpl `(+0xa8,+0xb0,+0xb8)` header changed from `[0x7829dc30,0,0]` to `[0x7829e060,0x7829e060,0]`; only PImpl byte offsets `[168,169,176,177,178,179]` changed. The **root and leftmost header are linked**, but the second tree's root is not yet rebalanced black and its count remains zero at this boundary. The first original cost-function ownership tree and its count=1, all four Ceres parameter owners and tree nodes, the single residual vector entry, constructed 32-byte residual, point, cost and Huber-loss objects, original camera/matcher/provider state remain protected. No Python-written Ceres state or Bionic parity is claimed.

**Next checkpoint478:** call the original `0x110170` RB-tree helper at `0x134b78` with native X0=X1=`0x7829e060`, verify the original Huber-loss tree root is marked black and return to `0x134b7c` (or explicitly stop at the first nested native dependency). A following checkpoint can then verify native second ownership-tree count increments and return toward residual registration. This is not proof of complete Ceres registration, optimizer convergence or panorama output parity.

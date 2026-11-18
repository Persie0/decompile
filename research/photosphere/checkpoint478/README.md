# Photosphere checkpoint478 — original Huber-loss ownership-tree rebalance

Checkpoint477's [public Playground native run #44118233582](https://github.com/Persie0/Playground/actions/runs/44118233582) proved that the second original ARM64 48-byte ownership node contains the **source Huber-loss owner pointer**, and that native GCam instructions inserted this node into the separate Ceres PImpl tree at `+0xa8/+0xb0`. The source then reached `0x134b78 BL #0x110170` with X0=X1 pointing to that loss node; no balancing had yet occurred, and the second tree count remained zero.

## Bounded original native continuation

Enable `PHOTOSPHERE_THIRD_SHIFT407=2`, `PHOTOSPHERE_FOURTH_CERES474=1`, `PHOTOSPHERE_FOURTH_CERES475=1`, `PHOTOSPHERE_FOURTH_CERES476=1`, `PHOTOSPHERE_FOURTH_CERES477=1`, and `PHOTOSPHERE_FOURTH_CERES478=1`. The new probe runs the **same live ARM64 VM**: original `0x134b78 BL 0x110170`, its actual decoded helper, and stops at `0x134b7c` **before** the next original caller instruction. Original `+0x18` color byte of the loss node must change red (0) to black (1) via native ARM64; the loss-owner payload pointer, 48-byte node links and parent, and PImpl second-tree header/root must remain intact. No simulated recoloring or Ceres ownership writes.

The already verified first cost-ownership tree and its first black node/count=1 are byte-for-byte preserved. The four parameter owners and native tree nodes, constructed residual and first residual-vector entry, parameter arrays, original point/cost/Huber objects and camera/matcher/provider predecessors remain byte-for-byte protected. No full original Bionic malloc, complete Ceres registration, optimization, exposure or pixel-output parity is implied.

## Validation

Run source-only tooling on public `Persie0/Playground` Actions, with a read-only checkout pinned to the exact private research commit, the fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verified GCam 8.8.225 original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, native ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`; delete APK/ELF before any source-only artifact upload. Merge only after the full original-source chain passes.

**Next checkpoint479** after verified native helper return: continue `0x134b7c` along the original Ceres residual-registration caller to capture native loss-ownership tree count increments, metadata and remaining dependency (without inferring full optimizer parity).

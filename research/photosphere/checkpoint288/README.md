# Checkpoint 288 — original multiband-blender receivers, not estimator eligibility

The two remaining checkpoint284 index-looking calls in the native blender implementation are identifiable from **existing original GCam ARM64/native evidence**. This checkpoint joins [checkpoint285's original instruction trace](../checkpoint285/README.md) with the earlier [checkpoint209 original native multiband-blender execution](../checkpoint209/native-canvas-output-findings.md). It does **not** claim a new physical-device test, new native function execution, or complete 1:1 parity.

## Evidence and receiver chain

The original C++ multiband-blender relocated vptr is **`0x40cff8`**. Its `+0x70` entry resolves to **`0x321c74`**, and actual original native execution in checkpoint209 returned channel-table level offsets **`[0,1,1]`** (Y=0, Cb/Cr=1). The **BundleAdjustedEstimator** has a distinct vptr `0x3fdca0`, whose `+0x70` entry resolves to the graph-eligibility routine `0x11ef24` (checkpoints 278/281/282).

| Original +0x70 call load / BLR | Proven receiver source in original instruction window | Connected original blender route | Result on verified normal blender path |
| --- | --- | --- | --- |
| `0x322280 / 0x322284` | `0x322240 str x0,[sp,#0x48]`; `0x322258 ldr x19,[sp,#0x48]`; `0x322278 mov x0,x19`; `0x32227c mov w1,w23`; `0x322250 cmp x23,#3` | Native RGB/export preparation `0x328ec0` directly calls helper `0x322208` at `0x328ef0` | Channel selector: original blender slot `+0x70 → 0x321c74`; not component eligibility |
| `0x323bf8 / 0x323bfc` | `0x323be4 ldr x8,[x0]`; `0x323bec mov w1,w2`; `0x323bf4 mov x24,x0` | Original blender source worker `0x32114c` directly calls occupancy helper `0x323bc4` at `0x32146c` | Same original channel selector; not component eligibility |

Unlike an ABI-only heuristic, these routes connect **specific original blender methods** to original receiver-preserving helper instructions and to an **independently decoded and executed real native vtable**. The known vptr comes from the original multiband-blender object tested in checkpoint209, not simply from the `+0x70` byte offset. It remains possible for other, untested input object types to call a helper with a different vptr; do not generalize the result to arbitrary receivers.

## Original seven integer-looking +0x70 candidates

- **Camera resize, verified normal paths** (checkpoints 286–287): `0x11b950`, `0x11bed0`, `0x344ee4`, `0x3450a8`.
- **Blender channel-table selector, verified normal paths** (this checkpoint, using checkpoint209/285 evidence): `0x322280`, `0x323bf8`.
- **Still unresolved**: `0xf1ebc`, which performs clone, two-dimension update, and a subsequent width operation but whose source receiver vptr is not yet proven.

This narrows the seven **heuristically index-looking** calls; **it does not eliminate** the original 39 indirect `+0x70` patterns as potential estimator callers. In particular the genuine component-eligibility query `0x11ef24` has been executed on synthetic native graphs but has **no proven original production session caller**.

## Reproduction and validation scope

The script `verify_blender_receiver_dispatch.py` checks the independently committed checkpoint209 native vtable/call trace and the compact original checkpoint285 disassembly reference. It also has an **optional original ELF recheck** using Capstone and pyelftools which verifies the exact ARM64 instruction bytes and both `R_AARCH64_RELATIVE` vtable entries.

```bash
# Archive-to-archive evidence join (no original native re-execution)
python3 research/photosphere/checkpoint288/verify_blender_receiver_dispatch.py \
  --output checkpoint288-evidence-join.json

# Fresh pinned original ELF proof, if original.so is already available
python3 -m pip install capstone pyelftools
python3 research/photosphere/checkpoint288/verify_blender_receiver_dispatch.py \
  --original-so original.so --output checkpoint288-original-verified.json
```

**New validation:** [Public Playground checkpoint288 run #41576180281](https://github.com/Persie0/Playground/actions/runs/41576180281) **passed** the pinned APK/ELF SHA256 checks, both actual original ELF vtable-relative relocations, the original callsite instruction assertions, and the independent checkpoint209 caller/dispatch fixture join. The run verifies those static/native-evidence joins; it does **not** execute a complete original session or prove a production eligibility caller.\n\nThe actual original evidence was produced earlier in public [Playground run #41569375115](https://github.com/Persie0/Playground/actions/runs/41569375115) and checkpoint209's verified native trace. A successful archive-to-archive check **must not be reported as a new original ARM64 CI run**. Any new GitHub Actions rerun should happen **only in public `Persie0/Playground`**, with private source checkout tokens `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; never private-repository Actions.

## Next boundary: 0xf1ebc

Trace the upstream initialization of `x22` and the clone target from `0xf1ea8`, then establish the actual receiver type/vptr before excluding or promoting `0xf1ebc`. A camera-shaped API sequence alone is insufficient. Subsequently investigate the remaining 32 less-obvious original virtual-call patterns and the true `0x11ef24` production caller, without prematurely wiring the isolated Rust eligibility helper to image filtering.

No `PhotosphereCleanroom` runtime change is justified yet. Original Android RNG, calibration/correction, seam provenance and final device panorama pixels remain unverified.

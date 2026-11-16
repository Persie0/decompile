# Photosphere checkpoint474 — original Ceres 48-byte residual-node allocation

## Verified source-native predecessor

[Checkpoint473](../checkpoint473/README.md) passed via [public Playground run #43891927064](https://github.com/Persie0/Playground/actions/runs/43891927064). The first 32-byte source constructed residual owner had its original cost/HUBER loss/four registered parameter-owner pointers; the native Ceres caller then requested an 8-byte vector allocation and **actually appended** that residual owner into the original source's auxiliary residual vector. The original source vector header became `[0x7829e020,0x7829e028,0x7829e028]` (fixture addresses). That checkpoint stopped **before the first subsequent 48-byte allocator** at original ARM64 `0x134a5c BL #0x3f19f4`, with source `X0=0x30`.

Original GCam 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded original ARM64 continuation

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES474=1`. This opt-in automatically executes the complete verified source-native predecessor chain through 473, without changing any earlier mode's historical stop.

`live_residual_node_48byte_allocation.py` resumes the same live original source ARM64 VM at **`0x134a5c`**, pins `bl #0x3f19f4` with `X0=48` at the **original callsite**, executes that source call via the VM's already-declared **host-substituted malloc** import and observes the original caller return at `0x134a60`. It records the newly allocated aligned 48-byte candidate node pointer and before/after 48-byte payload SHA256. It continues only original source-native instructions inside the verified Ceres caller `0x134a60..0x134d00` bounded window, stopping **before the next BL/BLR, RET, BR, or source unconditional jump outside the verified window**. No original native instruction is patched or skipped.

Checkpoint473 already verified the original new residual vector contains one pointer. Checkpoint474 asserts that this existing vector header, the sole 8-byte vector entry, the constructed residual owner's full 32-byte metadata, and its copied 32-byte four-parameter pointer array remain unchanged. The existing four 48-byte parameter-tree nodes and four 80-byte original Ceres parameter owners, 192-byte Problem PImpl parameter-tree region, source four-input addresses, source cost/loss, 28-byte point observation and original matcher/camera/provider state also remain protected. The source's PImpl `+0x98` residual-node root was empty at the prior stop; checkpoint474 records whether it becomes the new 48-byte pointer. Potential PImpl mutations are only permitted in the separate source residual-node bookkeeping region `+0x90..+0xbf`, never in the verified four-owner parameter map or auxiliary vector fields. Exact native PImpl/48-byte node memory writes, modified byte offsets, hashes, native opcode trace and stop args `X0..X7` are recorded.

An allocated 48-byte node is **not automatically counted as inserted**. The receipt distinguishes newly allocated source node memory, native writes to it, and whether the original residual-node root points to that allocation. The first auxiliary residual-vector append is already verified; complete Ceres registration, residual numeric evaluation and nonlinear solver execution are separate steps.

## Public-only validation and limitations

Use only public `Persie0/Playground` GitHub Actions, checking out an **exact pinned SHA** of private `Persie0/decompile` read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify both source original SHA256s, compile source Python, execute all prior source-native receipts, assert new 474 native state and camera/provider/matcher invariants, and delete proprietary APK/ELF before uploading source-only diagnostics.

Imported host-substituted `malloc` is **not original Android Bionic parity**. This checkpoint cannot prove all 86 residuals are registered, Ceres cost/Jacobian/optimization, image exposure equalization or panorama pixel equality. No PhotosphereRust port is justified until original native behavior is connected to observable app-level output.

# Photosphere checkpoint474 — original Ceres 48-byte residual-node allocation

## Verified source-native predecessor

[Checkpoint473](../checkpoint473/README.md) passed via [public Playground run #43891927064](https://github.com/Persie0/Playground/actions/runs/43891927064). The first 32-byte source constructed residual owner had its original cost/HUBER loss/four registered parameter-owner pointers; the native Ceres caller then requested an 8-byte vector allocation and **actually appended** that residual owner into the original source's auxiliary residual vector. The original source vector header became `[0x7829e020,0x7829e028,0x7829e028]` (fixture addresses). That checkpoint stopped **before the first subsequent 48-byte allocator** at original ARM64 `0x134a5c BL #0x3f19f4`, with source `X0=0x30`.

Original GCam 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded original ARM64 continuation — verified

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES474=1`. This opt-in automatically executes the complete verified source-native predecessor chain through 473, without changing any earlier mode's historical stop.

`live_residual_node_48byte_allocation.py` resumes the same live original source ARM64 VM at **`0x134a5c`**, pins `bl #0x3f19f4` with `X0=48` at the **original callsite**, executes that source call via the VM's already-declared **host-substituted malloc** import and observes the original caller return at `0x134a60`. It records the newly allocated aligned 48-byte candidate node pointer and before/after 48-byte payload SHA256. It continues only original source-native instructions inside the verified Ceres caller `0x134a60..0x134d00` bounded window, stopping **before the next BL/BLR, RET, BR, or source unconditional jump outside the verified window**. No original native instruction is patched or skipped.

Checkpoint473 already verified the original new residual vector contains one pointer. Checkpoint474 asserts that this existing vector header, the sole 8-byte vector entry, the constructed residual owner's full 32-byte metadata, and its copied 32-byte four-parameter pointer array remain unchanged. The existing four 48-byte parameter-tree nodes and four 80-byte original Ceres parameter owners, 192-byte Problem PImpl parameter-tree region, source four-input addresses, source cost/loss, 28-byte point observation and original matcher/camera/provider state also remain protected. The source's PImpl `+0x98` original ownership-tree root was empty at the prior stop; checkpoint474 records whether it becomes the new 48-byte pointer. The node's payload value is inspected without assuming this tree indexes residual objects. Potential PImpl mutations are only permitted in the separate source residual-node bookkeeping region `+0x90..+0xbf`, never in the verified four-owner parameter map or auxiliary vector fields. Exact native PImpl/48-byte node memory writes, modified byte offsets, hashes, native opcode trace and stop args `X0..X7` are recorded.

An allocated 48-byte node is **not automatically counted as inserted**. The receipt distinguishes newly allocated source node memory, native writes to it, and whether the original residual-node root points to that allocation. The first auxiliary residual-vector append is already verified; complete Ceres registration, residual numeric evaluation and nonlinear solver execution are separate steps.

## Public-only validation and limitations

Use only public `Persie0/Playground` GitHub Actions, checking out an **exact pinned SHA** of private `Persie0/decompile` read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify both source original SHA256s, compile source Python, execute all prior source-native receipts, assert new 474 native state and camera/provider/matcher invariants, and delete proprietary APK/ELF before uploading source-only diagnostics.

Imported host-substituted `malloc` is **not original Android Bionic parity**. This checkpoint cannot prove all 86 residuals are registered, Ceres cost/Jacobian/optimization, image exposure equalization or panorama pixel equality. No PhotosphereRust port is justified until original native behavior is connected to observable app-level output.

## Source-native receipt and public validation — 16 November 2026

The initial [public Playground run #43910350463](https://github.com/Persie0/Playground/actions/runs/43910350463) reached the new original source-native allocation and node writes but later failed checkpoint455's **historical whole-PImpl equality assertion**. That assertion was valid before 474, but 474 legitimately changes the *separate* PImpl ownership-tree region `+0x90..+0xbf`. The correction preserves byte-for-byte equality for the **entire PImpl `+0x00..+0x8f` prefix**, including the previously verified four-node Ceres parameter map. Checkpoint474 independently restricts actual source PImpl changes to `+0x90..+0xbf`, checks original tree-node and parameter-owner contents, and captures original native writes. This does not mask changes in the earlier parameter map.

The corrected [public Playground run #43911946654](https://github.com/Persie0/Playground/actions/runs/43911946654) **PASSED every stage**: exact private research-source checkout SHA **`e6b733e2bc67742090f7c0f0d1a8cec4ecf7a1b0`** read-only, original GCam 8.8.225 APK and ARM64 ELF hashes above, Python compilation, native predecessor chain through checkpoint473, actual checkpoint474 native 48-byte node writes and PImpl root change, matcher/camera/provider/point and Ceres parameter-owner invariants, proprietary APK/ELF deletion and source-only diagnostic upload. The run was in **public `Persie0/Playground` GitHub Actions**, with approved `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` fallback. Private repository Actions were not used.

The **16 native instruction-entry events** (including the explicitly declared VM import) were:

```text
0x134a5c  bl   #0x3f19f4                original source requested 0x30=48 bytes
0x3f19f4  host-malloc-import            declared VM host substitute, not Bionic
0x134a60  str  x21, [x0, #0x20]         source writes data pointer into node
0x134a64  mov  x22, x0
0x134a68  str  wzr, [x0, #0x28]         source initializes node metadata
0x134a6c  stp  xzr, xzr, [x0]           source clears both link fields
0x134a70  str  x24, [x0, #0x10]        source sets parent / sentinel
0x134a74  str  x0, [x23]              source writes new PImpl ownership root
0x134a78  ldr  x8, [x19, #0x90]
0x134a7c  ldr  x8, [x8]
0x134a80  cbz  x8, #0x134aa0
0x134a84  str  x8, [x19, #0x90]       source updates the ownership-tree header
0x134a88  ldr  x1, [x23]
0x134a8c  b    #0x134aa4
0x134aa4  ldr  x0, [x19, #0x98]
0x134aa8  bl   #0x110170             STOP BEFORE original tree-rebalance callee
```

The new 48-byte node is at fixture address **`0x7829e030`**. Its 48-byte content SHA256 changed from **`17b0761f87b081d5cf10757ccc89f12be355c70e2e29df288b65b30710dcbcd1`** to **`48146729efefdae386785688cd9e3eaa418fb3dcf3ddcb5008ce2461b306bd23`** because the *original source* wrote its fields; Python did not patch them.

The original PImpl ownership-tree root at **offset `+0x98`** changed from **`0x0`** to **`0x7829e030`**, pointing to the newly allocated node. The exact PImpl changed byte offsets were **`[144,145,152,153,154,155]`** (within `+0x90..+0x9f`); the original 192-byte Ceres Problem PImpl's parameter-map region and its auxiliary vector pointer remained intact. Native write trace:

```text
0x134a60  [0x7829e050]  8 bytes = 0x7829db30    new node +0x20 payload
0x134a68  [0x7829e058]  4 bytes = 0x0           new node +0x28 metadata
0x134a6c  [0x7829e030]  8 bytes = 0x0           new node +0x00 link
0x134a6c  [0x7829e038]  8 bytes = 0x0           new node +0x08 link
0x134a70  [0x7829e040]  8 bytes = 0x7829dc18    new node +0x10 parent
0x134a74  [0x7829dc18]  8 bytes = 0x7829e030    PImpl +0x98 root
0x134a84  [0x7829dc10]  8 bytes = 0x7829e030    PImpl +0x90 header
```

The node `+0x20` payload `0x7829db30` matches the fixture's original **cost-function owner pointer** observed in checkpoint469, suggesting **cost-function ownership bookkeeping** rather than a second residual-vector append or a second residual block. This is an inference from pointer provenance, not a claim that this tree's complete semantics, lookup, uniqueness rules or lifetime management have been verified. The original first residual-vector entry, four registered 80-byte parameter owners, their four red-black tree nodes, copied parameter-owner pointer arrays, constructed 32-byte residual, original point/cost/Huber-loss, provider and matcher/camera state remained byte-for-byte unchanged.

At the stop, the original callsite is **`0x134aa8 BL #0x110170`**, passing `X0=0x7829e030` (new node) and `X1=0x7829e030`. This helper was **not executed**. The node is linked as a root, but native tree rebalancing and any remaining Ceres registration instructions are **not verified**.

**Next checkpoint475:** enter the original tree helper at `0x110170` with the verified source-created 48-byte cost-owner/ownership node, execute source-native rebalancing and observe the return to `0x134aac` or the first nested dependency. Retain verification of the prior residual vector and four registered parameter owners; do not treat a root link alone as full Ceres registration, cost evaluation or nonlinear optimization.

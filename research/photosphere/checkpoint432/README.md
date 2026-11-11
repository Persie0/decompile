# Photo Sphere checkpoint432 — original fourth-image pair.status memory-write provenance

## Scope

This experiment adds **read-only native memory-write observation** to the existing source-original Google Camera 8.8.225 ARM64 four-image harness (checkpoint395–426). It is opt-in with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_STATUS_WRITES432=1`, which implies original checkpoint426 post-third-graph execution. The original lightcycle.so SHA256 remains `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The fourth image actually produces two accepted original native high-level pair records, [0,3] and [2,3], 11 and 19 source-owned 28-byte point observations respectively, plus a rejected [1,3] candidate. Checkpoint430 independently showed each accepted **128-byte** source-native pair record already contains status **0** at its high-level return. Checkpoint431 found no direct `+0x40` store in the original 673-instruction high-level matcher itself.

## Native observer boundary

For each accepted fourth-image candidate:

1. Wait for the **first original `0x122384` 28-byte point-row append**. At that original instruction, its argument `X0` is the actual source-native 128-byte C++ pair owner, not a synthetic or inferred address. Verify its original two signed endpoint indices at `owner+0x44`.
2. Read the untouched original `status u32` at `owner+0x40` **before** first row append. Capture pair owner, candidate indices and status in a source-only receipt.
3. Install a targeted Unicorn `UC_HOOK_MEM_WRITE` filter for exactly `owner+0x40..0x43`. For each future source-native write, capture instruction PC, original write size/value and status before the store. The hook itself performs **no writes** to native memory, source pointers, registers or instruction stream.
4. At the genuine `0x11db8c` high-level return, capture original W0 and reread the same status field. Preserve the complete existing original fourth-image postgraph source return/adjacency checks.

**Important limitation:** Because the concrete accepted pair owner is established at first row append, this observer **cannot** establish which earlier native function initialized its status field, or prove that no earlier status5→0 transition occurred. An empty write-event list proves only that no *subsequent* write to the tracked status field occurred between this first-row observation and the end of the fourth AddImage replay. For exact status initialization provenance, obtain the owner earlier from the matcher ABI or trace the corresponding allocator constructor.

## Execution and boundaries

Source-native replay remains the same four distinct synthetic grayscale images x+0/x+1/x+2/x+3, original ARM64 feature descriptors, original robust 550/5000/550 trial counts, original SVD/refit and original graph adjacency. Imported `rand()` draws are explicitly test-controlled, **not** real Android Bionic process-global PRNG. Original finalizer, global Ceres, camera exposure, and pixel-level panorama parity are not executed.

The single public CI workflow for this checkpoint is `Persie0/Playground/.github/workflows/photosphere-432-fourth-pair-status-writes.yml`. It checks out the private source research read-only, validates SHA-pinned original APK and ELF in an ephemeral public runner, executes one full original trace, and deletes the original executable and APK before uploading source-only numerical JSON/diagnostics. No private GitHub Actions and no production Rust changes.

## Evidence

[Public Playground run #43054974183](https://github.com/Persie0/Playground/actions/runs/43054974183) **PASSED** the original ARM64 four-image native replay with source-original SHA-pinned APK and ELF. The saved `CHECKPOINT432_ORIGINAL_FOURTH_POSTTHIRD_GRAPH_PASS` log reports:

```json
{
  "first_pair_retained": true,
  "third_pair_retained": true,
  "original_owner_statuses_at_first_row": [0, 0],
  "native_status_field_writes": [],
  "postgraph_pcs": ["0x11dc18", "0x11dd64", "0x11e014"],
  "source_selected_endpoint": "postthird_native_return"
}
```

At the **first** original per-pair `0x122384` point-row call, the source C++ owner already had original `status u32=0` for **both** [0,3] and [2,3]. Through the native high-level return `0x11db8c`, both original pair statuses remained zero; no source-original `owner+0x40` memory writes occurred after each owner became known. Original high-level returns were successful W0=1 and the original post-third native function exited normally with the reciprocal graph links retained.

This establishes an earlier status0 creation boundary, **not** a status5→0 transition, universal status handling, or any global solver execution. The original pair owner's status initialization **before first row** is the next explicit unknown. No host modifications to original pair-status storage were performed.

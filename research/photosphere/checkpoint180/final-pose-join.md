# Checkpoint 180: final pose and preview joins

This note continues the private `finalalignedpose` / preview-producer trace from checkpoints 170 and 178. It records only static evidence from the complete private-decompile ELF. No `engine/` source was changed.

## Artifact guard

All native statements below were checked against `research/native/liblightcycle.so` only after verifying it was 4,286,776 bytes with SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The accompanying probe `final_pose_join_probe.py` refuses any other size or digest.

## New pose join: AddImage feeds both estimator rosettes

`AlignmentEstimator::AddImage` at `0x11d570` receives its pose pointer in `x4` (saved in `x25`). After the source/index checks, it performs the same sequence for both estimator-owned `StandardRosette` wrappers:

| Owner field | Source object queried | Rosette append | Matrix argument |
|---|---:|---:|---|
| `+0x78` / wrapper `+0x68` | vcall `+0x48` with image index `x26` | wrapper vcall `+0x60` | `x25` |
| `+0x80` / wrapper `+0x70` | vcall `+0x48` with image index `x26` | wrapper vcall `+0x60` | `x25` |

The `StandardRosette` `+0x60` implementation is `0x3450dc`. It obtains the provider pointer from the incoming object's vcall `+0x10`, appends that pointer to the rosette pointer vector at `+0x28`, and copies the 36-byte matrix argument into the rotation vector at `+0x10`. This proves the two estimator rosettes receive the identical per-image pose argument and that the `+0x70` wrapper is the matrix-bearing collection later read by finalization.

This is a concrete identity join from the `AddImage` pose input into the preview rosette's rotation collection. Per checkpoint 170, the AddImage pose is the capture/target-hit pose used by registration; this evidence does not turn it into an image-correction or live sensor-mailbox writer.

## Finalizer snapshots the `+0x70` collection

At `0x11b918`–`0x11b964`, the SessionImpl finalizer:

1. Gets the estimator object through SessionImpl `+0x48`, then vcall `+0x50`; the known getter `0x11eef4` returns estimator `+0x70`.
2. Calls that wrapper's vcall `+0x70` to copy its rotation vector into a temporary vector.
3. Obtains a provider collection from the separate SessionImpl `+0x50` path: vcall `+0x28`, indexed getter `+0x28` at index zero, then the returned entry's vcall `+0x10`, followed by vcall `+0x70` with width/height.
4. Passes the resulting provider, copied rotations, and secondary collection to `0x3440ec`.

`0x3440ec` asks the provider for count via `+0x20`, gathers each ordered entry via `+0x10`, and constructs another `StandardRosette` with those pointers and the copied matrix vector. SessionImpl stores that result at `+0x60` and supplies it to the estimator through its `+0x48` interface.

Thus the preview `StandardRosette` uses the matrix collection appended from AddImage's `x4` pose input, paired by order with the finalizer's provider entries. This proves source identity and ordering through the preview-rosette constructor.

## What remains unresolved

- The concrete class/type and provenance of the intermediate object returned by the indexed provider entry's `+0x10`, and the concrete implementation of its `+0x70(width,height)`, are not established by this pass. The call shape alone does not justify naming it an image accessor implementation.
- The queue worker at `0x11976c` gets a record from the queue, derives one object through record vcall `+0x80` then that result's `+0x38`, and obtains the renderer's two-pointer pair through record vcall `+0x40`. `SessionRendererImpl` at `0x11a0e8` unpacks the pair and forwards it to factory `0x31c614`. The actual producer of that record's `+0x40` pair is still unjoined; therefore this does not establish that the renderer pair is the same object sequence as the finalizer provider collection.
- The `+0x80` estimator source object is queried for the same image index as `+0x78`, and its paired `+0x70` rosette receives the same AddImage matrix. The finalizer copies that rosette's matrix vector. The native trace here does not identify an optimizer that mutates those matrices before finalization, so “optimized final poses” remains unproven. The safe result is that the preview snapshot is sourced from the per-image AddImage pose sequence, with any subsequent optimization status unresolved.
- `SetFilteredRotation` remains a raw filtered-sensor mailbox path. No image-correction writer or visual pose publisher was found in this trace.

## Probe

`final_pose_join_probe.py` is a bounded, hash-pinned disassembly probe for the finalizer, construction, queue-worker, renderer, and StandardRosette neighborhoods. It is supplementary and emits raw instructions; the field/call conclusions above are the reviewed interpretation.

# Checkpoint 293 — conditional optimized pose propagation into preview rosette

## What is new versus checkpoints 178/187/189

Checkpoint189 **already** established that the finalizer's `preview_rosette_` reaches the ordinary queued renderer and its indexed camera projection. This checkpoint does **not** redo or replace that join. It resolves a separate update path **after** the estimator's alignment handoff: the same preview rosette can receive a later aligned pose snapshot.

The original SHA-pinned GCam 8.8.225 ARM64 `liblightcycle.so` is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

### Exact original finalizer order

1. `0x11b8e0–0x11b8f8`: create a zeroed temporary 24-byte vector and copy the original estimator-owned `StandardRosette` pose vector via `+0x70 → 0x3454ec → 0x124510`.
2. `0x11b958–0x11b970`: call builder `0x3440ec(selected_camera, temporary_pose_vector, image_accessor)`. The helper passes the same pose-vector pointer at `0x3441a0` into rosette constructor `0x343e74`; the result replaces `SessionImpl+0x60` (`preview_rosette_`).
3. `0x11b9a4–0x11b9cc`: pass `x1=estimator+0x50` aligned rosette and `x2=SessionImpl+0x60` preview rosette into estimator virtual `+0x48 → 0x11ec84`. Inside that method, `x22` retains the aligned rosette, `x20` retains the preview rosette; the native engine forwards both at `0x11ed3c–0x11ed4c`.
4. **Conditional:** `0x11ba00` branches around the update when the prior estimator method's `+0x10` result bit is clear. On the successful path, `0x11ba04–0x11ba28` copies the estimator's new `StandardRosette+0x70` pose vector again, then `0x11ba2c–0x11ba3c` calls `preview_rosette+0x90` with that snapshot.

### New source-backed vtable and method identity

The original `StandardRosette` vptr is `0x40dc10` and the original `R_AARCH64_RELATIVE` relocations resolve:

| Virtual slot | Actual original method |
| --- | --- |
| `+0x70` snapshot | `0x3454ec` |
| **`+0x90` post-align setter** | **`0x3456f4`** |
| Estimator `+0x48` alignment handoff | `0x11ec84` |

At `0x345704`, the setter loads the incoming begin/end pose pointers. At `0x34570c`, it loads the target rosette's begin/end pose pointers and increments the destination base to `rosette+0x10`. It computes lengths in 36-byte units and branches to the native error path `0x345758` if they disagree (`0x345730–0x345734`). With **equal counts**, the method returns unchanged for exact source/destination vector alias or tail-calls the already measured 36-byte `0x124510` vector assignment helper (`0x345748`). It does not resize the number of preview poses to accept mismatched alignment output.

## Original native execution

[Public Playground #41649096464](https://github.com/Persie0/Playground/actions/runs/41649096464) executed the **actual original `0x3456f4`** on ten synthetic pose-vector fixtures through the standard Unicorn VM:
- Six equal-count cases, including empty, single, multiple, capacity reserve and true C++ self-alias; all exact original 36-byte payloads and logical lengths verified.
- Four unequal-count cases, including both directions and zero/nonzero counts; **the original error branch** `0x345758` was reached before any destination mutation.

For the mismatch cases, the harness stops **before native Android error/exception handling**. No claim about Android exception messages, abort policy or post-exception behavior is made.

`native_original_postalign_pose_update.py` is the reproducer, with original allocations, free and memmove **imports substituted by host-managed VM services**, while the GCam ARM64 branch and vector copy code execute. The exact native output bytes are retained in `original-native-postalign-pose-fixtures.json`; they are not generated from a Rust reference.

## Rust port / remaining boundary

The companion `PhotosphereCleanroom` implementation adds an isolated, safe `update_native_rosette_poses_if_matching_count` operation that:
- Rejects a different pose count without changing the destination.
- Uses the checkpoint292 verified 36-byte `[u32; 9]` assignment when counts match, preserving each original floating-point bit pattern.

That operation is not a claim of identical native C++ allocator pointers or exception semantics. It is **not wired into production capture/renderer** without the matching stored native rosette, known pose identity and correction provenance. The whole original finalizer, real multi-image capture, Android RNG and actual device pixel parity remain unexecuted.

All GitHub Actions run **only** in public `Persie0/Playground`; private checkouts use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private repo Actions.

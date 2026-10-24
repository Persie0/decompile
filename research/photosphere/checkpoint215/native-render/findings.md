# Checkpoint 215 native YUV blend-driver boundary

## Finding

The hash-pinned native `YUVMonolithicMultibandBlender::Blend` entry at `0x320058` schedules three calls to its original worker `0x32114c` for a 12x12 inclusive input ROI on a 16x16 canvas: the supplied rectangle, then the same rectangle shifted by `-canvas_width`, then by `+canvas_width`. The worker receives the same 12x12 RGB view and unit-mask view for each call. This schedule was observed with the native driver for seven ROI placements and both constructor wrap settings (14 cases, 42 worker dispatches). The unit-mask active bytes and the original RGB/mask storage, including row padding, remain unchanged up to each intercepted worker call.

| ROI | Native worker rectangles, in dispatch order |
|---|---|
| `(2,2,13,13)` | `(2,2,13,13)`, `(-14,2,-3,13)`, `(18,2,29,13)` |
| `(-2,2,9,13)` | `(-2,2,9,13)`, `(-18,2,-7,13)`, `(14,2,25,13)` |
| `(0,2,11,13)` | `(0,2,11,13)`, `(-16,2,-5,13)`, `(16,2,27,13)` |
| `(2,-2,13,9)` | `(2,-2,13,9)`, `(-14,-2,-3,9)`, `(18,-2,29,9)` |
| `(2,6,13,17)` | `(2,6,13,17)`, `(-14,6,-3,17)`, `(18,6,29,17)` |
| `(-2,-2,9,9)` | `(-2,-2,9,9)`, `(-18,-2,-7,9)`, `(14,-2,25,9)` |

The source RGB view is 12x12 with byte stride 41; the one-byte unit mask is 12x12 with stride 15. The probe stores the complete active mask bytes, active-byte hashes, view sizes and strides, call rectangles, source-buffer hashes and before/after storage checks in `full-blend-driver-probe.json`. In these fixtures, wrap false and true produce the same observed three-call schedule and mask bytes. This result is limited to the tested canvas/ROIs and controlled callbacks; it does not imply that wrap handling is equivalent for arbitrary dimensions or camera mapping.

## Probe boundary and limits

`full-blend-driver-probe.py` pins the ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, initializes the native blender with `0x31f140` and `0x31fcf0`, then executes the original `0x320058`. It supplies synthetic RGB/mask views and a bounded context whose callbacks return canvas dimensions and wrap mode. Only `0x32114c` is intercepted, after capturing its rectangle and image-view arguments. This proves the native driver-to-worker scheduling boundary and the mask-view handoff; it does not prove the worker's color conversion, accumulation, collapse, crop finish or final RGB output.

An exploratory run without the worker interception installed the declared identity point callback and entered the real worker path. It observed nine point-mapper callback invocations for the three driver dispatches. The bounded runtime then reached an unresolved imported pthread/futex path (`pthread_mutex_lock` followed by `syscall`/semaphore setup) and stopped at the harness PLT resolver. That run yielded no final image oracle and is not counted as a completed native worker composition.

The sibling `renderer-mask-bounds-probe.py` revalidates `0x337ab8` on controlled rectangles; this primitive is already ported in the current worktree and is not a new port claim. Neither probe covers source-camera selection, live seam-mask creation, pre-worker border-padding from projected source coverage, source ordering in the full renderer, production YUV source-patch generation, bounded-memory behavior or end-to-end output parity. Keep the selected path private until the actual mapped RGB patch and binary unit mask are joined to the native driver/worker and the complete call chain is verified.

## Reproduction

From the workspace root:

```sh
PYTHONPATH=/tmp/gcam215-python /tmp/gcam215-python/bin/python decompile215/research/photosphere/checkpoint215/native-render/full-blend-driver-probe.py
```

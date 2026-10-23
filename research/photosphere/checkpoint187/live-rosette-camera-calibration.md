# Live camera ownership and final rosette calibration

**Artifact:** `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The probe is `live-rosette-camera-calibration.py`; selected disassembly and checks are in `live-rosette-camera-calibration.json`. The independent type/prototype cross-check is `live-rosette-calibration-review.py/.json`.

## Finding

There are two distinct camera flows in the ordinary live path. Per-file processing applies each decoded image's dimensions to the session source camera. `AlignmentEstimator::AddImage` clones that camera and appends it to a per-image `StandardRosette` used during alignment. Finalization then selects only that rosette's camera entry at index 0, clones it, applies source image 0's dimensions, and passes that single configured clone to the preview-rosette helper. The helper clones the same prototype once per image count item. Therefore the finalizer/helper output rosette is rebuilt from a uniform index-0 prototype; it does **not** use each stored per-image camera clone as the corresponding output entry.

JPEG-derived dimensions reach the live source-camera path, but this join does not show a per-JPEG FOV read. The helper result is stored as `preview_rosette_`; its later consumption by a renderer is not established by this trace. The mode-2 work-item camera supplied to `DirectPixelMapper` remains a separate object path with no established pointer identity to the AlignmentEstimator rosette entries or helper output.

## Address-level trace

1. Session per-record processor `0x11be38` reads/decodes the queued still-image path (`0x11be64–0x11be88`) and constructs the image/thumbnail data (`0x11bea4–0x11bebc`). It loads the source camera from session `+0x58` (`0x11bec0`), reads width/height from the decoded image descriptor at `[sp+8]+8` (`0x11bec4–0x11becc`), and calls camera virtual `+0x70` (`0x11bed0–0x11bed4`). It then passes that camera as argument 3 to session `+0x48` virtual `+0x28` (`0x11bed8–0x11bef4`). The ordinary capture builder constructs this child as an AlignmentEstimator.
2. AlignmentEstimator `0x11d570` receives the source camera in `x3` (`0x11d59c`), calls its virtual `+0x10` (`0x11d5b4–0x11d5c4`), and retains the clone in `x28`. It passes the clone to estimator child `+0x70` via virtual `+0x60` (`0x11d794–0x11d7a8`). That child is a `StandardRosette`: estimator construction calls copy constructor `0x343d24`, which reaches `StandardRosette` constructor `0x343e74` and its vptr address point `0x40dc10`. The child’s `+0x60` method `0x3450dc` clones the passed camera and appends it to its `+0x28` camera vector. This is the per-image alignment model path.
3. AlignmentEstimator vtable address point `0x3fdca0` has `+0x50 → 0x11eef4`, which returns `[estimator+0x70]`. Finalizer `0x11b5f4` obtains this child (`0x11b890–0x11b89c`) and validates its count against the image/thumbnail accessor count (`0x11b8a8–0x11b8dc`).
4. The finalizer obtains source image 0 dimensions using image/thumbnail accessor virtual `+0x28` with index `0` (`0x11b90c–0x11b914`). It then calls the estimator child’s `StandardRosette +0x28` slot (`0x3448d0`) with index `0` (`0x11b928–0x11b934`). That returns the first stored camera-model pointer. The finalizer clones it via camera-model `+0x10` (`0x11b938–0x11b940`), configures the clone with the source-0 dimensions via `+0x70` (`0x11b94c–0x11b954`), and passes this single configured camera as helper argument 0 (`0x11b958–0x11b964`).
5. Helper `0x3440ec` obtains the source count from accessor `+0x20` (`0x344100–0x344118`). For each item it calls the **same prototype pointer**'s virtual `+0x10` (`0x344168–0x344174`) and stores each clone in the temporary model vector (`0x344178–0x344188`). It passes that vector to `0x343e74`, which copies the models into the new `StandardRosette +0x28` vector. No per-index model fetch from the estimator child occurs inside this loop.

## Correction history

The initial checkpoint187 draft said that the helper fetched one model per image from the estimator child. That interpretation conflated the child used for count validation and index-zero lookup with the helper's actual argument. The corrected ABI trace shows the helper receives a single camera clone selected at index 0 and configured with source-0 dimensions, then clones that prototype repeatedly. The earlier draft has been replaced; `live-rosette-calibration-review.py/.json` independently checks the child vptr, indexed lookup, clone/configure sequence, helper argument and repeated prototype clone loop.

## Scope and limits

The live estimator stores camera clones associated with successful per-file AddImage processing, but the finalizer/helper output rosette uses one index-zero prototype repeated by image count. This proves source-0 dimension setup for that rosette's camera model; it does not show that dimensions or intrinsics from later JPEGs alter their corresponding entries. The dynamic camera-model subtype and internal meaning of its `+0x70` method remain unresolved. The count/order checks do not prove a path-by-path identity beyond the index-0 selection and repeated clone loop, nor do they establish downstream renderer consumption.

The mode-2 factory route remains separate: queue work-item `+0x20` is forwarded through renderer arg3 and two `+0x10` calls, then the factory configures the returned object through `+0x68(width)` for `DirectPixelMapper`. No pointer-identity join connects that object to the AlignmentEstimator's `StandardRosette` or the index-0 prototype passed to the helper.

AddExistingSession restoration is a separate path documented in [render-camera-intrinsics.md](../checkpoint186/render-camera-intrinsics.md): it queries JPEG-header dimensions at index 0 and seeds a linear camera with those dimensions plus explicit FOV. Do not merge that restoration behavior with the ordinary live decode/estimator/finalizer path.

## Verification

`python3 research/photosphere/checkpoint187/live-rosette-camera-calibration.py` and `python3 research/photosphere/checkpoint187/live-rosette-calibration-review.py` pass against the pinned ELF. They verify the decode-dimensions call, per-image AddImage clone insertion, StandardRosette child construction/type, index-zero selection, source-0 dimension configuration and repeated prototype clone loop. This is static AArch64 data-flow evidence rather than runtime verification of a camera subtype.

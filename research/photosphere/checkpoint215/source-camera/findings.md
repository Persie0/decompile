# Source-camera initialization and calibration (checkpoint 215)

Pinned input: current repository `research/native/liblightcycle.so`, AArch64, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The probe prefers current-repository `research/` inputs. It falls back to the sibling `decompile189/research/` tree only when a current-tree helper is absent in this local workspace.

The ordinary live-session builder at `0x10efd0` allocates the source camera through `0x331344` with the FOV passed into the builder and fixed dimensions 1600×1200 (`0x10f014–0x10f024`). It retains that camera in builder field `+0x10` (`0x10f028`). The `0x331344` constructor installs the RTTI-backed `LinearCamera` vtable address point `0x40d540`, zeroes its correction pointer at `+0x30`, and enters the common linear-camera initializer `0x331118`. This identifies the source subtype at construction for this live builder branch; it does not depend on the separate FinishCapture output-camera selector.

Native initialization converts the supplied degree FOV to radians, sets `cx=(width−1)/2` and `cy=(height−1)/2`, then computes the equal-axis focal lengths `fx=fy=(width/2)/tan(fov_radians/2)`. It stores reciprocal focal values as well. The code does not read a JPEG or EXIF field to derive FOV.

The live per-record worker at `0x11be38` loads a camera pointer from session `+0x58`, reads decoded width and height from the image descriptor, and dispatches `+0x70` with both dimensions (`0x11bec0–0x11bed4`). The session constructor at `0x11a214` stores its argument 3 at session `+0x58` (`0x11a228`, `0x11a298`). The initializer-to-session-argument-3 pointer identity is not closed by this probe; the session object is built across the Java/native boundary. So the data establishes the `LinearCamera` live-builder initializer and separately establishes the camera object that AddImage resizes, but does not prove these pointers are identical in a real capture. Existing AddImage/rosette evidence continues from the latter camera through `AlignmentEstimator::AddImage`; see [checkpoint 189's corrected join](../../../../decompile189/research/photosphere/checkpoint189/live-rosette-camera-calibration.md).

The verified `LinearCamera +0x70` implementation (`0x3317bc`) receives width and height. It scales `fx/fy` using width ratio, calls the model's width-config method `+0x68`, then writes requested height and rescales `cy` using height ratio. This supports non-aspect-preserving source sizes. A bounded Unicorn run on the pinned native code, starting from 62°/1600×1200, produced:

| Requested source size | Native fx = fy | Native principal point | Pixel from ray `(0.25, −0.125, −1)` |
|---|---:|---:|---:|
| 320×240 | 266.284729 | (159.5, 119.5) | (226.071182, 152.785583) |
| 3000×4000 | 2496.419189 | (1499.5, 1999.5) | (2123.604736, 2311.552490) |

The run patched only the relocated `LinearCamera +0x68` vtable slot to its verified body `0x331690`; it hooked only the `tanf` PLT slot for the initial constructor call. No correction callback was entered because the constructed camera's `+0x30` correction pointer was null. This proves the initialized null-correction object's resize behavior; it does not prove that no later code can install a correction object before AddImage.

The separate restoration path is different: `AddExistingSession` reads JPEG-header dimensions for source index 0 and constructs a linear camera from those dimensions and the saved explicit FOV. See [render-camera-intrinsics.md](../../../../decompile189/research/photosphere/checkpoint186/render-camera-intrinsics.md). Do not use that restoration behavior as evidence that live capture calibrates FOV from JPEG metadata.

The current clean-room source at `Persie0/PhotosphereCleanroom` commit `a8293331434263fc12ce80cb34a62ea6bfc28b54` contains the matching explicit calibrated-FOV model in `src/projection.rs::google_linear_intrinsics_from_fov`. `src/camera_models.rs::LinearCamera::resized` follows the recovered width-scale / independently scaled `cy` behavior for arbitrary requested dimensions. I found no actionable mismatch in these source-camera math paths. Keep FOV as an explicit calibrated input; neither JPEG dimensions nor the unrelated mode-2 output-camera factory selector recovers a device's calibration.

The companion `source-camera-init-chain.py` verifies the native caller, fixed dimensions, constructor/vtable identity, FOV/center/focal instructions and the distinct restoration call. It executes the pinned AArch64 constructor, two-dimensional resize method and linear projection method in Unicorn with width 1600, height 1200 and a test FOV of 62°. It hooks only the `tanf` JUMP_SLOT (`0x415188`) with `math.tan`, and patches the relocated `+0x68` vtable slot to the already verified `0x331690` body; the native constructor, resize, and projection instructions otherwise run unchanged. This verifies model mechanics, not a phone's actual FOV or capture pixels.

Prerequisites: the pinned original ELF at `research/native/liblightcycle.so`; the checkpoint-186 helper `research/photosphere/checkpoint186/render-camera-intrinsics.py`; Python packages `capstone`, `pyelftools`, and `unicorn` (the supplied `/tmp/gcam215-python` environment has them). The helper is needed for disassembly and ELF segment mapping; the probe selects a matching current-tree input first and uses the sibling `decompile189` recovery tree only when that input is missing.

Run:

```sh
/tmp/gcam215-python/bin/python decompile215/research/photosphere/checkpoint215/source-camera/source-camera-init-chain.py
```

Known limits: the initial builder's camera pointer is not yet joined to the live session constructor's argument 3/`session+0x58`, because that object crosses the Java/native boundary. No real device FOV, correction coefficients, runtime vptr, or rendered-pixel comparison was sampled. The null correction pointer is established for constructor initialization only; a later correction model is not ruled out. Exact implementation and selected JSON evidence are alongside this report.

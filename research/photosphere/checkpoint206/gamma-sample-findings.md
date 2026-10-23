# Checkpoint 206: Gamma projection and pixel-sampling contract

## Result

The native integer pixel rule is already reproduced: Gamma samples one RGB texel after projecting to a float coordinate and applying ARM64 `FCVTZS` (truncate toward zero), followed by integer bounds checks. A fresh direct probe of the original binary now pins down the missing generic camera-side coordinate contract for `LinearCamera`: it uses float32 perspective math, a principal point at `((W-1)/2,(H-1)/2)`, and a focal scale derived from `W/2` and half the configured horizontal FOV. This differs from the current Rust pinhole scale based on `(W-1)/2` and its f64 coordinate work before conversion.

The unresolved production join is whether the Gamma thumbnail's `StandardRosette` model entry is this same `LinearCamera` at runtime, and whether an optional lens-correction object is attached. Existing live capture reports establish a LinearCamera source-camera candidate and that the Gamma renderer receives a thumbnail accessor, but they do not prove this final runtime pointer/type join. Therefore the formula is strong port guidance, not yet a justified source edit.

## Proven original behavior

- Gamma's source sampling loop at ELF `0x340994` calls accessor virtual `+0xa0` to reverse-map camera center and corner rays, normalizes the returned vectors in float32, then performs a per-camera angular dot gate.
- A candidate passing the aperture gate calls accessor virtual `+0x98`. The projection result is two float32 pixel coordinates. Native `FCVTZS` converts each toward zero; integer bounds checks follow the conversion. Thus a coordinate such as `-0.25` converts to `0` before bounds checking, while `-1.0` converts to `-1` and is rejected.
- For a valid pixel, the loop reads exactly three bytes at `image_base + y*row_stride + 3*x`; it does not bilinearly blend. It computes luminance in binary64 as `0.2989*R + 0.5871*G + 0.114*B` and records that value for the current ray/camera.
- `LinearCamera` RTTI/vtable evidence in the existing checkpoint-187 probe identifies `+0x80 -> 0x331b54` (Project), `+0x88 -> 0x331c38` (Unproject), and `+0x70 -> 0x331690` (dimension configuration). The methods use float32 fields/operations. With no correction model, Project computes perspective pixel coordinates, rejects positive-z rays, and accepts only coordinates inside inclusive `[0,W-1]×[0,H-1]`. Unproject applies reciprocal focal scales to pixel offsets and emits a camera ray with `z=-1`; Gamma normalizes it afterward.
- Before optional lens correction, Project computes `u = -(x/z)*focal_x + cx` and `v = (y/z)*focal_y + cy`, with camera-forward rays having `z<0`. Dimension configuration at `0x331690` uses `W/2` as the focal numerator and retains principal point `(W-1)/2,(H-1)/2`. The FOV constructor path computes focal length as `(W/2)/tan(FOV/2)` and stores both focal axes equal. The corresponding pixel scale is therefore `W/(2*tan(FOV/2))`, versus Rust's current `(W-1)/(2*tan_h)` in `sample_luma_gamma_nearest`.
- The wrapper at `0x341dc0` selects the native lattice and exponent limits; pair assembly starts after sampling at `0x3416ac`. The pair-normalization/count rules documented in the checkpoint-105–109 report are unaffected by this coordinate finding.

## Rust delta and implications

`engine189/src/photometric.rs::sample_luma_gamma_nearest` maps normalized pinhole coordinates with `(W-1)` and `(H-1)`, then casts the final coordinate to f32. `gamma_camera_aperture` similarly inverse-projects and normalizes in f64. If `LinearCamera` is confirmed for the production Gamma rosette, a minimal parity change should implement its f32 focal/center formula for both inverse and forward camera mapping, keep world/camera transforms and aperture ray normalization in f32, then preserve the already-correct `FCVTZS`/single-texel/luma behavior. The horizontal FOV should determine one equal focal scale in both axes; deriving an independent vertical focal scale from `vertical_fov` would not match this native model.

No Rust source was changed because this scoped task forbids source mutations and the live Gamma accessor's dynamic model/correction pointer remains unjoined. A source change before that join could replace one approximation with an unverified camera assumption.

## Direct probe and limits

`gamma-sample-linear-camera-probe.py` executes original `LinearCamera::Project` and `Unproject` machine code under Unicorn with a synthetic 320×240, 70° camera whose fields encode the recovered no-correction model. Results are in `gamma-sample-linear-camera-results.json`. The probe is repeatable with `PYTHONPATH=/tmp/gcam206-python python .../gamma-sample-linear-camera-probe.py`; it asserts three ordinary projection cases, exact right-edge acceptance versus the next pixel, rejection of positive-z, and five inverse-projection cases including the center, corners, and a negative subpixel coordinate.

The synthetic object confirms the method arithmetic and float32 outputs; it does not invoke the GammaAdjuster with a full production accessor. That larger native run is not bounded while thumbnail accessor layout, image descriptor ownership, and the production camera/correction object join remain unresolved. The direct projection probe and static loop evidence close the coordinate/rounding contract without claiming stock-device pixel parity.

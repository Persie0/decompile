# Checkpoint 226 — original fresh-session camera handoff replay

Target: original Google Camera 8.8.225.510547499.09,
APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`,
ARM64 `liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Evidence that motivates this checkpoint

[Checkpoint219 live registration handoff](../checkpoint219/native-camera/live-registration-handoff.md)
and [checkpoint217 source-camera lineage](../checkpoint217/source-camera-lineage.json)
establish these **static** call edges:

1. Fresh Init at `0x10f014–0x10f024` constructs 1600×1200
   `LinearCamera` at `0x331344` from caller FOV. The constructor
   clears correction pointer `camera+0x30`.
2. Builder `0x10f140` and factory `0x10f3a4` clone via virtual `+0x10`.
   Native clone reconstructs intrinsics from stored f32 FOV radians.
3. For a decoded JPEG, `0x11bec0–0x11bed4` resizes the session's
   camera via virtual `+0x70` to actual decoded width and height.
4. The estimator AddImage entry `0x11d570` clones its argument camera
   at `0x11d5b4–0x11d5c4`; when the cloned width differs from matcher
   width 1600, `0x11e148–0x11e158` calls virtual `+0x68` to normalize width.
5. `StandardRosette` `+0x60` at `0x3450dc` clones its camera.
   The finalizer clones rosette camera 0, resizes to source image 0's
   decoded dimensions, and passes a shared prototype to `0x3440ec`.
   The helper clones that prototype once per accessor image rather than
   choosing a different model for each.

## Controlled original-code experiment

`native_live_camera_lineage_probe.py` invokes the **original ELF's**
camera constructor `0x331344`, clone `0x3315f8`, 2D resize
`0x3317bc`, width-only resize `0x331690`, projection `0x331b54`
and unprojection `0x331c38` in that documented order for six finite
capture geometries. It imports the previously measured checkpoint218
native camera VM and records after every stage the nine camera words,
one forward projection, one inverse projection and all `tanf`
arguments/results.

The experiment does **not execute the complete native**
`AddImage(0x11d570)`, capture session or finalizer entry. Instead it
executes the actual subroutine instructions in a statically recovered
call sequence. Its caller FOVs and decoded image sizes are synthetic.
The saved camera correction pointer is null throughout; later writer
provenance and non-null correction callbacks remain unproved.
The imported `tanf` is replaced with Python `math.tan` rounded to
f32, as in checkpoint218. It is not a measured Android Bionic libm result.

The six cases cover unchanged 1600×1200, downscaled 1280×960,
4032×3024 phone photo, 3024×4032 portrait, 320×240 and odd-aspect
601×799. Both the width-identity and width-normalization branches
must be represented, including integer rounding, clone reconstruction
and retained FOV.

## Validation and integration boundary

The public [Playground checkpoint226 workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-camera-lineage-226.yml)
runs the probe after checking both original file hashes; its output
is stored as a native fixture. A Rust check can use the recorded
`tanf` returns as an injected oracle, reproduce each stage, compare
all f32 word bits and maintain source-camera provenance independently
of platform `tanf`.

No runtime renderer or estimator camera model is changed by this
research. Existing `SourceImage` and `CapturePose` persist only
path/pose/H-FOV/V-FOV without the original native stored source FOV,
decoded image-size lineage, null/non-null correction proof or model
identity. Replacing the production renderer or optimizer on a guessed
square-pixel assumption would make unsupported image sessions worse.
A future explicit verified camera-provenance model can opt into native
projection after preserving those data.

**Open:** actual device FOV and `camera+0x30` correction writes,
integrated native AddImage execution, matching camera rays at feature
locations, multi-image seam masks, full-size render and pixel equality.

# Checkpoint 199: orientation, image-adjustment, blend, and app parity joins

## Scope

This continuation audits Google Camera 8.8.225.510547499.09 and the pinned
`liblightcycle.so`, SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Twelve focused Luna tracks ran in successive waves (up to six child agents at
once), covering the native image-adjustment path, sentinel planes and seams,
pose handoff, capture exposure, target layout, display orientation, the app
UI and notification lifecycle, source-camera projection, alignment and
rendering performance. Raw addresses below are ELF virtual addresses unless
otherwise stated.

This report corrects one sequence error in checkpoint 197 and records new
joins without converting unresolved paths into product assumptions.
Checkpoint 198 remains the preceding dated checkpoint; checkpoint 199 is the
latest result.

## Correction: raw pitch is checked before normalization

Checkpoint 197 describes the classifier as normalizing the matrix before
computing pitch. That order was wrong. In `0x10fc60`, instructions
`0x10fc78–0x10fc90` compute `-raw_m[5]`; `asinf` converts it to radians,
then degrees. The classifier returns status zero only when the absolute raw
pitch is **strictly greater than 40°**. Exactly 40° continues.

Only after that gate does `0x10fcc8–0x10fcd8` copy all nine f32 matrix values
to a local buffer and call the in-place helper `0x1107d4`. Roll is then
computed from the normalized matrix as
`atan2f(-normalized_m[3], -normalized_m[0])`. The strict roll sectors and
session-selected correction branch documented in checkpoint 197 remain
unchanged.

The helper's reconstructed transform uses `x = m[2]`, `z = m[8]`, and
`r = sqrt(x*x + z*z)`. For nonzero `r`, `c = z/r`, `s = x/r`; it rotates
rows zero and two:

```text
row0' = c * row0 - s * row2
row2' = s * row0 + c * row2
m'[2] = 0
m'[8] = r
```

Row one is unchanged. For `r == 0`, the helper uses a 90° fallback
(`c = 0, s = 1)). Independent Unicorn execution of the pinned instructions
matches identity, yaw-only, arbitrary and degenerate fixtures. External
`acosf`, `sincosf`, `asinf` and `atan2f` calls were host-math hooks;
Android Bionic's exact f32 rounding and the correction-selected virtual
branch are not validated. The app's classifier still accepts scalar pitch
and roll and its separate planned-axis coverage veto must not be replaced by
this helper without a device comparison and coverage regression.

## Gamma adjustment buffer and callback

At `0x333478`, the ImageAdjuster loop obtains a per-index source view through
an accessor virtual, resolves an indexed adjuster, allocates a new image
descriptor, and copies rows from the source view into that derived buffer
(`0x33365c–0x333728`). It passes the derived descriptor as callback argument
`x7` at `0x33375c`, alongside the source/region view and region record.
The `GammaAdjuster` virtual dispatch reaches LUT builder `0x39a77c` and
three-byte pixel apply loop `0x39a3a0`; that in-place update is on the
derived adjusted buffer, not the accessor's original image.

The callback is indirect through vtable slot `+0x10`. A separate trace shows
`0x33ea50` building mapped-coordinate/validity data and calling its warp
routine `0x33eda4`, but the callback object's vtable target and its direct
ownership of this exact adjusted buffer have not been joined. Do not claim
that this proves the adjusted buffer is the mapper's final pixel input.

The app's f64 gamma exponent and LUT formula are already merged to
PhotosphereCleanroom main as commit
`705cc91177e373f8cfbda3459a8d3b42a30f4a28`; the change fixes a byte-level
precision boundary. The app applies the LUT during source decode before seam
and final rendering. This establishes the scalar LUT math, not complete
native object ownership or pixel parity. No additional gamma code change is
supported here.

## Pyramid sentinel and seam-mask handoff

Two setup families, `0x320e0c` and `0x321efc`, create level descriptors for
the same three parent fields `+0x50`, `+0xd8` and `+0x160`. Each passes
those descriptors to `0x322ffc`. For descriptors with metadata type 1,
the initializer fills levels 1 through N−1 with halfword `0x8000`
(`-32768`); level zero is handled separately. It respects row stride and
has scalar/vector fill paths.

The parent `0x32114c` calls overlap accumulator `0x323f2c` in modes 1, 0
and 2. Mode 1 and mode 0 use selector 0; mode 2 uses selector 2. The
mode-0 contrast-matched signed-16 consumer at `0x324f88–0x324fe0` recognizes
`-32768`, treats the previous destination as zero, adds the incoming
update and saturates to `[-32767, 32767]`. Mode 1 uses a byte path; mode 2
has a distinct gated signed-16 path. This joins the sentinel producer and a
consumer in the same parent class. It does **not** show which runtime
descriptor is type 1, which semantic plane reaches a given mode, or how
those planes map through collapse and final RGB/YUV output. The sentinel is
not proven to be a seam weight or label.

The main seam path is more directly joined: the render factory
`0x31c618` selects mask provider and blender as separate objects; the main
loop at `0x31e8ac` gets a dense per-image mask from provider virtual
`+0x28` and passes it to the multiband blender virtual `+0x20`. Seam helper
`0x33478` materializes occupancy RLE with fill value **1**, so final mask
pixels are binary coverage. The pyramid sentinel cannot be substituted for
this binary mask. The engine already uses 0/1 masks and has isolated signed
fixed-point helpers; no complete native blend port is justified without the
remaining descriptor-to-collapse mapping and a parent-path fixture.

## Capture poses, restore and projection

In a live GCam capture, the pre-still preview pose is queued by Java through
`AddImage(pose)`; after the still request, the JPEG callback samples another
sensor matrix and writes the callback-time pose to `orientations.txt`.
Native image processing then runs incremental visual alignment and the final
renderer consumes its fitted `StandardRosette`. This means the callback
sidecar is not proven to overwrite the queued AddImage pose. The exact
sensor-prior residual and transform relationship between these snapshots
and the fitted rosette remain unresolved.

Native restore loads saved image paths and nine-float `rosette_T_cams`
entries and renders from that saved rosette. The app importer seeds source
poses from callback-time `orientations.txt`, converts the matrix, then
rebuilds its visual-alignment graph. These flows are not established as
identical. Keep the app's JPEG/pose pairing invariant; no pose precedence
change is supported by the trace.

The native/default scan generator and hit logic match the app's recovered
production path: selector-zero full rings, FOV-derived latitude steps,
equatorial and other-ring overlaps, nearest-target selection, and strict
dynamic hit radius. The app's extra coverage planner is intentionally
conservative: it emits all northern rings before southern rings and adds
explicit poles with a per-axis aiming margin. This differs from stock target
ordering and pole termination but protects a bounded gap witness; it is a
coverage policy, not evidence that the native selector was ported incorrectly.
Keep ordering parity separate from conservative coverage.

The app preview header is fixed-height outside the preview/overlay viewport.
Its corner direction badge persists when the selected target moves behind
the camera or outside the viewport, and screen projection/FOV swapping has
tests for all four display rotations. App tests cover these layout contracts,
but no source establishes GCam's exact rendered UI layout.

The app also keeps camera mount orientation separate from display rotation.
The recovered GCam fixed X rotation and display Z rotation are documented at
the renderer boundary; the trace does not justify moving either into raw JPEG
pose or target opacity math. A physical cardinal-direction capture across all
four display rotations is still needed to settle a possible device-level
sensor/display mismatch.

## Exposure, service lifecycle and performance

The inspected stock Photo Sphere Camera1 path leaves AE/AWB locks off. The
app locks supported controls before the first accepted shutter without a
standard AE-convergence callback, and reopens/remeters after camera release.
No source-photo EXIF or capture set was available to attribute brightness
variation; stock GammaAdjuster is a separate post-capture correction.
Do not remove app AE/AWB locking or add a metering delay without paired
source-image/EXIF evidence.

The app's foreground service publishes terminal completion only after the
gallery copy and MediaStore `IS_PENDING=0` update succeed, then removes the
foreground notification and posts the terminal result. Its lifecycle tests
open the published URI. No normal path was found that leaves a live “saving
in gallery” foreground notification after publication. A narrow timeout
race can mark the task failed after the item is readable, but it does not
leave a stale saving notification. Seam progress counts completed source
passes and finishes after mask/crop finalization; it can pause during a long
per-source graph cut or finalization. It is measured work, not elapsed-time
ETA or stock-GCam global-percentage parity.

The native warp pool request comes from render object field `x25+0x200`
loaded at `0x423288`; requests at most one use serial row processing,
larger values may use a row-band pthread pool. This source tree does not
reveal the production request value. The app's benchmark hooks can measure
1/2/4/automatic worker counts and output hashes, but host timings do not
establish phone performance. Device stage timings, memory, thermal state,
and image hashes are still required before changing worker policy for parity.

## Lens and alignment boundaries

The app's normal registration and final-render paths both use undistorted
pinhole geometry from the supplied FOVs. The optional `camera_models.rs`
types are not consumed by production stitching. Native `LinearCamera`
construction starts with no correction pointer, but live session model
selection comes from a capture provider; this does not establish that live
captures never install a correction. No universal fisheye/correction change
is safe without a native capture fixture exposing model and calibration
coefficients.

Several native alignment behaviors already have counterparts in the app:
oriented-patch normalization, RANSAC controls, incremental source/edge
construction and sensor-pose priors. Remaining optimizer details and
image-identity ordering depend on incomplete call-path evidence. No separate
alignment behavior was sufficiently complete to port in this round.

## Port and remaining parity

The only new code port supported by these investigations was the f64 gamma
LUT precision fix, already merged to app main. The new traces justify
documentation corrections and rule out several speculative fixes; they do
not establish full 1:1 behavior. Remaining requirements include exact Bionic
f32 orientation behavior, live camera-model/calibration provenance, native
pose-prior and restore equivalence, complete coefficient-plane/collapse
ownership, physical source-image/EXIF comparison, and on-device image and
performance differentials. See [device validation requirements](DEVICE_VALIDATION.md).

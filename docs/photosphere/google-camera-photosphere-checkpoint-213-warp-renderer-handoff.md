# Checkpoint 213 — live warp arithmetic and renderer handoff

Target: Google Camera 8.8.225.510547499.09; original liblightcycle.so SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

This checkpoint resumes six investigation areas from the preceding session. Workspace maintenance removed the unmerged working files, so the saved conversation findings were reconstructed and the numeric/static probes below were rerun. Old reports of successful tests are not counted as new evidence. The merged app/research baseline is b60b879a7d6403aec2213a65084f4fb0c520b1f5 / b2af895e86a77ac077a68cac0dc06fd54902fdb9.

## Fast mapper and RGB sampling

The original factory 0x33e930, concrete warp 0x33ea50, serial grid-row worker 0x33eda4 and RGB sampler 0x116f7c execute. Only the point mapper's +0x10 virtual callback and storage/allocator services are controlled. Eight cases produce 1,357 sampler calls, with exact input callback records, sample-coordinate bits and output bytes. Source and destination row padding remain unchanged.

Grid size is `(extent-1)/step+2`; trailing nodes clamp to the final pixel, including duplicate edges. Corner classification uses mapped X greater than zero. All-invalid cells are black; mixed cells invoke the point callback for each pixel. Fully valid interpolation uses binary32 reciprocal multiplication, not per-pixel division. The sum order is bottom-left weight plus (bottom-right weight plus (top-right weight plus top-left weight)); the original instructions use separate multiply/add operations.

RGB sampling performs horizontal interpolation on each row in binary32, then vertical interpolation, adds one half and truncates. Twelve additional original-code half-byte fixtures differ from the former binary64/FMA live sampler, establishing a concrete product discrepancy. The selected NativeFast10 renderer now uses the recovered interpolation and RGB sample kernels. The existing global grid/crop/tile anchors, camera equations, mixed fallback and source geometry remain in place.

Tests compare two full live grid cases bit for bit against original sample coordinates, replay all 1,357 original RGB samples and check all twelve boundary cases through the live sampler. The controlled point callback does not establish physical-camera or lens equivalence.

## Blend driver

Seven executions of 0x320058 retain 33 worker calls, including a false WillItBlend predicate, false/true workers, two strips and five strips. Canvas dimensions are supplied by a controlled geometry accessor; the predicate and source worker are controlled. The driver starts initialized with horizontal wrapping enabled. Its rectangle/crop/overlap arithmetic executes from the original library. Alternate initialization and the nonwrapping edge-padding branch are outside this probe.

The origin must be even before the predicate. A false predicate produces no calls; a true predicate returns true even if the worker returns false. Each strip uses the original rectangle followed by minus-width and plus-width rectangles, sharing the mask view. Splitting compares the signed wrapping `(right-left)*(bottom-top)` with `max(trunc(f32(wrapping canvasWidth*canvasHeight)*0.05),5000000)`. The strip-width division uses the fixed 5,000,000 numerator, not that computed threshold.

For a 10,000-square canvas and ROI [0,0,2999,1999], strips are [0..2499] and [2498..2999]. A 20,000-square canvas with ROI [-4000,0,17999,999] yields [-4000..999], [998..5999], [5998..10999], [10998..15999], [15998..17999]. Later strips overlap by two columns and zero those mask columns during all three worker calls; the original mask is restored afterward. A 20,000 by 10,000 canvas and ROI [0,0,5999,999] remains whole under the ten-million comparison threshold.

The checked private planner supports this prepared, wrapping case. It preflights allocation, validates even origins and checked endpoints, and rejects degenerate strip widths. It does not emulate native assertion behavior or yet drive production rendering.

## Camera, mapper and renderer ownership

The direct mapper 0x33f3e0 is constructed first. Its returned pointer is preserved in x21; 0x31f140 returns the blender into x0. The call into 0x31cc5c passes mapper in x0 and blender in x1. The constructor's `stp x20,x21,[state+0x10]` therefore stores **blender at state+0x10 and DirectPixelMapper at state+0x18**. At 0x31eccc those become processor x0 and mapper x3. Earlier intermediate interpretations that reversed these fields are superseded. Twenty-one bounded instruction assertions retain this correction and related virtual-slot joins.

Inside DirectPixelMapper, +8 holds the source rosette and +0x10 the output camera. The forward wrapper 0x33f544 applies the two ordered float wrap loops, then output-camera +0x88 unprojection, then rosette +0x98 source projection. Eleven wrapper executions preserve the unusual fractional seam behavior: -0.5 remains -0.5 after the add-width loop followed by the subtract-width loop; 719.5 at width 360 becomes -0.5. The app's existing ordered wrap already matches, and receives additional regression coverage.

The preceding camera investigation traced decoded JPEG dimensions into the session camera's +0x70 setter before AddImage, cloning that configured camera into the rosette. The candidate Linear camera's compound setter scales both focal lengths by the width ratio and applies the divide-first half-pixel height update to cy. The current merged app already implements this arithmetic and retains six native bit-pattern cases in native_linear_camera_resize.json. A stale-worktree draft incorrectly presented this as a new missing fix; no camera_models.rs change is made here. Actual live camera subtype, FOV creation, optional correction coefficients and device/mode selection remain unresolved.

## Seam bounds and level distance

The inherited seam ancestry identifies 0x337860 -> 0x337958 -> 0x337ab8 -> 0x337e68 -> projection/occupancy producer 0x3364fc. Dense graph-label ingestion 0x39ca90 is downstream. These ancestry findings are retained from the prior investigation, rather than presented as newly executed full seam initialization.

New numeric probes execute 0x337ab8 for eight rectangles and 0x337f4c for eleven projected coordinate pairs. Projection adds 0.5 in binary32 then FCVTMS rounds down: -0.5 maps to 0, -1.5 to -1, -2.5 to -2 and 359.5 to 360. Expansion pads, vertically clamps, wraps horizontal endpoints once, collapses full spans, applies only the clip rectangle's vertical fields and rounds left/top down to even. Right-wrap [7,1,8,4] with pad 1 at 8x6 becomes [-2,0,1,5]. These generic context callbacks are distinct from the DirectPixelMapper virtual slots; their identity is not assumed.

Thirteen original 0x320dec executions for levels 0..12 establish `1 << (max(levels,3)-1)`, hence 512 at ten levels. This method also supplies provider padding in the mapped caller, but the full output-width rounding caller has not been proven. The production width policy remains unchanged.

## Production adapter still required

PreparedPhoto currently supplies an independent RGB renderer, global seam weights and coverage fallback. The native worker consumes an actual warped RGB patch plus a binary unit mask, ordered sources and even world origins. Naively converting current labels into masks would lose pixels where coverage falls back to a different geometrically valid source. Full-canvas YUV allocation also needs a bounded-memory integration, and partial wrap crops need the correct finish path. The native branch must replace the appropriate multiband source-processing path; postprocessing the finished RGB mosaic is insufficient.

These dependencies remain the next substantive parity task. The private strip/bounds ports preserve established logic without falsely selecting an incomplete native renderer. Physical-image/exposure/sensor/timing, complete camera models, UI equivalence and exact encoding remain open. There is no full 1:1 claim.

## Final validation and integration

Author review completed; the final grouped Rust suite passed 346 checks across 17 targets. All 135 product blobs match tested source 1e2d2e9915e0b00163603a1dc752a3cbe83fc457. Public Playground run 40043157773 passed both release JNI ABIs, APK/instrumentation builds, 16 KB alignment and all 28 Android tests. Private diagnostics and screenshots merge through app PR19 into PR18. App main is eb2f92fdbbfaae1d226839b26a03a9f02cb91b58, with the same 135 product blobs.

The local scalar sampler microbenchmark records medians 34.5013/18.9281 ms per million samples, a 1.8228x ratio. This measures the kernel on x86_64, not full stitching or a phone. Raw trials and the executable benchmark are retained beside the native probes. source-pin.json, source-proof.json and android-validation.json retain exact provenance.

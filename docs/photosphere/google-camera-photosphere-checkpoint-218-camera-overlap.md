# Checkpoint218: complete camera reconstruction and bounded native overlap

The port now reconstructs the original null-correction linear camera from stored FOV, fixes four measured compatibility arithmetic details and admits retained native overlap strips that the former host cap rejected. Camera factory and renderer selection remain unchanged; this is not a full physical 1:1 or dark-frame attribution claim.

## Complete camera execution after the checkpoint217 handoff probe

Checkpoint217 traced the fresh LinearCamera through two clones into session+0x58 but intercepted initializer0x331118 during its three numeric handoffs. The new oracle runs the original constructor0x331344, initializer0x331118, focal update0x331954, clone0x3315f8, both resize bodies and projection/unprojection through completion. Only imported tanf uses Python host math rounded to binary32, alongside existing storage services. No initializer, clone or point body is replaced.

Eleven cases retain43 camera states and387 camera words,258 projection validity results,290 valid projected scalars and516 unprojected scalars. Cases include repeated fresh-builder clones, portrait/odd dimensions, altered intrinsics, tiny-center width identity, a zero-height shrink and large signed-integer dimensions. Clone sources remain unchanged. The private explicit state retains stored radians, current intrinsics and cached reciprocals. Its reconstruction uses the original double radians-to-degrees multiplier, narrows to float and reinitializes from dimensions. Ordinary Rust copying retains the state and is deliberately distinct.

The compatibility helpers now multiply by rounded reciprocal focal values for inverse projection, preserve width-only identity exactly, retain zero-height shrink instead of clamping to one, and compute centers after float conversion of integer dimensions. Fifty recorded inverse pixel pairs differ when replaying the former direct divide formula; repeated states are included, so this is not a count of unique image defects. Public FOV construction also uses the original precomputed degree multiplier and checked positive signed-i32 image geometry. The explicit native state can retain zero height where the native shrink/reconstruction does; normalized two-dimensional resizing from a zero-height source is rejected.

All asserted words and valid pixels match the imported-tangent corpus. Tests inject the recorded31 tangent outputs to isolate operation order from platform libm. Production wrappers use platform f32::tan, so Android/Bionic tangent equality, non-null correction objects, actual calibrated FOV and real photographs remain outside this proof.

## Strip overlap was blocked by the host budget

The retained original split case has5002x1000 rectangles: a five-million-pixel core plus two leading columns. Nine wrapped dispatch rectangles exceed the former host cap. The source planner already reproduces those original calls, so re-splitting them would risk moving the ten-pixel mapper anchors. Instead the shared fixed cap becomes5,032,768 pixels: core plus two columns at heights up to16,384. Native strip boundaries, masks and mapping arithmetic are unchanged.

The budget proof retains21 original split-call dimensions and their source fixture Git blob. A later strip has at most floor(5,000,000/height)+2 columns, bounding its area by5,000,000+2*height. One RGB patch is now at most15,098,304 bytes, an increase of98,304. Exhaustive short-axis shape evaluation bounds the two-float grid payload to8,052,448 bytes, below8MiB. The new dimension regression covers former cap failures and the old before-allocation/callback rejection check remains. This does not bound the whole canvas/process or newly prove a large-image split-driver RGB result.

## Validation and remaining scope

The final grouped Rust suite passes366 checks /17 targets. The camera-only preliminary365-check source/run is retained separately; the final frozen source includes the late overlap fix. All147 product blobs match final tested source43d17ccddb93a8e6b3f06f49c708df1b34c242ab. [App PR28](https://github.com/Persie0/PhotosphereCleanroom/pull/28) contains the port; final Android and merge pins are retained with [all evidence](../../research/photosphere/checkpoint218/README.md) after completion.

Actual device FOV/correction state, upstream seam outputs, complete large-canvas/split memory integration, live native-YUV selection, exact encoding and physical capture/UI/exposure/timing equality remain open. Findings, arithmetic counterexamples, failed hydration checks/corrections, preliminary/final validations and all three research indexes are retained.

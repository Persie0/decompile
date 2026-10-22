# Accepted-pose coverage counterexample

This witness describes the pre-0.8 baseline behavior at source `ad9704e9bba68a6a6ea55b62149b8bc5fcd95f30`. The subsequent policy port is reviewed in [coverage-orientation-policy-review.md](coverage-orientation-policy-review.md).

## Finding

The bounded search found an actual accepted-pose set that leaves nominal frustum gaps in the host 70×55° landscape plan. Begin at +50° pitch, then rotate the phone 90° about its optical axis before the first capture. The native orientation classifier exempts all rolls above |pitch|>40°, so this first pose is allowed and the saved source changes the persistent axis reference to the rolled portrait axis. Keep that optical-axis roll for the remaining captures. Three sources then point 2.74° away from their target centers; every other source is centered. At zero angular speed, the native adaptive hit radius is 2.75°, so all three displaced poses remain inside the strict target-hit gate.

The full set captures all 31 targets in a reachable neighbor order, with the intended ID nearest at every shot. The recomputed first-source classifier selects `orientation_shift_90=true`; shifted roll is 180° for the low-pitch captures and therefore has status 0. High-pitch captures pass the native exemption. No movement gate is approached because the modeled capture speed is zero. At the modeled shutter callback, the same target and pose remain eligible, so `CaptureActivity.capture()` accepts them again and commits them in sequence.

Before the offsets, both the matching roll-0 set and the all-roll-90 set cover every 1° ray center. After the three accepted offsets, the sampled ray at latitude −15.5°, longitude −25.5° is outside every source frustum; 14 of 64,800 ray centers are uncovered on the 1° raster. This is a nominal coverage failure in the stated pinhole-frustum model, rather than a clearance-only metric. It does not claim a gap in a photographed panorama or prove continuous coverage outside the sampled grid.

## Capture eligibility and traversal evidence

The implementation in `engine186/src/targets.rs` activates target 0 first and then builds a graph between adjacent latitude rings and wrapped neighbors. `evaluate_capture()` chooses the nearest target across all states before checking whether that target is active; an active target is hit only when its dot product is strictly greater than `cos(hit_angle_deg)`. With speed 0, `adaptive_hit_angle_deg()` returns 2.75°. The probe ports those rules and checks that every selected target is active at its turn, nearest to its recorded camera direction, and less than 2.75° away. It reaches all 31 targets.

`CaptureActivity.guidance()` sends the current forward vector, persisted `captured_ids`, and gate fields into `targetGuidanceJson()`. Once a source has been saved, `orientationShift90()` uses its quaternion rather than the planned pose. `updateGuidance()` calls `capture()` only for `capture_allowed`; the camera callback recalculates guidance and requires the same target hit before storing the shutter pose. `CaptureSequence.reserve/commit` then appends each durable target ID, which reproduces the verified traversal. The check assumes each exposure is taken while the modeled pose is held steady.

## Least-disruptive safety recommendation

For this demonstrated path, the smallest effective host-side safeguard is a per-frame planned-axis check at shutter validation: require the live raw-camera axis class to match the axis used to generate the persisted target layout, including above the native 40° pitch exemption. A first-source-only guard stops the first mismatch in this example, but it does not constrain later high-pitch roll changes after a correctly aligned first shot. Keeping accepted source axes aligned with the plan preserves the planner's existing 3.5° inset in both axes while retaining the current hit gate. If mixed-axis capture is desired, the alternative is to validate or regenerate target coverage against the actual stored source axes before committing each photo.

## Reproduction and limits

Run:

```sh
python research/photosphere/checkpoint186/accepted-pose-coverage.py
```

The script uses the host planner's 3.5° FOV inset, 0.6 vertical step, ring counts, and start-pitch lattice. It searches all 1° sky-ray centers with less than 2.74° baseline edge clearance, then tries camera-center swings in 2° tangent-direction increments. It verifies the exact chosen directions and orientation status after constructing a shared uncovered ray. The JSON archive records the deterministic first counterexample. This is a bounded geometry reproduction, not an Android run or a continuous cover proof; no production source was modified and no broad test suite was run.

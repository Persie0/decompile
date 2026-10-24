# Coverage/orientation review — checkpoint 219

## Finding

The target lattice and orientation safeguards have substantial coverage already. I found no evidence that a new target geometry or roll-policy change is the next justified port. The clearest remaining acquisition-path difference is decision cadence: GCam evaluates target/capture flags on each preview frame, while `CaptureActivity` samples pose and evaluates target guidance from a 50 ms UI timer. That is at most 20 decisions/sec and can miss a short target-hit window while the camera is moving; it is a plausible cause of a skipped spot, though the user's specific room capture is not available to establish causality.

## One concrete next port

Move target-hit/capture-gate evaluation onto the Camera1 preview callback cadence, retaining the existing one-outstanding-request reservation and durable-commit semantics. Treat each preview frame as a one-shot decision opportunity and request a still only for that frame's accepted target/gate result. Keep UI guidance rendering on the timer. This ports the observed original event cadence without changing target positions or relaxing orientation/motion gates.

Evidence:

- Original per-frame flow: `decompile218/docs/photosphere/google-camera-photosphere-implementation.md`, lines 303–313: Java calls `ProcessFrame` for every available low-resolution preview frame and reads `TakeNewPhoto`, `MovingTooFast`, `TargetHit`, and `PhotoSkippedTooFast`.
- Original one-shot behavior: same file, lines 1497–1518: `ProcessFrame` recomputes/clears capture flags and sets `TakeNewPhoto` after target hit and gate checks; checkpoint 198 recap says app consumes decisions with one request outstanding (`decompile218/docs/photosphere/google-camera-photosphere-progress.md`, around line 2745).
- Current host cadence: `engine218/android/app/src/main/java/at/persie0/photosphere/CaptureActivity.kt`: `tick` runs `updateGuidance()` then reposts after 50 ms; `updateGuidance()` calls `currentPose()`/`guidance()` and starts capture only when `capture_allowed` plus `target_hit` are true.
- Current camera capture path rechecks target and gate at shutter callback in `CaptureActivity.capture()`, so moving the decision trigger to preview cadence can preserve the existing safety check and `CaptureSequence` reservation.

## Existing behavior and limits

- Current target code chooses the closest target across all states before eligibility and only returns an active target inside the adaptive hit angle (`engine218/src/targets.rs`, `TargetManager::evaluate_capture`). A nearer inactive/captured target intentionally blocks a farther active target, matching the recovered native rule.
- Coverage guidance is explicitly a host planner. Its tests sample full-sphere frusta for portrait/landscape and narrow FOVs (`engine218/src/targets.rs`, `coverage_planner_closes_portrait_and_landscape_frustum_gaps`, `coverage_planner_extends_narrow_vertical_fov_through_poles`, and `pitch_aware_coverage_closes_full_sphere_gaps_from_positive_and_negative_starts`). This is evidence against another speculative lattice tweak.
- Immutable-plan/nonpolar roll checks are already in `CoverageOrientationPolicy.kt`; corresponding tests include a recovered quarter-turn witness and recorded accepted-pose witnesses (`CoverageOrientationPolicyTest.kt`).
- Repair targets are a separate bounded safety net (`engine218/src/capture_coverage.rs` and Android `CoverageRepairPolicy.kt`): they are derived from saved source poses/FOVs and only suggest compact uncovered components, with explicit limits. Checkpoint 215 says symmetric/annular gaps were addressed. This does not prove every dark or missed room patch is acquisition coverage.
- No retained evidence links this user's reported skipped spots to cadence, actual camera FOV/correction, or renderer output. The cadence port is supported by direct original-vs-host behavior evidence, but it should be validated against a reproducible missed-hit trace before claiming it fixes the reported room capture. Checkpoint 218 still records physical capture and full parity as open.

# Checkpoint 198: capture mailbox, target geometry, overlap state, and port review

## Target and evidence scope

This continuation audits Google Camera 8.8.225.510547499.09, `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. It combines independent Luna traces of capture gating, pose handoff, raw orientation, target geometry, overlap/blend planes, registration, exposure, and rendering performance. Addresses below are raw ELF virtual addresses unless noted. See [checkpoint 197](../../research/photosphere/checkpoint197/google-camera-photosphere-checkpoint-197-region-overlap-and-parity-audit.md) and its static/Unicorn probes for the preceding direct analysis.

## Per-frame capture mailbox

`ProcessFrame` (`0x0eeef4`) invokes the preview frame processor at builder slot `+0x20`, then evaluates `TargetHit` at slot `+0x38`. It clears `PhotoSkippedTooFast` and `TakeNewPhoto` each frame and stores the new target-hit flag. It sets `TakeNewPhoto` only when capture is allowed, a target is hit, movement is not too fast, and `DeviceOrientationStatus` at slot `+0x78` returns zero. The globals were joined through relocations: TargetHit `0x4170d8`, TakeNewPhoto `0x4170d9`, MovingTooFast `0x4170da`, PhotoSkippedTooFast `0x4170db`.

The signal is a recomputed one-frame edge, not a durable native queue. Java must consume it on the frame that produced it and keep only one still request outstanding. The app already rechecks the target/pose before shutter, has one pending Camera1 request, and guards capture with a sequence token. The trace does not support adding automatic retry/debounce or changing target spacing.

The tracker update at `0x0f24b4` rotates its preview buffer, runs frame analysis, and conditionally invokes tracking helpers. Its cached 3×3 pose is copied by `0x0f25a4`/`0x0f25b8`; a separate validity byte at `+0x2e4` is cleared/set by another path. The connection between this tracker mailbox and the session-builder pose used for TargetHit is still unresolved. No tracker algorithm port is justified.

## Two pose snapshots in the Java/native still handoff

When native reports `TakeNewPhoto`, Java calls `AddImage(previewPose)` before it requests the still. The asynchronous JPEG callback later reads another sensor matrix and writes that matrix to `orientations.txt`. Native session restoration parses the nine-float-plus-checksum sidecar and associates each record with an indexed JPEG; visual matching and bundle adjustment then refine image poses. Static evidence does not establish whether the preview pose or sidecar pose has final-transform precedence.

The app captures the pose at its shutter callback and commits it with the JPEG/source record; the sidecar is regenerated from committed records. This preserves JPEG/pose identity and is the closest observable Camera1 shutter timestamp. The native two-snapshot timing does not prove the app has a coverage-gap bug. Keep the app pairing invariant until a render-path trace or matched device capture establishes which native pose is consumed.

## Raw orientation gate: scalar parity is not matrix parity

The native gate (`0x10fc60`, reached through builder slot `+0x78`) reads `asin(-m[5])`, converts to degrees, and exempts the frame only when `abs(pitch) > 40°`; exactly 40° proceeds to roll classification. It copies the nine f32 matrix values and calls in-place normalization helper `0x1107d4` before roll calculation. PLT targets identify `acosf`, `sincosf`, `atan2f`, and `asinf`; the normalization equation is not sufficiently reconstructed to port.

The roll intervals are strict: status −1 for `(20°,90°)` and `(200°,270°)`; status +1 for `(90°,160°)` and `(270°,340°)`; all endpoints are accepted. A session-dependent branch can add 90° and wrap. The app's Rust scalar classifier matches the intervals when given equivalent scalar values. Android v2's plan-relative roll gate is a distinct host coverage policy and already prevents a checkpoint 186 accepted-pose gap witness. Do not replace either policy with a guessed matrix normalization.

## Target lattice and coverage review

Photo Sphere uses the full-circle target generator anchored to the initial filtered pose (selector 0). Ring latitude spacing is `verticalFov × (1 − 0.40)`; equatorial rings use 0.40 overlap and other rings 0.325. Ring population is `floor((2π / horizontalFov) / (1 − overlap) × cos(latitude))`, rounded to an odd count; azimuths are uniform. Near-pole rings collapse to one target when `cos(latitude) < 0.05 × verticalFov`, and generation stops at the recovered `−0.25 × verticalFov` cosine bound. The target manager chooses the nearest target across all states, considers it in range above `cos(15°)`, and reports a hit only for an active target strictly inside a dynamic 2.75°–3.50° radius.

The app already mirrors the production lattice, nearest-target behavior, FOV axis swap, and screen projection. Its immutable v2 planned axis, explicit poles, and 3.5° per-edge coverage inset address a previously reproduced gap case. Checkpoint 187 bounded 1°-sky sampling found no uncovered samples across 56 configurations / 896 accepted pose sets; that is useful regression evidence, not a proof for all lenses and poses. No new target-geometry port was found.

## Overlap and collapse planes

The parent path `0x32114c` processes three planes, calls the overlap accumulator `0x323f2c` in modes 1, 0, and 2, then collapses and interleaves. The 16-bit borrowed view (`0x325c40`) and byte view (`0x3121bc`) retain their refcounted backing owners and carry byte row stride. In the overlap neighborhood, a byte at horizontal offset 3 gates checks across seven signed halfword samples.

Valid i16 accumulation clamps to `[-32767,32767]`, reserving `-32768`. The overlap path compares that exact value, and `0x324f88–0x324f98` explicitly replaces it with zero before an addition. This supports interpreting `-32768` as invalid/no-sample state, not a weight. The producer/initializer for the plane passed to the overlap consumer remains unjoined. Normal collapse (`0x32b348`) and alternate edge collapse (`0x32cb18` / `0x32cc34`) consume i16 views but do not read the byte gate. A port that converts the sentinel into a valid zero or weight could make uncovered cells contribute; no production blender change is safe yet.

## Registration, dark frames, and speed

The native registration graph uses point/line RANSAC with a 2.5° angular gate and at least two inliers for an edge; the largest connected component is retained. Global focal refinement uses robust point/line residuals and sensor priors. A dense-flow pose refinement is also recovered, but its complete Jacobian/convergence behavior is not. The app already keeps an incremental registration session and reuses refined poses; its optimizer remains an independent implementation. A seam graph cut selects masks inside overlap and cannot create coverage absent from all source frusta. No new optimizer or seam port follows from these traces.

The GammaAdjuster changes pixels after capture. It does not control sensor AE/AWB. The stock Camera1 path is documented as leaving AE/AWB locks off; the app locks supported controls on the first accepted shutter, without an AE-convergence callback. Camera cadence or first-frame convergence could explain exposure variance, but the missing source photographs/EXIF prevent attribution. Do not change capture locks or gamma based on this evidence alone.

GCam's final warp uses row-band work items through a pthread pool, but the production thread count is unknown. The app already reuses alignment and has benchmarked Gaussian reuse and shared seam-mask neighborhoods; all current timings are host-only. Parallelizing output tiles would interact with shared caches and requires a device benchmark. No safe unmeasured speed change was found.

## Verified gamma precision port

Checkpoint 197 confirms `0x39a77c` builds `trunc(pow(i/255, gamma) × 255)` and `0x39a3a0` applies the table in place. A bounded Unicorn run matched all 256 values for each of five exponents; the `pow` hook uses host Python `math.pow`, not Bionic. The clean-room app now keeps the solver's `f64` exponent through seam generation and final rendering, narrowing only for the public `f32` report. For `gamma = 1.5607661686893803`, index 159 is 122 in double precision and 121 after the previous f32 narrowing. Regression `gamma_lut_preserves_double_solver_precision` pins this case. The port is merged to `PhotosphereCleanroom` main as PR #3, commit `705cc91177e373f8cfbda3459a8d3b42a30f4a28`.

Validation on the local port: 242 unit tests plus 30 integration tests passed; `cargo check --all-features` and `git diff --check` passed. `cargo fmt -- --check` reports broad pre-existing formatting differences in the inherited source and was not applied because it would rewrite unrelated files.

## Remaining gaps to 1:1

- Identify allocation and initialization of the sentinel plane and join it to collapse inputs.
- Recover the exact downstream consumer after `0x33375c` and resolve preview-pose versus sidecar-pose influence.
- Reconstruct and validate `0x1107d4` with raw f32 pose fixtures before any matrix-level orientation port.
- Compare source JPEGs, EXIF, sensor metadata, and rendered output from a stock-GCam capture against the app. The previously supplied sample image was unavailable in the workspace.
- Measure capture cadence and final render latency on actual devices; current speed benchmarks are host-only.

Complete Google Camera Photo Sphere 1:1 parity remains unverified.

# Checkpoint 187: bounded coverage sampling under the host orientation policy

## Finding

No nominal source-frustum gap was found in the deterministic sample. The probe tested 56 combinations of raw camera FOV, immutable landscape/portrait plan axis, and start pitch. It evaluated 16 fully accepted pose sets per combination (896 accepted sets total) against all 64,800 centers of a 1° sky raster. Every tested set covered every raster ray.

The sampling used the native slow-capture hit condition (`hit_angle < 2.75°`), nearest-target identity, a connected target traversal, and neutral native orientation status. It then applied the v2 host policy: nonpolar hits must remain within ±20° of the immutable plan's roll class, while only an actually hit explicit +90°/−90° target ID may use arbitrary roll. Each accepted set included roll-boundary cases, alternating per-target ±20° cases, smaller random per-target rolls, and pointing offsets up to 2.74°. Explicit pole hits also sampled arbitrary roll. Target order came from the checkpoint186 port of the native ring-neighbor traversal, and every capture's nearest target had to be its active target in that order.

This is a qualified negative result for the stated sample only. It does not prove that every allowed pose combination, every supported FOV, every sensor error, or every ray between raster centers remains covered.

## Matrix and result

The raw FOV pairs were 60×45°, 70×55°, 80×60°, and 90×70°. For portrait plans, the planner's world FOV axes were swapped while the source frusta retained raw sensor horizontal/vertical FOV. Start pitches were −70°, −50°, −30°, 0°, +30°, +50°, and +70°. Both plan axes were tested at each combination. Target layouts ranged from 19 to 51 sources.

The six deterministic pose modes included exact +20° and −20° boundary rolls with centered pointing, alternating ±20° rolls, seeded rolls with 2.74° offsets, seeded discrete rolls and 0°/1.37°/2.74° offsets, and seeded rolls/offsets up to 2.74°. Every mode produced accepted sets in every configuration. Pointing was constructed first and the camera frame was then built in a valid plan-relative roll class. This matters beside a pole: applying a minimum quaternion swing to the target-center frame can change extracted Euler roll, which would sample one handheld movement path rather than all allowed attitudes.

Machine-readable per-case data and aggregate counts are in [`host-policy-coverage.json`](host-policy-coverage.json). The reproducer is [`host-policy-coverage.py`](host-policy-coverage.py), which imports only the offline lattice, frame, neighbor, and traversal helpers from checkpoint186.

## Near-pole check

The probe checked a close near-pole pair in the 60×45° landscape layout starting at −70°: nonpolar target ID 46 is at +89.6°, and the explicit north-pole target ID 47 is at +90°. It is not exempt from the host rule, but the two IDs are distinct. At ID 46's exact center the camera forward vector matches its target direction and native nearest-target selection correctly returns ID 46: self dot is 0.9999999999999999 (about 8.5×10⁻⁷° from floating-point `acos` roundoff), while the pole dot is about 0.9999756307 (0.4° away). The ring target is reachable and active in the connected traversal. Its centered pose has planned roll 0°, passes the host policy, and receives neutral native orientation status (the native high-pitch exemption also applies).

The geometry was traced against production: `append_target()` stores `[cos(lat)·sin(lon), sin(lat), cos(lat)·cos(lon)]`; the probe's target directions use the same components. `CaptureGeometry.forward()` reads camera matrix column 2, and the probe's `frame(lat, lon, roll)` builds that column as `[sin(lon)cos(lat), sin(lat), cos(lon)cos(lat)]`. `TargetManager.evaluate_capture()` normalizes the camera direction, chooses the max dot product across all target states, then checks strict hit angle and active state. The probe asserts every target center selects itself before sampling and, for every sampled capture, that its own target is nearest and active in the traversal.

Near-pole movement can still change the extracted Euler roll: a minimum quaternion swing from the target-center frame may leave the planned roll class and be rejected with “Rotate device.” That is an intentionally rejected attitude. Constructing the selected pointing direction in an allowed planned roll class remains accepted; the probe samples such offsets up to 2.74°. The exact target center is itself accepted, so this did not reveal a deadlock or coverage hole. Other start/FOV combinations can generate near-pole rings; this sample does not exhaustively assess their device-noise sensitivity.

## Reproduction

From the workspace root:

```sh
python research/photosphere/checkpoint187/host-policy-coverage.py
```

Expected aggregate output: `status=no_counterexample_in_bounded_sampling`, 56 configurations, 896 accepted pose sets, all with zero uncovered 1° raster rays. The PRNG seed is fixed at 1872026. The sample models zero angular speed, nominal pinhole frusta, native target/traversal rules, and the host policy. It does not run Android hardware or the full capture app, model lens distortion or sensor error, or prove continuous coverage.

The earlier accepted-pose nominal-gap witness remains preserved in [`../checkpoint186/accepted-pose-coverage.md`](../checkpoint186/accepted-pose-coverage.md). This checkpoint neither overwrites nor invalidates that witness; the new host rule rejects its altered nonpolar source-axis class.

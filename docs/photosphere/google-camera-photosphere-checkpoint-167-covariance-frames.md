# Photo Sphere checkpoint 167 — covariance transport and Android orientation frames

Target: Google Camera 8.8.225.510547499.09, version code 66251366. Investigated 2026-10-21, Europe/Vienna. This extends and corrects checkpoint 166 from the same pinned source entries.

## Correction: the post-rotation helper transports covariance

In eas.java:132–137, the temporary incremental rotation is transposed; the attitude covariance is multiplied on its right by that transpose and on its left by the incremental rotation. The temporary increment is then set to identity. jfs.java:257–290, 644–656 and 719–734 confirm multiplication, identity assignment and transpose semantics.

Therefore, for a body-frame increment D:

- Attitude prediction/correction: R_new = D R_old.
- Covariance transport: P_new = D P_old D-transpose.
- Gyro prediction subsequently adds I times dt-squared.
- Accelerometer correction first computes (I-KH)P, then transports that covariance by the correction rotation.

This is **not orientation-matrix re-orthogonalization**. The previous checkpoint's two descriptions have been corrected. Omitting this transport leaves anisotropic uncertainty on the wrong device axes after motion; calling a rotation normalizer cannot substitute for it.

The numerical accelerometer Jacobian also has a confirmed sign: each column is (unperturbed residual minus residual after a positive 1e-7 left perturbation) times 1e7 (eas.java:202–220). This accompanies a positive left correction Exp(K residual). Reversing only one sign changes the filter.

## Frame interpretation from gravity and body rates

jfs stores row-major matrix elements and multiplies column vectors. First acceleration initializes R so R times (0,0,9.81) equals measured device acceleration, except its explicitly collinear fallback. Gyro prediction is R <- Exp(-body_omega dt) R. Together these establish R as a gravity-up-world-to-device orientation. Its inverse, R-transpose, maps device axes into that world. Gravity does not determine the world's yaw.

eas.java:389–403 packs R into column-major homogeneous form. eyi.java:120–135 then produces the renderer matrix:

    renderer = Rz(display_angle) R Rx(90 degrees)

The fixed X rotation is post-multiplied; the display Z rotation is pre-multiplied. This is the original renderer boundary, not a reason to apply another 90-degree correction inside a host that already converts device and raw JPEG axes.

For the independent Android host, its existing CaptureGeometry conversion consumes device-to-ENU. Supplying R-transpose is the matching boundary. That conversion applies the rear optical basis and ENU-to-engine basis, whose two reflections yield a proper raw-camera-to-engine rotation. Analytic checks cover upright gravity, body-yaw sign, noncommuting motion and raw camera mounts at 0/90/180/270 degrees.

## Initialization, timing and known edge behavior

The original interval and EMA computations use float32 before rotation-vector components enter double matrix math. The guard is strictly dt > 0.04f. The established flag starts true, the mean starts zero, and the inspected class never assigns false to that flag. The first long interval therefore uses zero. Normal intervals initialize/update the mean; outliers do not train it. Reset clears attitude/covariance and timestamps while retaining learned timing state. The standalone older Rust GyroTimingState remains an approximation and is not the Android filter's timing owner.

The vector-alignment helper returns identity when the cross product is exactly zero, including exactly antiparallel vectors (ljf.java:501–537). No accelerometer-magnitude gate is visible in the original update. These details matter when constructing compatibility fixtures. Independently added host rejection of non-finite/zero acceleration and nonpositive/nonmonotonic event timestamps is input validation, not evidence of the original policy.

SO(3) exponent/log computations in the port use independent standard Rodrigues/quaternion mathematics. Their floating-point branches and arithmetic order are not claimed to reproduce every original Java rounding decision.

## Persistent-capture host policy

The Android host needs a stable ENU heading after process recreation so previously stored anchor headings retain their meaning. Its independent bridge aligns world yaw once from a fresh reliable Android rotation-vector reference. The change is a right multiplication of R by a world-Z rotation; it preserves gravity/tilt and body-frame covariance. Later rotation-vector updates are ignored and that sensor listener is removed; ongoing attitude follows gravity and gyro.

This bridge is a host recovery policy. It does not prove the original capture-resume or absolute-heading lifecycle. A fresh magnetic heading may still differ across restarts, and uncorrected gyro bias can drift. Native visual relocalization and the original gyro-calibration estimator remain unresolved.

## Verification fingerprints

The selected ZIP chunks and extracted byte lengths/SHA-256 were independently rechecked in this continuation. Their blob IDs and offsets are recorded in checkpoint 166. Actual ZIP names include the prefix google-camera/8.8.225.510547499.09/ before sources/p000/.

| Entry | Uncompressed bytes | Extracted SHA-256 |
|---|---:|---|
| eas.java | 15,694 | 4e711bc7ea2542e058c9015e641e8582856438b53291a655c455a358bcf4ed35 |
| jfs.java | 29,238 | f578a3fc98bb5580a4029e644a00556d5d9a6b12a193fcdb1ecf4731fcb0f6fe |
| ini.java | 2,128 | 890c05178ad11faf4937fd2422cf5aabe0ae28f63f7b9a5bac4a8bc46f6e9a0b |
| ljf.java | 38,554 | 53db9ea54b3b01a5ed7e98b52d777da5e3ccfe311e97c0af1b8d5a72d56b81e9 |
| eyi.java | 3,679 | 5bb8a6e608a6bb7199ff6b2da1c1fb5eaa0c8df2cc85dabbc59be362661c9044 |

Only selected archive chunks were read. The complete archive hash, original-device sensor sequences, native bias ownership and stock decoded-image/timing equality were not verified. Original implementation remains outside PhotosphereCleanroom; that repository contains independently written math and behavioral tests.

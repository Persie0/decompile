# GCam 8.8 native gyro calibration: verified behavioral contract

Target: GCam 8.8.225.510547499.09, code 66251366. The library examined here is the ARM64 `liblightcycle.so` from the APK; its SHA-256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and GNU build ID payload identifies `fcafa080c545baeb52331faac9229b59`. No original function body belongs in the independent engine.

## Result

`EndGyroCalibration` returns a short-window angular-rate correction estimate to Java. The JNI bridge passes the integrated three-axis gyro vector and elapsed milliseconds into native code, receives a three-float output, and returns it as a Java `float[3]`. The sample-count argument supplied by Java is discarded by the JNI bridge. In the recovered native call path, the output buffer is written and returned; the estimate is not copied into the native orientation stream or written to Java's external bias array. The only persistent transition visible at End is calibration UI/active-state cleanup.

Java's external bias remains independently owned: `eyi.f20971h` is initialized to zero and `m8042b()` zeros it. The gyro listener subtracts this array before both feeding the Java attitude filter and accumulating the calibration integral. `exw.m8028a()` ignores the returned array; the render/tick completion path reads its three values for a “Bias” log line. Neither caller assigns those values to `f20971h`. The native estimate therefore is not the bias currently applied to Java's EKF stream.

## Native call and state flow

`readelf -Ws` shows exported JNI entries `Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_StartGyroCalibration` at `0xefe10` (80 bytes) and `..._EndGyroCalibration` at `0xefe60` (216 bytes). The checked disassembly is in `native-probe.txt`.

- Start receives one float (`fov`, in `s0`). Its JNI thunk obtains a native config/object and dispatches through the engine vtable. `LightCycleNative.Init` constructs the engine at `0xf214c`, installs vtable address `0x3fd248`, and stores it at the global referenced from `0x412038`. The vtable entries at `0x3fd258` and `0x3fd260` resolve to `0xf2458` and `0xf2488`, respectively. Thus Start dispatches to `0xf2458`; End dispatches to `0xf2488`.
- Start's native method calls `0xf29fc` on the embedded state at `this + 0x30`, retaining/replacing its calibration object and resetting calibration substate. It stores the float passed by the JNI API at parent offset `+0x2c` and marks the Start state at `+0x28`. Do not claim that the Java argument is the bias or the sensor filter's FOV; the exact product-level meaning of the stored field is not named in the stripped library.
- End's native method forwards the three input floats, elapsed milliseconds, and a native output pointer to `0xf2fac` on that embedded calibration object. Afterward it clears the parent flag at `+0x29` and runs calibration-state cleanup. The JNI thunk creates a Java float array of length three and copies the native output into it.
- In that JNI thunk, the original Java `sampleCount` arrives in `w3`, but is not saved before JNI array access and is overwritten with the `JNI_ABORT` release mode. The subsequent native call receives `elapsedMs` in `w2`, the three-float integral in `x1`, and the output pointer in `x3`; there is no sample-count parameter. Changing Java's count cannot affect this native call through the observed ABI.

## Equation and guards recovered from the native end routine

`0xf2fac` uses the integrated vector to form an axis-angle rotation matrix, combines it with the native calibration object's stored rotation/reference data, and writes the vector part of the resulting residual quaternion into the output buffer via helper `0xf2b44`. The matrix-to-quaternion helper `0xf2e54` emits the three quaternion vector components (the antisymmetric-matrix branch scales by `sin(theta/2) / sin(theta)`). The object fields used by that helper are read as calibration/reference inputs; the returned correction is formed in a caller-provided output buffer.

The JNI caller's elapsed duration is converted from milliseconds to seconds. The returned quaternion vector is scaled by `1000 / elapsedMs`, i.e. `1 / elapsedSeconds`: `bias_out = q_res.xyz / t_seconds`. For small residuals this approximates half the residual rotation rate; the exact quaternion-vector representation should be preserved if porting. The final native check computes `sqrt(bias_out.x² + bias_out.y² + bias_out.z²)` and returns the vector only while its magnitude is below the float constant `0x3c03126f` (`0.00800000038`); at or above that threshold, all three output components are set to zero. A preceding check also zeros output when a virtual calibration-quality/value result exceeds a near-zero constant; the precise semantic name of that getter is unavailable in the stripped binary, so port that gate only if its meaning is independently identified.

This supports a port contract of “estimate a bounded angular-rate correction from gyro-integral versus native reference-rotation discrepancy over the calibration interval; return zero when the native quality/rate guards reject it.” It does not support importing the returned value into the Java attitude filter automatically. Full numeric parity still needs device traces because the exact coordinate convention, reference-state initialization, getter gate, and full quaternion composition are not established here.

## Independent port recommendation

Keep the current Java filter's bias at zero unless the app explicitly implements its own separately validated calibration flow. If adding calibration parity, make it a separate capture-state operation: accumulate the same already-corrected gyro increments, use monotonic sensor timestamps for the integral and elapsed-realtime milliseconds for duration, call an independently authored bounded residual estimator, and expose the result as a diagnostic/optional host bias only after validating its frame and application lifecycle on device. Do not update bias from sample count (native ignores it), do not insert a bias state into the mapped 3-DOF Java EKF, and do not describe the native output as an applied stock bias.

The native update can be ported independently as public SO(3) math and a bounded estimate contract. Any implementation must be authored from this behavioral description, with its own types and tests; no recovered instruction sequence or decompiled body should be copied.

## Reproduction

1. Verify the supplied ELF hash with `sha256sum research/native/liblightcycle.so`.
2. Run `python3 research/gyro_calibration/probe_native.py research/native/liblightcycle.so` to list JNI methods and decode the Start/End bridge instructions.
3. The JNI wrapper and engine-method addresses above are ARM64 virtual addresses in this exact ELF. The vtable lookup follows native `Init`'s allocation at `0xf214c` and its store to the global at `0x412038`.
4. The Java source entries were extracted from the private GCam source ZIP at branch `research/photosphere-160-162`: `exw.java` local ZIP header offset 4,303,034 / chunk 008 offset 370,874, SHA-256 `e7b4d73063517ee48666c18b07a2b253a7d0e84e5811843231268ff17aeb9ac7`; `exp.java` offset 5,348,609 / chunk 010 offset 433,409, SHA-256 `dc9c638e66a338fcf1435806fcc134927a6d80e7b13a5447069d6b034013cf9a`. Both extracted sizes match their central-directory records (2,647 and 49,103 bytes).

## Boundaries

The library is stripped. The Java caller for the Start API and the hidden getter's semantic name are not identified in this pass. The estimator's threshold branch, integration duration scaling, JNI count omission, Java return/log path, and separation from `f20971h` are directly established; exact matrix/reference rotation composition and real-device output semantics remain open. No claims are made about undocumented sensor-hardware calibration or about other GCam versions.

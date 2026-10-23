# Original Photo Sphere native progress transform

## Recovered render callback mapping

The native integer sent to Java during `RenderNextSession` is recoverable from the exact ARM64 `research/native/liblightcycle.so`, even though the APK ZIP contains only Java sources and no native library. The call chain is:

1. JNI `Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_RenderNextSession` at raw VA `0x0eee00` materializes float32 `0.2` (`0x3e4ccccd`) and `0.95` (`0x3f733333`) in `s0` and `s1`, then calls `0x340560` with the session ID in `w0` and the base progress callback in `x1`.
2. `0x340560` stores the session ID and callback, clamps the two endpoints to `[0,1]`, and stores them in object fields `+0x0c` (lower) and `+0x10` (upper). For this render wrapper those endpoints are 0.2 and 0.95.
3. The wrapper's update method at `0x3407e4` clamps the incoming normalized render fraction `p` to `[0,1]`, computes `lower + p * (upper - lower)`, multiplies by 100, adds 0.5, and uses ARM64 `FCVTZS` to convert to signed integer. For nonnegative values this is nearest-integer rounding with half values rounded upward:

   `callbackPercent = trunc_toward_zero(100 * (0.2 + clamp(p, 0, 1) * 0.75) + 0.5)`

   Thus the render wrapper maps normalized `p=0` to 20 and `p=1` to 95, with intermediate values rounded to the nearest integer. The wrapper then forwards `(sessionId, callbackPercent)` through its callback interface. This is the stage-global to Java integer transform; it is not a stage-local 0–100 percentage.

The ARM64 instruction evidence is directly readable: `0x0eee30–0x0eee50` materializes and passes the endpoint constants; `0x340560` clamps/stores them; `0x3407e4–0x340824` clamps `p`, performs `(upper-lower)*p+lower`, scales by 100, adds 0.5, converts with `FCVTZS`, and forwards the result. The binary is stripped, so the function names are assigned by address and the callback wrapper types by their data flow/RTTI rather than debug symbols.

## Java intake and scope

The Java callback `LightCycle$LightCycleProgressCallback.onProgress(int sessionId, int percent)` passes the integer to `kbb.m13897c`. That helper caps values above 99 and creates the Java progress object; it rejects negative input. Since this render wrapper emits only 20–95 for finite normalized fractions, Java's upper clamp is not reached on this path. The observed render mapping therefore intentionally leaves a 5-point margin below 100 for terminal completion.

This resolves the `RenderNextSession` range partition noted in `research/implementation-map.md` (0.2→0.95): those constants are progress bounds. It does not establish how every lower-level native renderer computes its incoming normalized fraction `p`; the wrapper only proves the outer mapping once that fraction reaches it. It also does not establish the separate capture/setup 0.0→0.2 updater's complete source-level callback path. The source-level division of internal native stages that contributes to `p` remains unresolved.

## Relationship to the clean-room host progress model

The original callback exposes a session-global integer percentage, with render range 20–95. The current host UI reports stage-local source-pass counts and measured seam/blend work instead. Those measurements are useful progress for the clean-room renderer, but they are not numerically comparable to the original callback's session-global percent. Do not interpret an original 20–95 callback as a direct count of seam, blend, JPEG, or source-image passes without further native evidence.

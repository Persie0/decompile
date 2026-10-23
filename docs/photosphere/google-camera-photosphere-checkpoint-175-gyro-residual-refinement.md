# Native gyro calibration: follow-up findings

Target binary: ARM64 `liblightcycle.so` from GCam `8.8.225.510547499.09` (code `66251366`), SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, GNU build ID payload `fcafa080c545baeb52331faac9229b59`. All addresses below are ELF virtual addresses for this exact binary. This note records new evidence and corrects imprecise descriptions in the initial report. It does not reproduce original function bodies.

## Findings that change the initial report

1. The native output is not established as quaternion-vector or half-angle data. In particular, `f2e54` derives `c = (trace(R)-1)/2`, calls `acosf(c)`, checks `sinf(theta)` against a small epsilon, and in the nonsingular branch scales the antisymmetric matrix differences by `theta / (2 sin(theta))`. Since those differences are `2 sin(theta) * axis`, this branch yields the full rotation vector `theta * axis`. The later divide by elapsed seconds therefore corresponds to a full-angle residual rate for the small errors that can pass the final `0.008` magnitude gate; do not retain the earlier “half residual rate” statement.
2. `f2fac` is the EndGyroCalibration core. It makes the initial duration/quality decision, forms the integrated-gyro rotation matrix, composes it with matrices retained by the calibration state, invokes `f2b44`/`f2e54` for the residual vector, divides by elapsed seconds, then applies the norm gate. `f2b44` and `f2e54` are not a single “matrix-to-quaternion then scale” stage; `f2b44` calls `f2e54` twice while composing transforms.
3. The early gate compares the value from the child camera-model object's vtable slot `+0x38` with `VA 0x61b40 = 1.2217304763960306` radians (70°). The virtual method is raw `0x330e14`, `ldr s0,[x0,#8]; ret`. The child is built by raw `0x3315f8`, which copies the parent model's horizontal FOV in degrees, converts it to radians, and stores it at `+8`. Java `foc.java` passes `exd.m7977a(bob.f3975u)` to `LightCycleNative.Init`; `bni.java` assigns `bob.f3975u` from `Camera.Parameters.getHorizontalViewAngle()`, and `exd.m7977a` applies device-specific overrides/caps. Thus the getter returns the effective horizontal camera FOV in radians, not a generic quality score. `f2fac` zeros output when this FOV is greater than 70°.
4. The Java Start argument is not an unspecified FOV. `exn` calls `StartGyroCalibration(eyi.f20974k)`, whose initializer is `90.0f`. Start stores that value in the parent at `+0x2c`. During capture `f2a54` converts its scalar argument to radians using the binary64 constant at `VA 0x61ae0` (`π/180 = 0.017453292519943295`) and stores the resulting float at `+0x28c`. This proves degree-to-radian conversion and the Java value; it does not establish the product meaning of the retained angle.

## Native state and composition trace

The JNI Start thunk at `0xefe10` obtains the session model-state pointer through virtual slot `+0x88` on the active session wrapper, then dispatches to engine method `0xf2458` with that pointer and the Java float. For the active Photo Sphere wrapper, vtable `VA 0x3fd478` slot `+0x88` resolves to raw `0x1100ec`, a getter for field `this+0x10`. The returned child uses camera-model vtable `VA 0x40d540`; slot `+0x38` resolves to raw `0x330e14`, returning the float at child `+8`. Constructor `0x3315f8` takes the camera model's horizontal-FOV degree field, multiplies it by `π/180`, and initializes the returned child with that radian value. `0xf2458` separately stores the Java Start angle at parent `+0x2c` and sets the Start flag at `+0x28`; `0xf29fc` calls its Start context's virtual slot `+0x10` to store/reset its calibration helper.

During native frame processing, method `0xf24b4` prepares a pose-like matrix through `0xf27f8`. When the Start flag is set, it calls `0xf2a54` on the embedded object with the saved angle and a matrix input initialized on the stack, then changes the flag from `1` to `0x100`. The End core reads nine contiguous floats from `+0x220..+0x240` and another nine from `+0x268..+0x288`; `0xf2a54` initializes the surrounding first state region and calls `0xf3d64` on its embedded helper object. The End core multiplies the two 3×3 operands as `A * B` in **row-major** order: each output row is a dot product of an A row with a B column. This is independently confirmed by `f2e54` reading the diagonal at float indices 0, 4, and 8. It extracts a 3-vector from `A*B`, combines it with retained angle `+0x28c` to build an intermediate rotation matrix `Q`, and multiplies `Q` by the gyro-integral matrix `D`. The final residual is extracted from `Q * D`. This establishes the outer matrix product order. It does not identify whether `A` or `B` is a named camera/world transform or the product-level role of the retained angle.

End method `0xf2488` calls `0xf2fac` on the same embedded object, clears parent flag `+0x29`, and cleans the embedded state. In `0xf2fac`, arguments are `(calibrationState, integratedGyro[3], elapsedMilliseconds, output[3])`. The JNI thunk omits Java's `sampleCount`, as documented in `findings.md`.

At `0xf2fac`:

- The first operation obtains a float from `*([this + 8] vtable + 0x38)`, converts it to double, and compares it with the double at `0x61b40`. If it is greater than `1.2217304763960306` (70° in radians), all three output floats are zeroed and composition is skipped.
- Otherwise it builds `D = Exp(g)` from the integrated gyro vector `g` using a standard axis-angle/Rodrigues rotation matrix. It calculates `M=A*B` from the two stored row-major matrices at `+0x220..+0x240` and `+0x268..+0x288`.
- `f2b44` calls `f2e54` on `M`, obtaining `w=Log(M)`. It rotates this vector by `Rz(-alpha)`, with `alpha` equal to stored `+0x28c`, and constructs `Q=Exp(Rz(-alpha)w)`. It multiplies `Q*D`, calls `f2e54` on that final matrix, and writes the three-component residual to the output. Thus the ordinary nonsingular SO(3) path can be written `r = Log((Rz(-alpha) Exp(Log(A B)) Rz(alpha)) Exp(g))`, followed by `r / elapsedSeconds`. This conjugation form follows from rotation-equivariance of Log/Exp; the literal implementation is vector Log, Z-frame rotation, Exp, then matrix product. `f2e54` special branches near π should be preserved if exact edge behavior is required.
- `f2fac` scales that residual by `1000 / elapsedMilliseconds`, equivalently division by elapsed seconds. It then computes the output vector norm and zeros all three components when the norm is greater than or equal to float `0x3c03126f` (`0.00800000038`).

### What remains unresolved in the native math

The getter is resolved as the effective horizontal camera FOV in radians; the strict `>70°` comparison is a wide-lens guard. The product-level names/frames of `A` and `B` remain unresolved. The Start angle's mathematical use is recovered: it rotates `Log(A B)` by `Rz(-alpha)` before exponentiating. The native function bodies establish this calculation directly.

## Java result ownership: archive-wide check

The full source archive was traversed, not only the previously inspected Java files. `LightCycleNative.EndGyroCalibration` appears in its declaration and exactly two callers:

- `exw.m8028a` calls End and discards the returned `float[]`.
- `exp` stores the returned array in a local, reads its three floats, and formats them into the `"Bias : x, y, z"` log message.

The mutable Java bias array `eyi.f20971h` is declared as `{0,0,0}` and `eyi.m8042b()` fills it with zeros. An archive-wide search for the field reference finds only those declarations/reset plus `dvd`'s three subtractions from gyro `SensorEvent.values[0..2]`. No code stores the End return into that field, and no other Java code references it through a second name. The same `dvd` listener subtracts `f20971h` before its filter/integral work. `eyi.m8045e()` returns a clone of the accumulated integral `f20970g` and resets that integral and sample count. Thus the native End estimate has no discovered write path into the Java bias used by the sensor listener or the independent filter.

The exhaustive result is scoped to this exact APK/source archive and those Java field/call sites. It does not establish that no undocumented native side effect or alternate GCam version exists.

## Independent-port implications

- Keep the independent app's applied gyro bias separately owned and zero unless it deliberately implements and validates its own calibration lifecycle. Stock Java does not apply the returned native estimate.
- If exposing an independent estimate, document the native Start value as 90 degrees in this APK and implement the operation from public matrix/SO(3) mathematics, not recovered machine code. The verified composition is `D=Exp(g)`, `w=Log(A B)`, `Q=Exp(Rz(-alpha)w)`, then `r=Log(Q D)`, with `r` divided by elapsed seconds and zeroed if its norm is at least `0.00800000038`.
- Do not encode an unsupported quaternion-vector or half-rate interpretation. The verified nonsingular conversion produces a full-angle rotation vector; the time scale is seconds, and accepted output norm is strictly below `0.00800000038`.
- If porting the wide-lens guard, use the app's independently obtained effective horizontal camera FOV in radians and reject values strictly above 70°; do not substitute a tracker score or the Start angle.
- Preserve the known row-major transform order and angle use, while leaving the named meaning of the two matrices as an explicit research gap. Do not invent names for state matrices based only on their offsets.

## Reproduction snippets

The original ELF can be rechecked with `sha256sum research/native/liblightcycle.so`. Existing ARM64 disassembly captures are in `research/live_tracker/calibration-bridge.txt`, `research/live_tracker/native-calibration-core.txt`, and `research/live_tracker/frameprocessor-detail.txt`; the follow-up register-level dump can be regenerated from the ELF with Capstone. The relevant call sites are `0xefe38` (Start context getter), `0xf2458` (Start), `0xf24b4` (frame/update path), `0xf2a54` (retained calibration matrices), `0xf2488` (End receiver), `0xf2fac` (End core), `0xf2b44` (composition/residual), and `0xf2e54` (matrix-to-vector conversion). The double constants decode directly from `.rodata`: `0x61b40 = 1.2217304763960306 = 70°`, `0x61ae0 = 0.017453292519943295 = π/180`.


## Checkpoint 178 refinement of A and B

The next trace resolves the retained input distinction left open above: Start helper 0xf2a54 initializes A to identity, while B is the ongoing visual solver output through 0xf40f0 and 0xf4010/0xf2af8. Successful output writes B; early failures leave it unchanged, although the caller still rolls the retained B state at +0x244..+0x264. A is not a frame-derived transform. The residual-rate equation and the finding that Java does not apply the returned bias are unchanged. See [checkpoint 178](google-camera-photosphere-checkpoint-178-continuation-audit.md) for the retained phase-two findings and validation provenance.

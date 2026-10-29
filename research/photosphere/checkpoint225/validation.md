# Checkpoint 225 — Android instrumentation repair verification

Public Playground [full Android run #40812700397](https://github.com/Persie0/Playground/actions/runs/40812700397) validated exact app source `a1640d01e3b18442d5147bd106ee7647f5b3b6f8` (app PR [#73](https://github.com/Persie0/PhotosphereCleanroom/pull/73), merged as `9f6b5b40077a5c8c86c51e575bed03d737c879c4`).

**Passed:** Android release JNI build for `arm64-v8a` and `x86_64`; JVM regressions; Android lint; debug APK and test APK builds; native ELF 16 KiB alignment for both ABIs; **35 of 35 API35 emulator instrumentation tests (0 failed, 0 skipped)**.

The full emulator record is privately retained at `PhotosphereCleanroom` branch `ci/capture225-40812700397`, file `docs/validation/runs/40812700397/capture225-emulator.txt`. It reports `Finished 35 tests` and `BUILD SUCCESSFUL in 56s`. The same run stores native, JVM, APK and lint diagnostics.

The previous checkpoint223 [Android run #40810886636](https://github.com/Persie0/Playground/actions/runs/40810886636) compiled correctly but failed two of 35 instrumentation tests. Their assertions were corrected without runtime behavior changes:

1. A capture coverage regression required a legacy raw-axis layout to leave spherical holes, even though the actual sampled coverage was `uncovered=0, uncoveredWithMargin=0`. The new assertion requires no holes and permits equal edge margins.
2. Native guidance-ring expected pixels were projected with camera sensor orientation `90` rather than the actual renderer input `displayRotation=0`. The assertion now uses `CameraCapture.Info.displayRotation`.

Research PR [#36](https://github.com/Persie0/decompile/pull/36), merged as `99128fbcbade9cdf8cde6097845cb4c232a5ca18`, retains the diagnosis.

All CI ran in the **public Playground** repository; no private GitHub Actions were run. This validates the clean-room Android test/application on an emulator. It does **not** establish physical-device output parity against original Google Camera.

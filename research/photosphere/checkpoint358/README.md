# Checkpoint 358 — Original native camera clone → provider append → solver child in one VM

Google Camera **8.8.225.510547499.09** original ARM64 `liblightcycle.so`:
SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Public Playground single-VM original-native validation #42496649330](https://github.com/Persie0/Playground/actions/runs/42496649330) **PASSED**:
26 exact original ARM64 opcode pins, 5 original ELF `R_AARCH64_RELATIVE` vtable relocations, **3 cameras / 5 solver pairs**.

## Why this closes an actual gap

Checkpoint 357 executed the genuine original solver calls to provider `0x3448d0`, selected `LinearCamera` child center `0x330ebc`, and focal `0x330eb4`, but the child memory and pointer vectors were synthetic.

Checkpoint 358 builds those child objects using **source-original native camera constructor/clone instructions**, appends them via **source-original provider+0x60**, and then has the **original solver** resolve those *same runtime objects* via the real provider getter and both real child getter implementations, in **one persistent Unicorn ARM64 VM**. The native output pairs exactly match the fields from the child records constructed and appended in that same VM. No child pointer, child camera struct, focal value, center value, or child vptr is injected into the provider vector.

### Executed native chain

1. `0x331344`: actual original `LinearCamera` initializer (internally reaching `0x331118` and `0x331954`), on allocated test memory for fresh 1600×1200 camera with supplied FOV.
2. `0x3315f8`: native manager/initial clone method, invoked directly. The original manager caller `0x10f140` is **not** executed here.
3. `0x10f39c..0x10f3a8`: original factory virtual `+0x10` caller, dispatching into real `0x3315f8`, storing the returned pointer as X22. This verifies factory source vtable dispatch.
4. `0x11d5b4..0x11d5cc`: original AddImage virtual `+0x10` caller, dispatching into real `0x3315f8`, returning working clone X28.
5. `0x11d794..0x11d7a8`: original AddImage calls estimator+0x70 real provider+0x60 `0x3450dc`. The provider calls **real clone** `0x3315f8` at `0x345108`; the source-native provider appends the resulting child pointer to provider+0x28 and original 36-byte metadata to provider+0x10; it returns normally via `0x34532c`.
6. `0x128b3c..0x128b90`: original source solver caller executes provider `0x3448d0` with first image index (X23), calls the **actual appended child** `+0x30→0x330ebc` and `+0x28→0x330eb4`, and takes the original status5 branch to stop at `0x128d84`.

There are four actual native `LinearCamera` clone method executions per capture (manager-direct, factory virtual, AddImage virtual, provider virtual). Each distinct child pointer is native allocated by the clone method, not provided by the test.

### Test cases

3 supplied FOVs (62.0°, 74.5°, 91.0°) at fresh tracking size 1600×1200.
5 solver pair index choices: (0,1), (1,2), (2,0), (0,2), (2,1). Across all five, the original getter picks the first-index provider child and returns its center/focal bits. The original pair record, child camera record, child-pointer array and 36-byte metadata rows remain unchanged during the solver stage.

## Critical limitations

This is a **single stateful ARM64 VM with multiple bounded original-native call windows**, not one uninterrupted execution of the entire original session/estimator/solver. The following remain test harness seams:

- Inputs: synthetic fresh FOV and camera 1600×1200 dimensions; original Init JNI/builder manager entry is not executed as a whole.
- Estimator and provider C++ object headers are synthetic test-owned objects with real proven vptrs. The original full estimator constructor `0x11c86c`, provider factory `0x343d24` and constructor `0x343e74` are not executed in this VM.
- Provider child pointer / 36-byte metadata vectors are preallocated test memory. The actual original successful **append** is executed, not C++ allocation/growth paths or original factory configuration.
- `configuration.vptr+0x20` image count is a **test-only callback**, since its complete source production remains unverified.
- The original imported `tanf` is replaced by Python `math.tan` rounded to f32 as in checkpoint218; this is not an Android Bionic libm measurement.
- The solver's **eligible status5 pair records and 32-byte-stride sample table are test supplied**; the original matcher/RANSAC/refit and full solver are not executed in this probe.
- No source-original nonempty residual vector construction, Ceres, status5→0, correction-path camera, restored session, actual pixels, seam, or physical device parity is established.
- The registered Rust production stitcher has not been changed to consume these model values. Do **not** infer support for corrected/imported or arbitrary camera vtables from fresh null-correction `LinearCamera` test results.

## Reproduce

```bash
python research/photosphere/checkpoint358/native_original_camera_provider_solver_join.py \
    research/native/liblightcycle.so \
    --output /tmp/checkpoint358-native.json
```

Use the exact pinned ELF, not a different Google Camera build. All GitHub Actions run **only in public** `Persie0/Playground` with read-only exact SHA private checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The proprietary APK/ELF remains ephemeral and is **never committed or uploaded**. Artifacts contain only synthetic test inputs, original instruction addresses, derived original camera words and results.

## Next checkpoints

1. Independently compare original one-VM source camera/child records and five solver outputs to the Rust typed provider append/getter + fresh null-correction camera field reader.
2. Replace the synthetic eligible status5 pair / image sample table with source-produced original graph/matcher pair data **in the same memory** as the real camera/provider children.
3. Execute real nonempty `+0x50` 28-byte / `+0x68` 36-byte residual branches, Ceres registration, and verify status changes. Then device-level panorama pixel/seam equality.

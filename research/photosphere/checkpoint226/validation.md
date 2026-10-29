# Checkpoint 226 — native live camera handoff test record

## Original ARM64 execution (passed)

Public [Playground run 40872896706](https://github.com/Persie0/Playground/actions/runs/40872896706)
executed the original GCam `liblightcycle.so` camera methods using
Unicorn 2.1.4 with the preexisting checkpoint218 VM.

- Original APK SHA-256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
- Original ARM64 library SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Six synthetic decoded image sizes; five conditional 1600-pixel estimator-width resizes and one unchanged-width path.
- 59 native camera states × 9 words = **531 retained native camera words**.
- 59 native projection checks and 59 native inverse-projection checks.
- 42 recorded native-instruction tangent call arguments / injected return words.
- Inputs, operations, camera words and point results are stored in
  `native_live_camera_lineage.json` in decompile checkpoint226 and
  `tests/fixtures/native_live_camera_lineage.json` in PhotosphereCleanroom.
- Original probe path:
  `research/photosphere/checkpoint226/native_live_camera_lineage_probe.py`.

The original constructor, clone, resize and projection routines execute.
The full original AddImage/finalizer entries, later camera-correction pointers
and a physical handset session do not execute.

## Rust parity status

App PR [#74](https://github.com/Persie0/PhotosphereCleanroom/pull/74)
adds an **explicit opt-in only** fresh-null-correction camera lineage helper
and a Rust regression comparing all 531 native camera words and
point outputs. Public [focused Rust oracle run 40873359698](https://github.com/Persie0/Playground/actions/runs/40873359698)
**passed** (one targeted fixture test, zero failures), testing source
`1ab1bbe664942dcdd2ac61881daa04202b82479a`.
The [full pinned Rust run 40874364851](https://github.com/Persie0/Playground/actions/runs/40874364851)
then passed **412 tests, 0 failures, 1 ignored** under Rust 1.99.1,
using exact app PR head
`ceb6ecf94b0928e929e82614f8b782ce2f3f59f5`.
App [PR #74](https://github.com/Persie0/PhotosphereCleanroom/pull/74)
was squash-merged as `0d48cb454a93fb3d45bdb430c354440b7904bc23`.
All testing ran through the **public Playground** repository; no private
GitHub Actions credits were consumed.

Research PR [#37](https://github.com/Persie0/decompile/pull/37)
merged as `f616b80beae39dbcff8347084121454dc8a2e4b1`.

## Not proved

Actual original source FOV/provenance in every session, a non-null correction
callback, Android Bionic `tanf`, the complete native AddImage/Finalizer,
registration/mapper selection or original-device pixel equality.

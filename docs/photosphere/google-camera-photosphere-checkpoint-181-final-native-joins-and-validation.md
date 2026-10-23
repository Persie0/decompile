# Checkpoint181: final native joins and verified0.6 Android release

## Verified result

App/native code9a6c86e1a7ddda9217ce7470b2b4ce6c86121cb8 passed [public Playground39660263086](https://github.com/Persie0/Playground/actions/runs/39660263086):265 default /259 portable /265 JNI-host Rust checks,47 JVM and23 Android tests, lint, both release Android ABIs and16KB alignment. The actual Camera1 UI captured two photos, recovered after force-stop, undid/recaptured, reused its native session, showed measured blending notification progress and published a6284×6331 cropped GPano4:2:0 JPEG with unchanged source hashes. Public artifacts:0. The new half-fade bitmap test passed; capture screenshot blob1f13145f06f67276cdebd3c60538e146cb0ee8f4 was hash-checked and visually inspected (corner badge and separate left-edge cue clear).

[Verified Android0.6 APK](https://github.com/Persie0/PhotosphereCleanroom/releases/download/capture-start-pose-9a6c86e1a7dd/PhotoSphere-preview.apk):8,108,020 bytes; SHA-256feea20b553c4ac9314526b247b425c2b1a597402750e4d9480d9a5d695ab10f1. The private draft fixture and published preview have the same asset digest. Evidence commitff66cfff8b5a805de9e0c65388cafae6f1a3116e has sole parent9a6c86e1 and modifies validation outputs only. Current implementation head89c91583a6392afa7bf52f9ac1a32f2a7eea842f adds documentation only; all9 changed app/native blobs still match the tested source. Both feature branches retain that head; main remains unmerged.

The new production changes are mask-neighborhood reuse and12°/22° normal-dot fade; the RGB-to-Y/Cb/Cr helper remains isolated. [Exact host performance evidence](../../research/photosphere/checkpoint180/render-performance.md) preserves both the noisy wall-only sample and CPU-timed ABBA follow-up:28.7% less mean process CPU,26.1% less mean process elapsed time on the same synthetic fixture, matching40 decoded digests over the two controlled runs. These are not phone or original-stock timing/pixel claims.

## Further parallel Luna research during the build

| Track | Evidence and corrections | Boundary |
|---|---|---|
| [FOV ABI](../../research/photosphere/checkpoint181/fov-abi.md) | Reset scalar is BSS-stored and retained in caller s8, not an ordinary s0–s7/stack parameter at builder call; Init/reset share owner singleton | Callee-saved register is not an ABI argument; no inferred semantic consumption or unused-value conclusion |
| [JPEG camera](../../research/photosphere/checkpoint181/jpeg-camera-identity.md) | Actual stored vptr40d540; clone+10, focal+28, FOV+38 agree with175; +68/+70 resize retains FOV | Actual dynamically returned JPEG model and FOV producer still unjoined; draft slot miscount corrected before publication |
| [Active projection](../../research/photosphere/checkpoint181/projection-owner.md) | Constructor/global getter stores/fields traced separately from reset ID | Reset0→active projection callback ownership remains conditional; no blanket collapse-mode assertion |
| [Chroma resize](../../research/photosphere/checkpoint181/chroma-downsample.md) | Corrects180:11fc18 is identity/upscale, full descriptor fixture51 cases; actual downsize39e91c is one-channel gamma-LUT path | Bilinear scalar random cases have at most1-byte difference due float sequencing; exact native outputs are oracle, not a bit-exact scalar/whole-downsize claim |
| [Color pyramid](../../research/photosphere/checkpoint181/color-pyramid-builder.md) | Corrects32a6a4 as mask stage; traces converter plane wrappers into3297ec and shared3a4740 reduction;146 direct base-residual cases | Whole builder/extents and higher signed16 residual phases remain unexecuted |
| [Flow sampler](../../research/photosphere/checkpoint181/flow-sampler.md) | Compaction/residual/source-handle trace; attemptedffab0 stops at actual accessor virtual call | Expected descriptor boundary is preserved as a negative fixture, not numeric optimizer parity |

The base color residual is now directly explained: Q7 predictor `((2*(a*0x7333+b*0x0ccd)+0x8000)>>16)`, then `(+127)>>7` to predicted byte, followed by raw byte minus predictor clamped to[-127,127]. The resulting signed residual is what the merge sign-extends; no guessed Cb/Cr-128 step is warranted there. Root review corrected an initial0x4000 bias that six nondiscriminating fixtures had missed;12 targeted cases plus128 seeded cases make146. Root also removed a false doubling from the separate higher-level static description (weighted sum+0x4000, thenLSR15 before subtraction/narrowing).

## Preserved record and remaining work

[Probe README](../../tools/photosphere/checkpoint181/README.md), script hashes, root-run outputs and probe-verification.json retain every positive/negative result and the draft corrections. All original execution is pinned to the4,286,776-byte ELF SHA-256878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. Earlier reports are retained and marked superseded where181 resolves/corrects them.

Remaining original parity work includes the complete forward/higher-level color pyramid, exact single-channel downsizer sequencing, mask/collapse whole-descriptor integration, active camera ownership/source intrinsics, native flow point selection/iteration lifecycle, other capture graphs and original-device sensor/pixel/UI/timing fixtures. The verified Android app and isolated kernels do not establish full1:1 parity.

## Supersession from checkpoints182–183

The JPEG camera construction discussed here belongs to `CalibrateFieldOfViewDeg`; it does not identify the normal capture source camera. A static Reset→FinishCapture object/mode join is now recovered, while ordinary per-JPEG source ownership remains separate. The calibration-result preference has one writer and no reader in the complete Java archive. [Checkpoint182–183](google-camera-photosphere-checkpoint-182-183-capture-quality.md) preserves these corrections, later numerical evidence, reset-recovered182 observations, app fixes and fresh validation status. This checkpoint's verified0.6 APK and hashes remain historical0.6 evidence.

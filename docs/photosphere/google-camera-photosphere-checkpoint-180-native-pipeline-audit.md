# Checkpoint180: parallel native pipeline and independent ports

Target: Google Camera 8.8.225.510547499.09 (code66251366), original APK SHA-2569ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47. Complete ARM64 ELF4,286,776 bytes, SHA-256878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. Full11855-file Java ZIP12,693,580 bytes, SHA-256e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65.

This continuation used six parallel Luna investigation slots, followed by separate port/review workers and bounded follow-ups. Every report, negative result, correction and reproduction script is retained below. Original binaries and recovered bodies remain in private research; independently authored mathematical/behavioral contracts are implemented in PhotosphereCleanroom.

## New evidence and implementation status

| Track | New evidence | Status / remaining boundary |
|---|---|---|
| [Source planes](../../research/photosphere/checkpoint180/source-planes.md) | Direct original Q22 RGB-to-Y/Cb/Cr conversion:549 pixels; independent Rust/native1024 pixels plus half-ties | Crate-private checked-stride conversion ported; chroma resizing and full signed-color pyramid still open |
| [Plane merge](../../research/photosphere/checkpoint180/source-plane-centering.md) |6 byte/5 signed16 direct cases: level0 sentinel0x80, sign-extended source byte, clamp±127; higher sentinel−32768 is not generally cleared | Converter-to-merge source pointer join unproven; do not invent subtract128 |
| [Forward kernels](../../research/photosphere/checkpoint180/forward-pyramid.md) |48 five-tap rows,28 vertical edge pairs; separate48 native mask sampling rows | Feature/image pyramid and mask sampling are distinct from blend color construction |
| [Mask/collapse](../../research/photosphere/checkpoint180/mask-dispatch.md) | Factory/actual virtual dispatch and dynamic camera mode getter; concrete projection flags return1 for IDs0/1/2/5 and0 for3/4 | Reset-to-active-projection ownership join remains conditional; no full-render stock equality claim |
| [Capture modes](../../research/photosphere/checkpoint180/capture-modes.md) | Native count blocks directly show round-up for horizontal ring and vertical axis; float32 boundary fixtures | Supersedes earlier floor inference for the traced branch; full graphs/modes3–5 target arrays remain open |
| [Pose ancestry](../../research/photosphere/checkpoint180/final-pose-join.md) | Same AddImage36-byte pose appended to both estimator rosettes and copied into preview rosette | Optimizer mutation and final render-pair identity remain unresolved |
| [FOV host](../../research/photosphere/checkpoint180/legacy-fov-host-proof.md) / [source camera](../../research/photosphere/checkpoint180/source-camera-join.md) | Legacy Java selection/reset scalar traced; Init makes a separate1600×1200 camera; JPEG dimensions reach an indirect per-image model | Actual per-JPEG HFOV producer unjoined; no automatic source-FOV table substitution made |
| [Flow objective](../../research/photosphere/checkpoint180/flow-objective.md) | Direct original fdcc0 row with nonzero residual matches existing Rust algebra within float32 rounding | Frozen source coefficients versus warped target gradients and candidate SSE policy still differ; no unsupported solver port |
| [Target visibility](../../research/photosphere/checkpoint180/target-visual-guidance.md) | Original exp Java explicitly normalizes forward-angle and applies12°/22° linear fade | Normal-dot fade ported; full selected animation, auxiliary pulse and stock GL UI remain separate |
| [Mask reuse](../../research/photosphere/checkpoint180/render-mask-cache-plan.md) | Exact direct-weight comparisons; full-render digests unchanged; independent review | Source-independent per-pixel level cache ported; total timing evidence is kept separate from query microbenchmarks |

## Source and verification

Independent Android0.6 source: `9a6c86e1a7ddda9217ce7470b2b4ce6c86121cb8`;14 uploaded blobs matched the local Git blob hashes. Both feature branches point to it. Local fresh nonincremental all-target default265 checks and47 JVM tests pass. New mask API and dot-fade tests were observed missing-API RED then GREEN. The color implementation was temporarily removed to observe its recorded RED before restoration; the notes preserve that sequence rather than calling it a strictly test-first implementation.

[Public Playground validation39660263086](https://github.com/Persie0/Playground/actions/runs/39660263086) completed successfully from the exact source:265/259/265 Rust,47 JVM and23 Android checks, both release JNI ABIs,16KB alignment, lint and packaged camera/recovery/undo/progress/gallery flow. Checkpoint181 records the verified APK, checksum, screenshot review and final evidence ancestry.

[Cache review](../../research/photosphere/checkpoint180/mask-cache-review.md), [color review](../../research/photosphere/checkpoint180/color-review.md), and [integration review](../../research/photosphere/checkpoint180/final-integration-review.md) found no implementation blocker. Root corrected the new bitmap test to sample the opaque white ring at16dp, instead of expecting the faded13° selected dot center to be opaque.

## Reproduction and corrections

See [probe README](../../tools/photosphere/checkpoint180/README.md), script manifest and `probe-verification.json`. Each native execution is hash-pinned. The full fixture was reconstructed with per-part hashes; a large `fetch_file` response produced an incomplete intermediate ELF, which all investigators rejected. Fetching full blobs corrected it; no result was accepted from the4,101,952-byte intermediate. Restored source code was likewise checked against all120 implementation blobs before editing. The first incremental local Rust link failed with hidden nalgebra symbols; a fresh nonincremental target passed without a source change.

Initial full-render timings overlapped builds and are retained as exploratory samples. The subsequent ABBA20-render wall-clock comparison preserved decoded digests but was noisy (before median7786.5ms, after8037.2ms). It does not support a whole-app speed claim. The separate CPU-time ABBA follow-up measured28.7% less mean process CPU (92.436→65.867s) and26.1% less mean process wall time on the same synthetic fixture, with matching20 decoded digests. [Exact performance record](../../research/photosphere/checkpoint180/render-performance.md) retains every sample, binary hash and scope; this is not a phone/universal speed guarantee. Existing guidance-cache measurements from179 remain valid for that separate handler; do not combine them with stitch timing.

Complete original-device pixel/sensor/timing/UI parity remains open. The remaining signed color-pyramid/source-camera/solver joins above are evidence gaps, not permission to fill them with guesses.

## Supersession from checkpoints182–183

The JPEG55°/65°/45° camera sweep is now joined to exported `CalibrateFieldOfViewDeg`, not ordinary capture. Do not use those calibration trials as ordinary Android defaults or per-source intrinsics. The ordinary Java Reset scalar and separate Init FOV are traced in [checkpoint182–183](google-camera-photosphere-checkpoint-182-183-capture-quality.md); the calibration preference is written but has no reader in this Java archive. The later checkpoint also records static Reset→FinishCapture owner/mode identity, fresh inverse-color oracles, recovered downsizer/flow results and user-visible capture fixes. Historical raw observations above are preserved with these narrower boundaries.

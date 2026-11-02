# Checkpoint 266 — native sampled-pair gate and first RANSAC support score

## Objective

Extend the same original GCam ARM64 8.8.225 two-image `AlignmentEstimator::AddImage` experiment from checkpoints 263–265, without introducing host replacements for any scoring arithmetic.

- 128×96 synthetic shifted-image pair yields **25 original descriptor matches** and 25 original projected world-ray pairs. The 96×72 five-match case remains below the original minimum seven.
- Original `0x30f860` RANSAC samples indices **[0,24]** with explicitly injected test-only `rand()` returns; Bionic RNG state is **not** reproduced.
- Original `0x31082c` SVD and `V * Uᵀ` candidate at `0x3100c4` were independently validated in checkpoints 264–265.
- **New:** execute native two-sampled-pair SIMD residual predicate to the original `tbz w8,#0` instruction at `0x3101c4`. Record native mask and the actual branch decision. If accepted, allow the original 25-ray scoring loop to complete at **`0x31039c`**, recording its true inlier count and 25-byte inlier mask.
- Stop at **`0x3103d8`** after first-trial best-model update, before the next-trial branch/random draw. This does **not** establish whole-RANSAC winner or refit parity.

## Original ARM64 evidence

The candidate-to-score instruction bytes and branch destinations were retrieved from the pinned original ELF in the [public Playground checkpoint266 disassembly](https://github.com/Persie0/Playground/actions/runs/41379176033).

The relevant instructions are:
```text
0x3101b0 fcmgt v17.2s, v17.2s, v18.2s
0x3101c0 fmov w8, s17
0x3101c4 tbz w8, #0, #0x3101dc
0x3101c8 ... // rejected sample
0x3101d8 b #0x3103d8
0x31023c ... // four-lane support
0x3102b0 fcmgt v18.4s, v18.4s, v19.4s
0x3102c4 st1 {v19.s}[0], [x9], #4
0x31030c ... // scalar support tail
0x310394 strb w14, [x9], #1
0x31039c cmp w20, w28 // current count vs previous best
0x3103b4 ... // save winning candidate rotation
0x3103d8 add w21, w21, #1 // first trial ends
0x310414 b.lt #0x30fd54 // next sample, NOT executed
```

The output records the unmodified register counts, native boolean mask bytes, model stored by the original candidate selection, and whether the first sample passed the native two-pair predicate. Assertions are scoped to real reached branches.

## Reproduction

Run exclusively in public `Persie0/Playground`, with a SHA-pinned checkout of the research branch. The original release APK and extracted `liblightcycle.so` must match these SHA256 fingerprints:

- APK: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
- ELF: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

```sh
python3 -m pip install -r research/photosphere/checkpoint218/requirements.txt
python3 research/photosphere/checkpoint266/native_original_first_score.py > checkpoint266-original.log 2> checkpoint266-original.stderr
python3 research/photosphere/checkpoint266/validate_original_first_score.py checkpoint266-original.log
```

## Limits

The probe does **not** perform all RANSAC trials, native final inlier selection/refit, calibration, distortion correction, seam provenance, whole-app integration, or device-level pixels. Synthetic image and pose setup, host libm/mutex hooks, and explicitly injected RNG results remain controlled inputs.

## Actual validated ARM64 result

[Public Playground native run #41379509032](https://github.com/Persie0/Playground/actions/runs/41379509032)
**passed** the APK/ELF SHA256 checks, both native AddImage scenarios, original
SVD/candidate, original two-sampled-pair residual gate, and native 25-ray
support count/mask validation.

The first controlled pair `[0,24]` **passed** original gate
`0x3101c4` (native reduced W8 = 0). At `0x31039c`, native W20 was **25**
and native previous-best W28 was **0**. The original full support mask is
**25 consecutive 0x01 bytes**. The best count became **25** and the
original output rotation was copied unchanged from the checkpoint265
candidate. The trial ended at `0x3103d8` without a third RNG call and
without refit.

The retained
`native-first-support-original-rays-compact.json` preserves:
- full original source and target 25×XYZ binary32 ray buffers (600 bytes),
  independently verified against checkpoint260 native SHA256 values;
- accepted original candidate matrix float32 bits;
- native gate decision, native 25-byte mask and support count;
- original run provenance and explicit limits.

This proves **first-trial** native scoring on the controlled fixture, not
complete RANSAC winner/refit parity. The corresponding production Rust
comparison is in a separate regression and must pass before claiming port
score parity.


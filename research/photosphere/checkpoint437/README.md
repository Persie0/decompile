# Photo Sphere checkpoint437 — original live postgraph frontier

## Target

Continue **checkpoint436's original four-image, six-pair estimator in the same Unicorn VM** after the native `0x11e930 → 0x3172a4` graph returns at `0x11e934`. This experiment opts into the unmodified finalizer fragment `0x11e934..0x11e954` and observes its original call `0x11e950 → 0x11ccfc`.

The source-owned `estimator+0xf8` vector contains six native 128-byte matcher records with endpoints `0–1, 0–2, 1–2, 0–3, 1–3, 2–3` and native postgraph statuses `[0,0,0,0,2,0]`. The native graph has already produced four 24-byte vertex elements and two 12-byte elements in each triangle vector.

## Fail-closed execution

`live_fourth_original_postgraph.py` runs **after** the checkpoint436 source graph on precisely the same estimator. It records the original call path and the original `0x11cf10` status loads, `0x11cf14` status branches, `0x11cfa8` nested weight writes and any writes inside the 128-byte pair-vector backing allocation.

The new checkpoint does not change the original pair status words, does not override model callbacks, and does not pretend to implement original imported math. It halts at `0x3fbcb0` (unimplemented postgraph imported f64 math) or any forbidden Ceres/solver boundary, and records a native execution error rather than guessing a result. The harness's *pre-existing* feature, provider, synchronization, and libm test shims remain in scope.

This is still a **controlled call-boundary join**, not continuous `SessionImpl::Flush`: upstream virtual-result `W0=1` was test-supplied at checkpoint436. Even if the postgraph fragment returns at `0x11e954`, it cannot establish original device camera calibration, full Ceres numerics, complete finalization, Android process-global Bionic PRNG or stitched pixel equivalence.

## Run instructions and results

Opt in via:

```sh
PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_POSTGRAPH437=1 \
  python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py
```

Use only public `Persie0/Playground` for Actions validation, SHA-pin a **read-only** checkout of this private repository using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Validate original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`; remove those proprietary files before uploading logs. The workflow records original source diagnostics and differentiates an **executed but bounded** postgraph frontier from a completed original helper.

No production Rust behavior changes in this checkpoint.

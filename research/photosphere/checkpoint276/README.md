# Checkpoint 276 — replay original estimator tree-sentinel initialization; execute native postlink tree

## What broke in checkpoint 275

The first original GCam 8.8.225 ARM64 postlink run [#41457642970](https://github.com/Persie0/Playground/actions/runs/41457642970) faulted at `0x11dc88` because the **synthetic estimator test object** did not have a valid tree owner. A bounded rerun [#41458810028](https://github.com/Persie0/Playground/actions/runs/41458810028) stopped at `0x11dc84`, retained original bidirectional image graph pointers and showed an unmapped tree-head pointer `0x10102464c457f`. This does **not** demonstrate a production GCam crash.

## Original code, not invented pointers

The exact unchanged original APK/ELF instruction [public Playground disassembly #41459937677](https://github.com/Persie0/Playground/actions/runs/41459937677) establishes the **constructor writes** for the inline sentinel of a properly initialized native `AlignmentEstimator` (constructor `0x11c86c`):

```text
0x11c90c mov x9, x19
0x11c918 stp xzr, xzr, [x19, #0x1a8]
0x11c91c str xzr, [x9, #0xe8]!     ; *(estimator+e8) = 0; x9 = estimator+e8
0x11c920 stp xzr, x9, [x19, #0xd8] ; *(estimator+d8) = 0; *(estimator+e0) = estimator+e8
0x11c960 str xzr, [x19, #0xf0]     ; tree counter = 0
```

This checkpoint replays **only those exact relevant source-backed field writes** on the already synthetic estimator *before* either AddImage call, keeping its existing native processor, rosette, image, camera and original config owner setup. It is **not** a complete replay of `0x11c86c`; all other synthesized fields remain bounded and must not be mistaken for a fully authentic session.

## Native experiment

Execute exactly the same two genuine original ARM64 AddImage inputs with 25 original feature descriptors/world-ray correspondences, original 550-trial RANSAC with fully declared test-only `rand()=[0,24]×550`, native full-inlier refit SVD and rotation, original matcher W0=1, and two reciprocal original `0x122dbc` graph link calls. Verify at original `0x11dc84` that the tree-head pointer is now **the inline `estimator+0xe8` sentinel with eight zero bytes**, and allow original `0x11dc84` and `0x11dc88` to execute normally.

Trace the original postlink tree-search/allocation path and stop at actual `0x11dccc` or `0x11dd00` *before subsequent full AddImage graph/bitset stages*. Retain original node IDs, reverse owner pointers, estimator tree counter and uninitialized component-cache descriptor.

Run **only** via public `Persie0/Playground` Actions, pin the research source SHA and original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` / liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

```sh
python3 research/photosphere/checkpoint276/native_original_ctor_tree_sentinel_and_postlink.py > checkpoint276-original.log 2> checkpoint276-original.stderr
python3 research/photosphere/checkpoint276/validate_original_ctor_tree_sentinel_postlink.py checkpoint276-original.log
```

**Not established:** authentic Android Bionic RNG, complete original estimator constructor state, full AddImage/graph component processing, device camera correction, seams or physical-device pixels.

## First native execution and revised diagnostic

The first original source-backed replay [public Playground run #41460504776](https://github.com/Persie0/Playground/actions/runs/41460504776) **failed at a probe assertion at `0x11dc84`**: `[x20+e0]` no longer equaled `estimator+e8`. The original pair-matching and 550-trial path ran before that assertion. It would be incorrect to claim tree completion or to silently patch the field again.

The revised probe records all native Unicorn **writes** to the original estimator tree descriptor at `+0xd8..+0xf7`, recording each writing instruction PC and previous values. At `0x11dc84` it either (a) verifies the source-proven inline root and continues to the genuine candidate-loop exit or (b) safely stops and captures the actual observed and expected pointers, prior pair-link boundary head and original writing PCs. **Case (b) is diagnostic evidence, not a successful native graph path.**

The goal is to determine whether the original native code intentionally updates this field or the synthetic fixture overlaps another object. The original full constructor remains unexecuted in this fixture; only its exact relevant stores were replayed. All AddImage edge, Bionic RNG and device limits above still apply.

## Original native mutation resolved

[Public Playground write-trace run #41461809614](https://github.com/Persie0/Playground/actions/runs/41461809614) **passed** a bounded diagnostic and exposed the actual native field overwrites (not a synthetic C++-struct alias):

```text
0x11daa0  [estimator+0xe8] = 0x7822d260
0x11dab0  [estimator+0xe0] = 0x7822d260
0x11dae0  [estimator+0xf0] = 1
```

The original constructor initially uses an **inline sentinel**; the native AddImage candidate-tree setup legitimately **replaces it with a dynamically allocated owner pointer** and advances the count. Our first checkpoint276 run falsely asserted that `+0xe0` must still equal `estimator+0xe8`. This assumption is now corrected.

The revised probe checks that both dynamic owner fields agree, the owner is mapped, the actual native write PCs include `0x11daa0`, `0x11dab0` and `0x11dae0`, and then allows both original `0x11dc84` and `0x11dc88` to run unchanged. It requires an actual later native stop at `0x11dccc` or `0x11dd00` before declaring success. No postlink graph or complete AddImage acceptance is claimed until this new original run passes.

## Final verified original native outcome

[Public Playground pinned original ELF run #41463733954](https://github.com/Persie0/Playground/actions/runs/41463733954) **passed** the original two AddImage fixture, 25-match native robust estimator with **550 unchanged ARM64 trials**, full native SVD/refit, successful high-level matcher, both reciprocal pointer graph calls, source-backed tree initialization/mutation, **both real instructions at `0x11dc84` and `0x11dc88`**, and the native postlink candidate-loop exit.

The actual original trace after accepted pair insertion was:

```text
0x11dc18 → 0x11dc6c → 0x11dc84 → 0x11dcb8 → 0x11dcc4 → 0x11dcc8 → 0x11dccc
```

The native tree insertion advanced estimator **`+0xf0` counter to 2**. Original graph node IDs remained **1 and 0**, and both reciprocal adjacency pointers were preserved. Original **component cache at `+0xb0` remained empty `[0,0,0]`**, consistent with lazily built components only upon an eligibility query. The native owner head was dynamically moved at real `0x11daa0/0x11dab0`, not left equal to the constructor's inline sentinel. The compact `native-original-postlink-exit-compact.json` preserves this proof.

The prior [run #41462901159](https://github.com/Persie0/Playground/actions/runs/41462901159) completed native execution but its CI reporter failed with a stale key `expected_inline_head`; source keys were corrected and the successful run verifies the full workflow.

This checkpoint stops at **`0x11dccc`, before further AddImage bitset/output processing**. It does *not* prove full AddImage return, lazy component-cache materialization, image eligibility, Android Bionic RNG, camera calibration/correction, seam provenance or device pixels.

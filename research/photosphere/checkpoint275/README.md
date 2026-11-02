# Checkpoint 275 — genuine original AddImage processing after reciprocal graph links

The original GCam 8.8.225 ARM64 second AddImage has already been verified through real descriptor matching, 25 original ray correspondences, 550 genuine native RANSAC trials with explicitly test-injected `rand()=[0,24]×550`, complete full-inlier refit, high-level matcher W0=1 and reciprocal native owner-pointer graph adjacency (checkpoint274, [original run](https://github.com/Persie0/Playground/actions/runs/41455932202)).

This checkpoint executes the **unchanged native AddImage instructions beyond `0x11dbb8`** to the original candidate-search tree dereference at `0x11dc84`, and observes the precise synthetic-estimator dependency. Original disassembly [checkpoint273](https://github.com/Persie0/Playground/actions/runs/41454130400) shows the subsequent estimator status/statistics gate `0x11dbb8..0x11dc18`, candidate tree search `0x11dc18..0x11dc6c`, allocation/insert `0x11dc6c..0x11dcb8` and counter update `0x11dcbc..0x11dcc8`.

Native instrumentation records selected instruction PCs, native graph/tree fields `estimator+0xe0/+0xe8/+0xf0`, component-cache vector `estimator+0xb0`, source owner IDs at `+8`, visited flag `+0x28`, and the unmodified reciprocal neighbor pointers. The first pinned original run [#41457642970](https://github.com/Persie0/Playground/actions/runs/41457642970) failed on the uninitialized synthetic fixture tree: native `0x11dc84` loaded the pointer from `[x20+0xe0]`, and the subsequent actual `0x11dc88` dereference read unmapped `0x10102464c457f`. The rerun stops **before `0x11dc84` executes**, recording the original register/pointer state without inventing a tree. Its evidence is limited to reaching the original postlink tree dependency, not completing that tree or connected-component processing.

All original inputs and original ARM64 execution remain unchanged from prior checkpoints. The test random stream is not the real Android Bionic RNG, and the fixture is two distinct generated image buffers rather than real device camera captures.

## Reproduce

Use public `Persie0/Playground` Actions **only**, with SHA-pinned private research checkout `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```sh
python3 research/photosphere/checkpoint275/native_original_postlink_tree_boundary.py > checkpoint275-original.log 2> checkpoint275-original.stderr
python3 research/photosphere/checkpoint275/validate_original_postlink_tree_boundary.py checkpoint275-original.log
```

**Important constraint:** the synthetic estimator was not constructed through the full original graph-tree initialization path. The unmapped pointer is a **harness limitation**, not a demonstrated production crash. No original AddImage return, component filtering or panorama parity is asserted. The bounded verification rerun succeeded and stops prior to the unresolved dereference.

## Verified original ARM64 result

[Public Playground pinned ELF run #41458810028](https://github.com/Persie0/Playground/actions/runs/41458810028) **passed** all preexisting native controls and the bounded postlink stop. The first [run #41457642970](https://github.com/Persie0/Playground/actions/runs/41457642970) failed at **`0x11dc88`**, attempting an unmapped read from `0x10102464c457f`; that pointer originated from the **incomplete synthetic estimator's** `[x20+0xe0]` field. This is not a real-device crash claim.

The revised original ARM64 run reaches the following **actual addresses** after the original reciprocal image-node linking:

```text
0x11dc18 -> 0x11dc6c -> 0x11dc84 (bounded stop)
```

At that stop, estimator `+0xf0` counter is **1**, the `+0xb0` component cache triple is **[0,0,0]**, and the native graph-node IDs are **1** and **0**, with their reciprocal original owner pointers still intact. The pending tree head at `estimator+0xe0` is **unmapped** `0x10102464c457f`. The exact snapshot and provenance are retained in `native-original-postlink-tree-compact.json`.

The original **candidate-tree code was entered** and reached its allocation path; the original `0x11dc88` dereference, later tree traversal, component-cache construction, full AddImage completion and device panorama **were not executed** in the successful bounded run.

**Next evidence requirement:** construct the estimator through the original AlignmentEstimator constructor (`0x11c86c`) or otherwise observe its genuine initialized `+0xe0` owner. Do not patch an invented tree pointer merely to bypass the crash. Bionic RNG, real camera calibration/correction, seams and device pixel parity remain unresolved.

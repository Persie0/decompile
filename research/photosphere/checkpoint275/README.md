# Checkpoint 275 — genuine original AddImage processing after reciprocal graph links

The original GCam 8.8.225 ARM64 second AddImage has already been verified through real descriptor matching, 25 original ray correspondences, 550 genuine native RANSAC trials with explicitly test-injected `rand()=[0,24]×550`, complete full-inlier refit, high-level matcher W0=1 and reciprocal native owner-pointer graph adjacency (checkpoint274, [original run](https://github.com/Persie0/Playground/actions/runs/41455932202)).

This checkpoint executes the **unchanged native AddImage instructions beyond `0x11dbb8`** and observes its actual candidate-search tree and status path. Original disassembly [checkpoint273](https://github.com/Persie0/Playground/actions/runs/41454130400) shows the subsequent estimator status/statistics gate `0x11dbb8..0x11dc18`, candidate tree search `0x11dc18..0x11dc6c`, allocation/insert `0x11dc6c..0x11dcb8` and counter update `0x11dcbc..0x11dcc8`.

Native instrumentation records selected instruction PCs, native graph/tree fields `estimator+0xe0/+0xe8/+0xf0`, component-cache vector `estimator+0xb0`, source owner IDs at `+8`, visited flag `+0x28`, and the unmodified reciprocal neighbor pointers. Stop on actual native `0x11dccc` or `0x11dd00` **before** the later bitset/graph processing. These observables are not yet proof of full image-component acceptance or panorama output.

All original inputs and original ARM64 execution remain unchanged from prior checkpoints. The test random stream is not the real Android Bionic RNG, and the fixture is two distinct generated image buffers rather than real device camera captures.

## Reproduce

Use public `Persie0/Playground` Actions **only**, with SHA-pinned private research checkout `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```sh
python3 research/photosphere/checkpoint275/native_original_postlink_tree_boundary.py > checkpoint275-original.log 2> checkpoint275-original.stderr
python3 research/photosphere/checkpoint275/validate_original_postlink_tree_boundary.py checkpoint275-original.log
```

Until the original run validates, neither the tree/counter decision nor further AddImage completion is established.

_Status: awaiting public native CI validation._

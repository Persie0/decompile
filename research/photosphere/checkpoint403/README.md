# Photo Sphere checkpoint403: second-pair source postlink → relative-pair callsite

## Basis

Google Camera 8.8.225 original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. [Public Playground 401–402](https://github.com/Persie0/Playground/actions/runs/42913866196) verified the *same original three-image VM*: original 0↔2 RANSAC/reciprocal graph, second 1↔2 47 native descriptor matches, 550 native RANSAC trials, 551 native SVD calls, successful full refit, 35 native highlevel 28-byte point rows, and both original 1↔2 directed adjacency appends at source `0x122dbc` with 1→2 native adjacency-vector deltas. All grouped Rust tests passed.

## New opt-in source boundary

Use `PHOTOSPHERE_EXTEND_SECOND_POSTLINK=1` to imply the earlier second matcher, robust and graph modes while preserving the old default and previous explicit stop modes. Continue the same VM **after** second `0x11dbb8` original graph-link return without host patching tree state, image candidate indices or native pose stack values.

Checkpoint403 records original postlink PCs, `estimator+0xe0` tree head / `+0xe8` root / `+0xf0` counter and `+0xb0` cache snapshots, selected original tree candidate / guard stages where hit, and first-/second-pair original C++ owner identities. It verifies original source first graph and second graph independently and records all four native graph owner roles without inventing their class/semantic meaning. It is bounded at original `0x11de1c` **relative-pair constructor callsite**, capturing two source-native 9×f32 bit-pattern matrices from its original SP offsets `+0x1a0` and `+0x170` before invoking `0x316e24`. An unexpected third matcher, a different original branch, a missing constructor callsite or a truncated native control path is a fail-closed research result, not a parity success.

The constructor, native pose solver, global graph optimizer, full Ceres, camera/photometric correction, seam selection and device pixels are **not executed or implemented** here. The seeded source sampler still uses a controlled imported `rand()=[0,24]×550`, not Android Bionic PRNG parity.

## Validation

Validate the pinned research SHA, original APK+ELF checksums, original ARM64 source control path and one Rust `cargo test --locked --all-targets` differential in the public `Persie0/Playground` repository. Use private read-only checkouts with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; delete original APK/ELF before archiving source-only JSON evidence. No Actions in private repositories. **Unverified until this public run passes.**

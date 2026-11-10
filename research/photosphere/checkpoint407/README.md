# Photo Sphere checkpoint407 — independent third-frame pixel input (native source)

## Why this is needed

Checkpoints401–406 used three image buffer objects but only **two distinct pixel contents**: frame 0 was the original x+0 synthetic image, while frames 1 and 2 both had x+1 pixels. The verified native graph links 0↔2 and 1↔2 and the bitset-nonzero exit at `0x11dd64` are specific to that fixture. They do **not** establish what native GCam does with a genuinely different third image.

[Source checkpoint403/404](https://github.com/Persie0/Playground/actions/runs/42921008612) verified the original native graph/tree return. [Source checkpoint405/406](https://github.com/Persie0/Playground/actions/runs/42924057419) proved that at `0x11dd64` the real original GCam instruction is `cbnz x8, #0x11e014` with original source `x8=0x2` and that the actual constructor BL is at `0x11de34`.

## New controlled real-native input, no memory or branch patches

Set `PHOTOSPHERE_THIRD_SHIFT407=2`. The script **only changes the newly allocated third source image pixels**, using the same established deterministic synthetic input generator and changing the horizontal lookup offset from prior x+1 to **x+2**. Original first and second images still have offsets x+0 and x+1, respectively. The third image is a distinct byte-backed native image: SHA256 of all three input buffers is captured and must be different.

This mode implies `PHOTOSPHERE_EXTEND_SECOND_POSTLINK=1` and executes the same original ARM64 3-image AddImage, native descriptors, native robust estimator (test-controlled imported random stream; original ARM64 sample/score/refit), native C++ point row ownership, adjacency appends and postlink tree/bitset instructions **without patching or substituting any native image features, graph bitset, PC branch, register or tree state**.

This experiment checks if native source receives the second 1↔2 candidate and its graph updates and records actual `x8/x9` at `0x11dd64`. It is a *different input*, not a forced clear-bit path. If source matching fails or the bitset condition remains set, that is an original source result, not evidence for construction on a different path. Existing fixture modes and their validation remain unchanged.

## Validation

One public [Playground source-only original ARM64 experiment](https://github.com/Persie0/Playground/actions/workflows/photosphere-407-alternate-third.yml) checks pinned Google Camera APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and pinned `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, runs source input x+2 in the same native VM, captures only a synthetic numeric source report, and removes proprietary binaries before archiving. If the original source diverges, the failure is preserved in a bounded diagnostic rather than treating the earlier baseline as a successful alternative.

Do not use GitHub Actions in a private repo. Read-only checkout from public Playground uses `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

**Verified original source:** [Public Playground run #42926416280](https://github.com/Persie0/Playground/actions/runs/42926416280) passed with three unique pixel SHA256 hashes: native original 0↔2 produced **15 descriptor matches and 15 native-owned point rows**, and native original 1↔2 produced **17 descriptor matches and 16 native-owned point rows**. Both original C++ reciprocal graph links executed. The native postlink guard remained **x8=x9=0x2** and original AddImage returned through **0x11e014**; it did not reach the **actual** relative-pair constructor BL at 0x11de34. The variant's test-controlled imported `rand()` uses native-match-count-bounded pairs (first [0,14], second [0,16]) rather than blindly using the baseline's [0,24]; the native ARM64 sampler and robust estimator are unchanged. Original proprietary APK/ELF deleted before archiving. Rust differential checkpoint408 pending public validation. No production Rust graph selection, camera-calibration, exposure normalization, seams, Ceres or pixel-parity claims.

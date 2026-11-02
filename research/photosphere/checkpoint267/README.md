# Checkpoint 267 — original RANSAC first-trial loop decision

Extends checkpoint266's **original GCam 8.8.225 ARM64** two-image AddImage test after the genuine 25/25 inlier first RANSAC trial with test-controlled sampled pair [0,24].

## New experiment

Allow native `0x3103d8` to increment the trial counter and execute unchanged native loop-control instructions at `0x3103dc–0x310414`. At the loop header, capture the original 16-byte RANSAC configuration (`x23 + 0,4,8,12`) and the live `w21` trial count, `w28` best support and `w22` match count.

Stop at **whichever original control-flow destination occurs first**:

- `0x30fd54`: native requests a second RANSAC sample — stop before any further `rand()` draw.
- `0x310418`: native first-trial score satisfied termination — stop before the native finalization/refit path.

The test neither patches the original branch nor overrides the original loop limits. Native computations leading up to the branch remain unchanged, and the 96×72 negative control still bypasses robust RANSAC.

## Validation

Pinned exact GCam original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Run exclusively through the public `Persie0/Playground` CI checkout, using its private-access token secret fallback.

```bash
python3 research/photosphere/checkpoint267/native_original_ransac_loop_exit.py > checkpoint267-original.log 2> checkpoint267-original.stderr
python3 research/photosphere/checkpoint267/validate_original_ransac_loop_exit.py checkpoint267-original.log
```

The injected `rand()=[0,24]` stream is a **controlled test source, not actual Bionic RNG state**. This run does not execute subsequent sampling, final refit, graph insertion, seams or Android device pixels.

_Status: awaiting original native CI trace._

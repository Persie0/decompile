# Checkpoint 272 — original high-level matcher return after successful native robust rotation

Checkpoint 271 established that the **original** Google Camera 8.8.225 ARM64 robust estimator `0x30f860` completes 550 controlled trials and returns `W0=1` at `0x120918`, retaining a bit-exact 25-inlier refit rotation. The production Rust `rotation_ransac` also accepts the 25 original world-ray pairs.

This checkpoint advances the **same original two-byte-backed-image AddImage execution** past the robust return and through the original high-level matcher `0x120600`. It captures the original high-level entry `x30`, all input registers, and actual high-level return at the saved LR (the caller is the AddImage `0x11db88` BL). No original high-level success status is invented or forced.

At return it records actual `W0`, `X0..X7`, stack restoration and bounded caller-provided output-owner bytes before any original AddImage registration graph side effects. If a native call fails to return, the experiment must report the actual failure; it does not modify graph memory to manufacture success.

The experiment still runs 25 real original descriptor matches, 25 original world-ray pairs, 550 original RANSAC iterations, original refit SVD and matrix construction under explicit **test-controlled** `rand()` values `[0,24]` repeated 550 times. This is **not** Bionic's actual random sequence.

## Run

Use **only** public `Persie0/Playground` Actions for execution with a SHA-pinned private research checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```bash
python3 research/photosphere/checkpoint272/native_original_highlevel_matcher_return.py > checkpoint272-original.log 2> checkpoint272-original.stderr
python3 research/photosphere/checkpoint272/validate_original_highlevel_matcher_return.py checkpoint272-original.log
```

**Boundary:** This captures high-level matcher return *before* the original outer AddImage registration graph has been exercised. Camera calibration, seam provenance, real Android RNG and device pixels are unverified.

_Status: awaiting original native pinned CI execution._

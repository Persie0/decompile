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

## Validated original ARM64 result

[Public Playground pinned original ELF #41453997958](https://github.com/Persie0/Playground/actions/runs/41453997958) **passed** all original input-case controls, 25 original matches and ray pairs, 550 native RANSAC trials with 1,100 injected deterministic random returns, native full-inlier SVD/rotation refit, robust RANSAC return, and actual high-level matcher return.

The original high-level matcher **`0x120600` returned to `0x11db8c` with W0=1** after a successful original robust RANSAC return `0x120918`, W0=1. The original stack pointer was restored. Original caller input **x4=1 is a scalar flag, not an output pointer**; the early probe incorrectly read ELF header bytes at address 1. The verified corrected probe records it as a scalar without reading that address. It retains bounded x5/x6 input-owner memory windows, but their full C++ struct semantics are not yet established.

The retained `native-original-highlevel-success-compact.json` preserves the original ELF fingerprint, exact PC/status boundaries, the x4 scalar and unchanged 25-match native rotation words. This proves matcher **successful completion**, not the outer AddImage callsite's acceptance branch or directed graph-owner link calls. These are investigated next in checkpoint273.

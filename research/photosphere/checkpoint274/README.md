# Checkpoint 274 — original reciprocal owner-link element payloads

Checkpoint273 [original ARM64 execution](https://github.com/Persie0/Playground/actions/runs/41454632340) proved successful original AddImage high-level matching, two unchanged original `0x122dbc` directed owner-link calls and W28=1. Each native image owner at offset `+0x10` acquired a 24-byte vector descriptor containing **exactly one 8-byte element**, but checkpoint273 did not read the elements.

This checkpoint continues the same actual GCam 8.8.225 ARM64 AddImage path and, **at the native pair-success boundary `0x11dbb8`**, dereferences the exact begin address from each original owner vector. It captures each actual 8-byte payload as raw hex, unsigned little-endian 64-bit and two unsigned little-endian 32-bit interpretations, with original native begin/end/capacity pointers. A validator verifies every representation against the original bytes. The payload's **semantic interpretation is intentionally deferred until the result is observed**: no artificial pointer or image ID is injected.

As in checkpoints268–273, the complete original two-byte-backed-image matcher, 25 original descriptor correspondences, 25 native projected rays, 550 genuine native RANSAC iterations, native SVD and refit, original matcher success and both directed link functions execute unchanged under the **explicit test-only** `rand()=[0,24]` repeated 550 times. Android Bionic RNG is not reconstructed.

## Run

Only through public `Persie0/Playground` GitHub Actions with SHA-pinned `Persie0/decompile` source checkout, `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```sh
python3 research/photosphere/checkpoint274/native_original_neighbor_element_payloads.py > checkpoint274-original.log 2> checkpoint274-original.stderr
python3 research/photosphere/checkpoint274/validate_original_neighbor_element_payloads.py checkpoint274-original.log
```

The original loop beyond `0x11dbb8`, graph optimization, camera calibration/correction, real Android RNG, seam provenance and physical-device pixels remain outside this experiment.

## Verified original ARM64 result

[Public Playground original pinned ELF run #41455932202](https://github.com/Persie0/Playground/actions/runs/41455932202) **passed**. It executed both 128×96/96×72 actual AddImage input paths, the 25-match native robust model, all 550 controlled test-RNG native trials, genuine full-inlier SVD/refit, original high-level return and both original reciprocal `0x122dbc` calls.

At actual native boundary `0x11dbb8`, the **two real original 8-byte neighbor payloads are opposite owner pointers**:

| Native node | Original owner address | Raw neighbor 8 bytes | Decoded u64 target |
| --- | --- | --- | --- |
| A | `0x781f7360` | `6024187800000000` | `0x78182460` (B) |
| B | `0x78182460` | `60731f7800000000` | `0x781f7360` (A) |

Each original C++ node has one neighbor element in its vector at offset `+0x10`, and the original accepted pair flag is **W28=1**. The source and validator preserve/verify exact binary payloads; additional **reciprocal pointer identity assertions** were independently applied to the archived original CI result and passed without synthesizing or modifying the emulated native memory.

**Interpretation:** original C++ graph adjacency elements are image-node owner **pointers**, not integer image IDs, on this actual two-image path. These concrete emulated addresses are not portable and must not be hardcoded in production. The compact `native-original-reciprocal-adjacency-compact.json` stores both exact pointer identities and source provenance.

Prior decompile notes that original graph nodes also store an image ID at `+8` and maintain their adjacency at `+0x10`; this actual executed result now verifies the *payload* pointer relationship, which was not covered by checkpoint273.

The original AddImage processing **after `0x11dbb8`** (component cache/optimization), Bionic actual random sequence, calibrated camera output, seam provenance and physical-device pixels remain unverified.

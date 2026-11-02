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

_Status: pending pinned native validation._

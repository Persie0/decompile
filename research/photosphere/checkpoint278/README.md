# Checkpoint 278 — genuine native component query on synthetic graph fixtures

## Native execution

[Public Playground pinned GCam 8.8.225 ARM64 run #41464811630](https://github.com/Persie0/Playground/actions/runs/41464811630) **passed**. Original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` were verified.

This checkpoint constructs minimal **synthetic native graph owner records** holding 32-bit image IDs at `+8`, native adjacency vectors at `+0x10` and a native estimator image owner vector at `+0x98`. It does **not** construct real camera images or run AddImage. Both directed edges for each undirected link are created by calling the **original ARM64 `0x122dbc`** C++ helper, not injected into vectors.

The actual original ARM64 per-image component eligibility `0x11ef24` was then called for every valid image index; its lazy component cache builder `0x1252d4` and traversal helper `0x125514` executed, populated the cache at estimator `+0xb0`, and were reused for subsequent queries.

## Observed original eligibility values

| Graph nodes and links | Actual native cache records | Actual `0x11ef24` results |
| --- | ---: | --- |
| 2 nodes, 0–1 | 1 | `[1,1]` |
| 3 nodes, 0–1, node 2 isolated | 2 | `[1,1,0]` |
| 4 nodes, 0–1 and 2–3 | 2 (tied sizes) | `[1,1,1,1]` |
| 3 isolated nodes | 3 (tied singletons) | `[1,1,1]` |

**Confirmed:** the original function accepts **every node in a largest connected component**, including *all components tied for the maximum size*. It does **not** arbitrarily retain just one tied group. The actual original C++ cache was constructed and reused rather than recomputed between index queries.

`native-original-component-eligibility-compact.json` retains the source-verified results. The original disassembly and exact result-branch `0x11f010 cmp w13,w9` / `0x11f018 cset w0,eq` were previously archived in [checkpoint277](../checkpoint277/README.md).

## Reproduction

Only public `Persie0/Playground` Actions; private `decompile` source was checked out at the specific research commit via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private-repository Actions were used.

```bash
python3 research/photosphere/checkpoint278/native_original_component_eligibility.py
```

Original in-memory graph node pointers are never hardcoded; the harness allocates new records and calls the native graph-helper exactly.

## Integration caveat

A Rust implementation of this per-image eligibility predicate can be tested against the four exact native cases. It should **not** silently replace the existing pose-optimization graph handling: `0x11ef24` is a separate native eligibility query, and its stage of use in full AddImage/session output still needs validation.

This isolated graph test does **not** prove original camera calibration, Bionic RNG parity, feature extraction for arbitrary images, full AddImage return, seam provenance, or device-level panorama output.

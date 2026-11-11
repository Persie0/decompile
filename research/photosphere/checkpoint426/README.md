# Photo Sphere checkpoint426 — original fourth image after accepted 2↔3 graph

## Proven predecessor

[Public original GCam 8.8.225 ARM64 checkpoint425 #43043862752](https://github.com/Persie0/Playground/actions/runs/43043862752) verified the source-origin fourth-image third [2,3] pair: **19 native 28-byte point records**, successful source high-level return, both original C++ reciprocal adjacency updates and a stop at `0x11dbb8`. The original [0,3] pair remains accepted while [1,3] was rejected after 5000 native trials. This source test uses an explicitly controlled imported random-number sequence, **not** device-level Android Bionic PRNG parity.

## Bounded next source-original decision

Opt in with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_POSTTHIRD_GRAPH426=1`. This implies the verified checkpoint425 graph creation, but continues the **original ARM64 instruction stream** after the second accepted graph link at `0x11dbb8`. Observe source graph/tree selection PCs, the original current/candidate index registers, and source-owned graph adjacency snapshots without modifying native program state.

The source probe stops before whichever original next boundary is reached:

- `0x11de34`: native relative-pose constructor callsite (callee `0x316e24`), not entered.
- `0x11db88`: another candidate matcher callsite, not entered.
- `0x11e014`: native AddImage exit (and subsequent original return, if reached).

Require both original accepted [0,3] and [2,3] reciprocal graph pairs still present in native C++ owner vectors at the final boundary, without host patching. This experiment **does not execute the relative-pose constructor, global Ceres, device capture, or final stitching**.

## Validation policy

Execute a single pinned public `Persie0/Playground` source-native run, checking original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Use only `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` for read-only private research checkout. Delete APK and ELF before uploading **source-only numeric JSON**. Never use private-repository Actions.

No source-selected next boundary, constructor eligibility or pixel-level result should be claimed until the public original-native run succeeds.

## Verified original ARM64 outcome

[Public Playground #43046378909](https://github.com/Persie0/Playground/actions/runs/43046378909) passed against the pinned original GCam APK/ELF and source checkout. After the accepted [0,3] and [2,3] reciprocal links, the original decision trace was **`0x11dc18 → 0x11dd64 → 0x11e014`**, and the source-selected endpoint was **`postthird_native_return`**. Both accepted C++ adjacency vectors remained byte-identical to their verified postlink snapshots; the rejected [1,3] pair was not linked. The native AddImage function returned without entering another matcher, the relative-pose constructor at `0x316e24`, or global Ceres. The fixture still uses the controlled imported sampler and does not prove real-device RNG, capture exposure or final panorama pixels.

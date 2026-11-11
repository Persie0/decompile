# Photo Sphere checkpoint427 — verified fourth-image original graph bitset exit

## Source and reproducibility

[Public checkpoint426 original ARM64 VM #43046378909](https://github.com/Persie0/Playground/actions/runs/43046378909) completed the native four-image sequence for pinned Google Camera 8.8.225, original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Its source-only numerical artifact was then downloaded through public `Persie0/Playground` and independently checked by [public source-receipt validation #43048486874](https://github.com/Persie0/Playground/actions/runs/43048486874). The public verification workflow is `Persie0/Playground/.github/workflows/photosphere-427-fourth-graph-bitmask.yml`; it requires no new original native replay or access to private repositories. The source-only derived JSON artifact contains no APK or native ELF.

Original ARM64 instructions were independently verified against the pinned ELF in [checkpoint405 static source run #42924057419](https://github.com/Persie0/Playground/actions/runs/42924057419):

| Original PC | ARM64 operation |
| --- | --- |
| `0x11dd58` | `mov w9, #1` |
| `0x11dd5c` | `lsl x9, x9, x26` |
| `0x11dd60` | `and x8, x8, x9` |
| `0x11dd64` | `cbnz x8, #0x11e014` |

## Exact fourth-image execution values

The checkpoint426 original VM receipt at `0x11dd64`, verified by checkpoint427, records:

| Native register / observation | Original value |
| --- | --- |
| current source image | fourth image, index 3 |
| native selected bit position `W26` | **2** |
| generated selected-bit mask `X9` | **`0x4`** |
| masked result `X8` after original AND | **`0x4`** |
| `cbnz` predicate | true |
| source next PC | `0x11e014` |
| source decision path after accepted [2,3] | `0x11dc18 → 0x11dd64 → 0x11e014` |
| original 0↔3 reciprocal graph | retained |
| original 2↔3 reciprocal graph | retained |
| original 1↔3 | rejected, not linked |
| original relative constructor `0x316e24` | **not executed** |
| global Ceres | **not executed** |

The directly supported interpretation is that bit **2** is set in the specific source-native graph-state bitset word tested at `0x11dd64`, so the original branch exits. The relationship of this bitset to graph-component ownership and general constructor eligibility remains open. The fourth-image return does **not** imply a global solve was run.

## Boundaries and remaining work

This evidence uses an explicitly **test-controlled** imported `rand()` stream in the earlier source robust estimators, not Android process-global Bionic PRNG reproduction. It does not establish native behavior on every photo sequence, the exact trigger for final global optimization, relative-pair constructor execution, camera AE/exposure parity, or stitched output pixels.

Next: trace the original final/global alignment entry point separately from `BundleAdjustedEstimator::AddImage`. Do not force a zero bit, force the constructor, synthesize graph owners, or call success a Ceres result. Use public `Playground` for any subsequent validation.

# Checkpoint442 — live native six-pair solver provider and camera getters

## Starting evidence

[Checkpoint441 public Playground #43151926250](https://github.com/Persie0/Playground/actions/runs/43151926250) source-executed the original GlobalFocalLength adjuster loop at `0x128b10..0x128b38` against six native-created matcher pairs, reading original full-u32 status `[0,0,0,0,2,0]`. Original `0x31701c` selected five status-zero pairs, skipped one status-two pair and exhausted on cursor 6. The pair bytes remained unchanged. Checkpoint440 separately executed original graph/postgraph (host-substituted imported double `sin`) and all four native FOV copy helpers.

Checkpoint357 [previously](../checkpoint357/README.md) resolved three relevant native callback bodies: StandardRosette indexed child method `0x3448d0` at vptr `0x40dc10+0x28`, LinearCamera center getter `0x330ebc` at vptr `0x40d540+0x30`, and LinearCamera focal getter `0x330eb4` at `0x40d540+0x28`. That checkpoint used test-supplied camera bytes; checkpoint442 does not.

## New bounded native experiment (revised after original runtime evidence)

In the same four-image original Unicorn VM, after the source graph/postgraph and six-pair native status predicate but before native FOV vector-copy:

1. Verify solver's original provider pointer `[estimator+0x70]` is precisely the second preexisting `StandardRosette` fixture and native vptr relocation targets match the three original methods.
2. Reuse the **four real camera child pointers already in the live source StandardRosette's owner vector** after the fourth original AddImage. Verify the original `LinearCamera` vptr `0x40d540` and null correction on each, then read their actual native-f32 focal/center data. No new camera or child pointer bytes are fabricated.
3. **Do not install or replace the original `+0x28` owner vector.** The first public run #43155868134 failed safely because this vector was **already populated**: raw header `20e822780000000040e822780000000040e8227800000000` (four pointer entries). The revised probe must reuse those original addresses and leave the header byte-identical. The only extra test ABI setup is a temporary 32-byte-stride sample-table pointer at `[SP+0x4c8]`.
4. On the five status-zero **original matcher-produced** pair records, run original ARM64 solver callback caller `0x128b3c..0x128b90` (bounded at `0x128d84`), including three **real original native** vtable callee bodies per pair. Record child identity, original callback entries, real float32 center/focal register bits and source sample offsets `index*32`. Sample-table memory base `[sp+0x4c8]` is explicitly test-supplied (source values are not read before stop).
5. Preserve status-two pair as a genuine solver-gated skip: **no getter calls**. Preserve original pair bytes, source camera data, all four original source-owned child camera records, and the unchanged source provider owner header. Restore only the temporary sample-table stack pointer.

Original solver residual construction at `0x128d84` and beyond, original entire `0x1287c0` body, Ceres, original indexed-camera append, source-real device pipeline and actual rendered panorama are **not** established. Do not port test-owned provider vectors into production.

The probe fails closed when the original native owner does **not** contain exactly four child pointers or when the vtable/camera types do not match these exact native pins. It executes only source code plus documented test ABI setup. No synthetic status0 transition is introduced.

## Validation

Run `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_GETTERS442=1 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py`.

Only public `Persie0/Playground` GitHub Actions may run. Pin a read-only private `decompile` checkout and use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; checksum-check original APK `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, remove both original binaries before uploading source-only JSON and errors.

No PhotosphereRust production changes unless real original solver semantics are independently established.

## First source-run diagnostic and correction

The [initial public run #43155868134](https://github.com/Persie0/Playground/actions/runs/43155868134) passed source Python compilation, APK/ELF integrity and imported `sin` scanning, then deliberately failed at the strict source-model-owner-empty assertion before executing any camera getters. The source-owned vector contained **four real child pointers** (32 bytes), not zero. No source bytes were overwritten. This is direct evidence of stronger runtime ownership provenance than the initial planned synthetic pointer list. The revised probe explicitly removes all new native-camera clone calls and synthetic child-vector writes, and instead checks the original source-owned four cameras and executes the same original getter chain. The first run is **not** treated as a passing original native getter test.


## Final original-source validation — 12 November 2026

[Public Playground run #43156914772](https://github.com/Persie0/Playground/actions/runs/43156914772) **PASSED** original ARM64 source execution using the code revision pinned to private research SHA `3dbaf8c67d0c371b888ec9ef61aaf896bc3f3bf2`. This is the revised test that uses the **four preexisting source-owned camera objects** and does **not** inject or overwrite the StandardRosette child vector.

Observed on the same original four-image matcher/graph/postgraph/solver-cursor VM:

| Source-native observation | Result |
| --- | --- |
| Model owner from `[estimator+0x70]` | Original live `StandardRosette` |
| Live provider child objects | **4** original source-owned `LinearCamera` records |
| Native provider getter target | `0x3448d0` |
| Native center getter target | `0x330ebc` |
| Native focal getter target | `0x330eb4` |
| Original native getter calls | **15** (3 per each of 5 eligible pairs) |
| Status2 pair 4 | excluded before model callback |
| Bounded solver cursor | 5 eligible, 1 skipped, 1 exhausted |
| Native pair statuses | `[0,0,0,0,2,0]`, unchanged |
| Native pair-buffer writes | **0** |
| Native source camera, four child records, provider header | **all unchanged** |
| Postgraph and four-vector FOV copy | completed, verified |
| Imported Bionic `sin` | remains explicit host approximation |
| Source model sample-table base | remains explicitly test-supplied |
| Complete Ceres / full session flush / device output | **not executed** |

The original native provider getter returned precisely the first-endpoint-indexed child address from the original live provider vector for each of the five status-zero pairs. Both child methods returned the **exact float32 center and focal bits stored in that selected source-owned camera record**. The header and child records were not written, and the fixture's original pair records remained byte-identical. This is stronger evidence than checkpoint357's test-supplied camera objects and checkpoint358's synthetic pair records: here the **pair records and provider child records are both already present on the same source-native VM**, without any new camera, child pointer or vector-header injection.

The first run #43155868134 failed because its initial proposed synthetic provider vector wrongly assumed the live header was empty. The safe failure exposed an existing four-child native vector and led to this successful revision. Public [Playground PR #22](https://github.com/Persie0/Playground/pull/22) updated the pinned research checkout and verified the corrected original source probe.

**Next unresolved boundary:** source-original model sample-table setup and **nonempty residual branch** `0x128d84` on each of the five real eligible source pairs. Checkpoint376 independently source-ran one original 25×28-byte matcher-owned pair's bounded residual branch; checkpoint442 has not executed that branch for all six pairs or the real numerical Ceres optimizer. Do not infer a status conversion, normal SessionImpl flush, or production camera/render parity from this bounded native execution.

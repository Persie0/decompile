# Photo Sphere checkpoint443 — real six-pair native residual dispatch

## Proven inputs

[Public Playground #43156914772](https://github.com/Persie0/Playground/actions/runs/43156914772) passed checkpoint442 original ARM64 code: the actual four-image matcher generated six source-owned 128-byte pairs with statuses `[0,0,0,0,2,0]`; native graph/postgraph returned, the native solver eligibility loop accepted five and skipped one, and all 15 original virtual getter callee bodies executed on the **four camera children already owned by the source StandardRosette**. Original pair buffers and camera/model owner bytes remained unchanged. The sample-table pointer is a declared test-only ABI input. The prior checkpoint376 separately verified one original 25-row pair's bounded nonempty-28 branch; checkpoint368 tested both 28/36 branch outcomes on *injected* rows.

## New executed native stage

The opt-in `PHOTOSPHERE_FOURTH_RESIDUAL443=1` extends the SAME native VM and directly resumes at original `0x128d84` **from the untouched actual CPU/register state immediately after each checkpoint442 getter callback stage stops** at that very PC.

- Before any callback, read *native matcher-owned* nested vector headers `pair+0x50` (28-byte point rows) and `pair+0x68` (36-byte line rows) for all six pairs. Verify exact strides, counts, bounded sizes and payload SHA256, without injecting any row bytes or changing owner pointers.
- For each of five source status-zero eligible pairs, execute original ARM64 residual-dispatch instructions from `0x128d84` until **the first original branch target before any nonempty numeric body**: `0x128da8` for nonempty 28-only, `0x129a64` for nonempty 36 (precedence), or `0x128b10` for neither.
- Verify observed original ARM64 branch PCs independently against actual *preexisting source-vector* row counts. Do not force a branch or manufacture any status 0/row count.
- Keep the sixth pair (native status 2) excluded *before* original getter/residual execution, following native `0x31701c` gate. Require identical source pairs and native nested row header/payload SHA256 afterward.
- Complete original finalizer's four FOV vector copies after this bounded path, ensuring the same six source records and graph vectors still transfer intact.

This only executes the **branch dispatch**, not its destination body; `0x128da8` and `0x129a64` are stop-before-execute PCs. Original source-born sampler/row vectors and native camera children are used, but the solver entry/cursor and model sample-table base are still explicit bounded ABI joins, the external `sin` is host-substituted, the natural `0x123020` virtual call and complete `0x1287c0` solver/Ceres remain unexecuted. No production PhotosphereRust change is implied.

## Public validation

Run one checksum-pinned public `Persie0/Playground` workflow, not private Actions:

```bash
PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_RESIDUAL443=1 \
  python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py
```

Pin private `decompile` research checkout by exact commit, use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and source ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete both binaries prior to uploading only JSON receipts and diagnostic text. No synthetic new status transitions; fail closed on unexpected branch or row layout.

## Next unknown

The original **nonempty residual numerical builder** at `0x128da8` (and 36-byte line branch `0x129a64`) and true Ceres numerical behavior are still unexecuted. A validated branch-to-body transition is not evidence of optimizer parity or image output parity.


## Verified original ARM64 result — 12 November 2026

[Public Playground run #43158796309](https://github.com/Persie0/Playground/actions/runs/43158796309) **passed** with private source SHA `b8345dbceca7433c9a74d25018dea986e974df2f`, original checksum-verified GCam 8.8.225 APK/ELF, single live four-image source-native matcher VM and all six native pair records.

| Original matcher pair | Source status | Source-owned 28B point rows | Source-owned 36B line rows | Actually executed original residual branch |
| --- | ---: | ---: | ---: | --- |
| `0→1` | 0 | 25 | 0 | `0x128da8` (stop before numerical body) |
| `0→2` | 0 | 15 | 0 | `0x128da8` (stop before numerical body) |
| `1→2` | 0 | 16 | 0 | `0x128da8` (stop before numerical body) |
| `0→3` | 0 | 11 | 0 | `0x128da8` (stop before numerical body) |
| `1→3` | 2 | 0 | 0 | **skipped** by original solver predicate |
| `2→3` | 0 | 19 | 0 | `0x128da8` (stop before numerical body) |

**Total source-created matcher point observations: 86** (25+15+16+11+19); zero source-created line residual observations. Five native source-owned status-zero pair vectors entered the original **nonempty** point residual dispatcher. All original record statuses, the exact native 28-byte/36-byte owned payloads and vectors, source-owned cameras, owner headers and four finalizer-owned FOV vectors remained unchanged. No source-native pair writes or residual numeric evaluation occurred in the bounded segment.

The source replay additionally revalidated original postgraph (six full-u32 status reads, zero writes, imported `sin` explicitly host substituted), source-native GlobalFocalLength adjuster slot `0x3fdfa0→0x1287c0`, six original solver cursor/eligibility branches, **15 genuine original native camera getter calls**, four original native FOV deep-copy helpers and SHA256 equality of matcher-owned nested row buffers.

**Next gap:** execute the original first point residual setup starting at `0x128da8` on this new **five-pair / 86-row live source** until the original loss-factory callsite at `0x128e40`. Checkpoint379 previously did this for just one 25-row original-native matcher pair. Then explore actual residual loss factory, numeric residual construction/gradient/Ceres and the native solver's model sample-table allocation instead of assuming completion or parity.

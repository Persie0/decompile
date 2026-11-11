# Photo Sphere checkpoint435 — original fourth matcher X7 aliases finalizer estimator+0xf8

## Original source evidence — validated

[Public `Persie0/Playground` validation #43080308004](https://github.com/Persie0/Playground/actions/runs/43080308004) **PASSED** the numeric source-only recheck of [original native four-image execution checkpoint434 #43064077192](https://github.com/Persie0/Playground/actions/runs/43064077192). The earlier native replay checked the original Google Camera 8.8.225 ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The 435 source-only validation did not re-download or execute any proprietary code.

The source-original `0x11d590 mov x20,x0` saves the current native `AlignmentEstimator::AddImage` receiver (`X0`) as `X20`. Independent *same-VM* earlier-third-image source instruction receipts preserve that estimator pointer. For **each of the original three fourth-image candidates**, original native `0x11db88` passes exactly this owner plus `0xf8` in matcher `X7`:

```text
original source estimator X20:         0x78090860
original source fourth matcher X7:    0x78090958
verified difference:                  0x000000f8
```

The high-level matcher itself copies `X7 → X23` at original `0x120624`. Checkpoint434 source-executed the native temporary-pair constructor `0x316d94`, native 128-byte vector append `0x3171cc`, and the last appended pair owner expression `[X23+8]−0x80` used by original `0x120edc` native point-row writer. All three fourth-image candidate records share that **same source-owned estimator pair vector**, and its exact original element count progresses **3→4→5→6**.

| Original candidate | Source temporary pair status | Status written on appended record | Point-row count |
| --- | ---: | ---: | ---: |
| `0↔3` | 10 | **0** at `0x120bd4` | 11 |
| `1↔3` | 10 | **2** at `0x120b9c` | 0 (rejected) |
| `2↔3` | 10 | **0** at `0x120bd4` | 19 |

The earlier original-finalizer disassembly at `0x11e920` independently establishes `add x22, x19, #0xf8`, and `0x11e930 bl 0x3172a4` calls graph preparation on that member. **Thus, the original matcher output is directly the pair-vector member selected by the original native finalizer**, not a distinct store needing a later host or application transfer. The rejected 1↔3 pair also enters the original six-record vector as status2; it does not get reciprocal graph links from the accepted AddImage path.

## Scope and limitations

This stage proves numeric source-native owner/offset identity and original appended-pair dataflow across the *same* synthetic four-image VM. No original `SessionImpl` finish/finalizer, graph `0x3172a4` on the specific six records, solver `0x122fcc`, global-focal Ceres `0x1287c0`, real Bionic process-global RNG, or final stitched pixels were executed. A static instruction saying the finalizer uses the member is not the same as tracing its runtime graph decisions and solver outputs on this four-image fixture.

The script `verify_original_pair_finalizer_alias.py` requires the already verified checkpoint434 numerical receipt, confirms original estimator `X20` against source matcher `X7` and `X23`, checks exact 128-byte vector owner identities and count increments, and cross-validates actual native status10→0/2 writes. The public `Playground` workflow `photosphere-435-original-finalizer-pair-alias.yml` checks out private research SHA-pinned and read-only, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; only source-only JSON was used and uploaded. No private GitHub Actions and no production Rust changes.

**Next target:** run the original `0x11e920→0x11e930→0x3172a4` graph stage on the *live six-record source-owned estimator+0xf8 vector* after fourth AddImage, recording original eligibility/status mutations and return before any Ceres. Avoid a separate synthetic graph struct or fabricated pair records.

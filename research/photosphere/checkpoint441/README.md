# Photo Sphere checkpoint 441 — original solver eligibility on six live matcher records

## Previously resolved source target

The virtual call at original `0x123020` was **already resolved** by [checkpoint348](../checkpoint348/README.md) (public Playground run #42332045230). The original finalizer constructs the GlobalFocalLength adjuster with vptr `0x3fdf88`; relocation at vptr+`0x18` (`0x3fdfa0`) points to original native method `0x1287c0`. It contains the 128-byte pair-vector loop `0x128b10`, status predicate `0x31701c`, bit0 gate `0x128b34`, and endpoint fetch `0x128b38`. The native predicate's eligible status set is `{0,5,7,9,10}`.

Checkpoint349 source-executed this bounded loop on synthetic original AddImage status-5/graph-status-6 records. Checkpoint440 subsequently source-executed the **four-image, six-pair native matcher output** through graph and postgraph (status `[0,0,0,0,2,0]`) and copied all four vectors into a separate FOV owner. The intervening complete solver/optimizer was not executed.

## New experiment

`live_six_pair_solver_gate.py` uses the **same Unicorn VM** and the actual original six matcher-created 128-byte pair records from checkpoint440. It runs **source-original** ARM64 0x128b10..0x128b38 plus the complete 0x31701c native status predicate in seven separate controlled inner-loop ABI invocations: six pair indices and one bounds-exhaustion case.

- Reads original source `[estimator+0xf8]` begin/end on every iteration. Does not synthesize pair statuses, endpoints, masks, scores or model samples.
- Checks the actual relocated vtable entry `[0x3fdfa0] == 0x1287c0`, rather than host-injecting a pretend solver receiver.
- Records predicate visits and actual W0 return, the original branch destination (selected `0x128b3c`, skipped `0x128b0c`, exhausted `0x128ee0`), the original conditional signed endpoint load and exact address, and source pair-buffer write hooks/SHA256.
- Uses an explicit **inner-loop register ABI join** (`X25=estimator+0xf8`, `X20=index-1`). The original `0x123020` BLR, solver function prologue, 0x128b3c+ model callbacks, Ceres and complete SessionImpl flush **do not execute**. No proven status mutation is claimed.
- Reuses checkpoint439's documented imported host double-`sin` approximation and checkpoint440's source-original postgraph/FOV paths. Full Bionic libm parity is not established.

### Source-native branch expectations, to validate rather than assume

| Pair index | Original endpoints | Original status | Bounded solver gate |
| --- | --- | --- | --- |
| 0 | 0,1 | 0 | native predicate eligible; endpoint load |
| 1 | 0,2 | 0 | native predicate eligible; endpoint load |
| 2 | 1,2 | 0 | native predicate eligible; endpoint load |
| 3 | 0,3 | 0 | native predicate eligible; endpoint load |
| 4 | 1,3 | 2 | native predicate rejects; no endpoint load |
| 5 | 2,3 | 0 | native predicate eligible; endpoint load |
| 6 | none | exhausted | no predicate call |

Run with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_SOLVER441=1`. Public Playground only, pinned read-only checkout of private decompile using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, original Google Camera 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete both originals before uploading source-only JSON evidence.

No production PhotosphereRust patch until actual original solver residual and status mutation behavior is established.


## Verified result — 12 November 2026

[Public Playground original source run #43151926250](https://github.com/Persie0/Playground/actions/runs/43151926250) **passed**. The public job verified the pinned original APK/ELF, executed all four native AddImage/matcher/graph/postgraph steps on one VM, and completed the **seven bounded original solver inner-loop visits** on the six original source-owned pair records. Original `[0x3fdfa0]` resolved to `0x1287c0`. The exact recorded native branch sequence was:

```text
pair 0, status 0, endpoints (0,1) -> eligible, predicate W0=1, endpoint load
pair 1, status 0, endpoints (0,2) -> eligible, predicate W0=1, endpoint load
pair 2, status 0, endpoints (1,2) -> eligible, predicate W0=1, endpoint load
pair 3, status 0, endpoints (0,3) -> eligible, predicate W0=1, endpoint load
pair 4, status 2, endpoints (1,3) -> skipped,  predicate W0=0, no endpoint load
pair 5, status 0, endpoints (2,3) -> eligible, predicate W0=1, endpoint load
cursor 6, exhausted              -> exhausted, no predicate/endpoint read
```

Every native source pair remains unchanged by the eligible-status cursor; the pre/post pair-buffer SHA256 hashes matched, and pair-buffer write hooks observed **zero writes**. The source-native postgraph separately completed, read all six full-u32 statuses, performed zero status writes, and retained `[0,0,0,0,2,0]`; original native four-vector FOV handoff completed and verified. Imported `sin` remains an explicitly host-supplied test approximation.

**Scope limitation:** Original `0x1287c0` *pair-cursor fragment* and actual `0x31701c` predicate were executed; the original `0x123020` BLR, complete `0x1287c0` solver, nonempty model callback chain, Ceres and physical-device panorama were not. This does not prove production pixel parity or an automatic 5→0 status transition.

**Next high-value step:** On these five real status-zero source pairs, preserve original provider provenance from `[estimator+0x70]` and observe (then source-run when possible) the original model +0x28 getter at `0x128b54` and child +0x30/+0x28 getters at `0x128b70`/`0x128b80`, before evaluating the 28/36-byte residual vectors. Checkpoints 357 and 376 separately validated native getters and a genuine single status-zero 25-row residual dispatch, but not this full same-VM six-pair sequence.

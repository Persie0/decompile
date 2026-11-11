# Photo Sphere checkpoint436 — bounded original finalizer graph on six live source pairs

## Source execution target

Checkpoint435 established that the original fourth-image high-level matcher writes directly into the existing estimator-owned `+0xf8` 128-byte pair vector. After the unchanged fourth AddImage finishes, that vector contains six records. The last three are genuine original matcher outputs for 0↔3 (11 points; status0), 1↔3 (robust rejected; status2), and 2↔3 (19 points; status0).

This checkpoint opt-in executes **unmodified original ARM64 finalizer graph-call instructions `0x11e920..0x11e930`**, which invoke original graph function `0x3172a4` and should return at **`0x11e934`**, on the same source-native estimator and six original pair records. The original finalizer selects the exact estimator `+0xf8` member and sets `S0=10.0f` as source instructions, not host-generated graph data.

## ABI join and strict claims

The original four-image `AddImage` runs through the complete source-backed fixture first, including native feature extraction, 550/5000/550 RANSAC trials, SVD/refit, matcher pair construction/status, 28-byte point rows, reciprocal graph links and natural `0x11e014` exit. Then a deliberately **controlled ABI join** starts execution at the native graph caller `0x11e920` with:

- `X19 =` the **same live original estimator** used by all four AddImage calls;
- `SP` assigned the harness's valid native mapped stack area;
- `W0=1` test-supplied as the upstream-finalizer virtual result; that preceding virtual function was **not** executed;
- the original estimator's 128-byte pair records, all six statuses, existing 28-byte observations and native vector headers **unchanged** by the host.

The hook records native code PCs at graph caller, native graph builder/preparation, selected score/mark operations and (if reached) the return; it captures all six original pair statuses and scores before and after. It aborts if the original solver boundary `0x11eaf4`, `0x122fcc` or global-focal `0x1287c0` is entered. It does not replace original native graph execution with Rust, fabricate owner pointers or force accepted statuses.

**Critical distinction:** This stage is NOT proof that the complete `SessionImpl::Flush` / `AlignmentEstimator` finalizer naturally invokes the graph on these six records on a device. It is an original ARM64 **call-boundary join** on the same live source-native estimator, with explicitly test-controlled upstream ABI state. It does not establish original Ceres numerics, full camera calibration, Android process-global Bionic PRNG or stitched-pixel parity.

## Reproduction and current status

Use only public `Persie0/Playground` workflow `.github/workflows/photosphere-436-live-fourth-finalizer-graph.yml`. It checks out private `decompile` SHA-pinned and read-only using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, checks original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, and deletes both proprietary files before uploading source-only diagnostics.

Original graph validation succeeded at [public Playground #43081500315](https://github.com/Persie0/Playground/actions/runs/43081500315); verified native results follow. The initial #43081327410 runner failed before original native execution due a Python hook-name import collision; the research branch fixes that import shadowing. No private-repository Actions and no production Rust edits.

## Verified checkpoint436 native result

[Public Playground run #43081500315](https://github.com/Persie0/Playground/actions/runs/43081500315) **PASSED** with source commit `9340127bd470eed1e44bfd7d0ae5bd7016266b20`. The earlier #43081327410 failed before original execution due a Python hook import shadowing an existing constant; that was fixed before the successful run.

After the genuine original four-image AddImage returned, the controlled native finalizer call `0x11e920 → 0x11e930 BL 0x3172a4` ran on all six actual original matcher-produced pair records and returned at `0x11e934`. The verified original PC trace includes prep `0x317b28`, builder `0x318354` and two scorer calls `0x318084`.

| Original estimator member | Before graph | After original native graph |
| --- | --- | --- |
| `+0xf8` 128-byte pair vector | Six records | Six records |
| `+0x110` 24-byte node vector | Empty | **Four elements (96 bytes)** |
| `+0x128` 12-byte pair-triangle vector | Empty | **Two elements (24 bytes)** |
| `+0x140` 12-byte image-triangle vector | Empty | **Two elements (24 bytes)** |

The six pair endpoints, in source-owned vector order, were `(0,1)`, `(0,2)`, `(1,2)`, `(0,3)`, `(1,3)`, `(2,3)`. Their status words remained **`[0,0,0,0,2,0]`** before and after the native graph. All six captured float32 score words also remained unchanged. Thus the original graph did not mark a status6 pair in this particular fixture, despite generating two triangles and running two native scorer calls. That conclusion is fixture-specific.

This is an original native graph execution on real four-image matcher-owned records, **not** a full `SessionImpl` flush. The preceding finalizer virtual result `W0=1` remains test-supplied, and full original finalizer, postgraph helper `0x11ccfc`, Ceres optimizer, Android Bionic PRNG, exposure matching, and stitched pixels remain unverified in this four-image session. No private GitHub Actions or production Rust changes.

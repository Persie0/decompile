# Photo Sphere checkpoint444 — five source-native first point setup paths

## Source-native starting point

Checkpoint443 [public Playground #43158796309](https://github.com/Persie0/Playground/actions/runs/43158796309) proved six original GCam 8.8.225 ARM64 matcher-generated 128-byte pair records in one persistent four-image VM, with statuses `[0,0,0,0,2,0]`. Native source-owned 28-byte point observations were `[25,15,16,11,0,19]` (86 total), and all six native 36-byte-line vectors were empty. Original solver eligibility `0x31701c` accepted five status-zero pairs; all five ran original provider `0x3448d0` and native camera getters `0x330ebc`/`0x330eb4` against the same source-owned four-camera vector. Each accepted pair then reached `0x128da8` at the end of the original residual-dispatch fragment `0x128d84..0x128da4` using the **untouched source original CPU state**. The one status2 pair never entered the getter/dispatch stages.

Checkpoint379 previously source-executed first-point setup for **one** native 25×28-byte status-zero pair. Checkpoint444 extends that prior six-instruction segment to **all five native nonempty matcher pairs in the same four-image VM**, without synthesizing or replacing any matcher point rows.

## Implemented native continuation

Opt in with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_POINT444=1`. This implies checkpoint443 residual branch, 442 original source child camera getter, 441 native predicate and 440 original FOV copy modes, while leaving old modes unchanged.

For each of five accepted original matcher pair records, after source-original native `0x128d84..0x128da8` dispatch stops at the original 28-byte point branch, immediately continue the **same original CPU state** from native `0x128da8` to `0x128e40`. The expected exact instruction PC trace, already source-supported by checkpoint379, is:

```text
0x128da8 → 0x128dac → 0x128db0 → 0x128e38 → 0x128e3c → 0x128e40 [STOP]
```

At the last PC, original `0x128e40 BL 0x129e80` has **not** executed. Require original native `X28` to equal the first 28-byte matcher row begin address of **that pair's original nested vector**, and `X24=X25=0` for the first point's native offset/index setup. Capture the first original 28-byte row hex and compare the full vector SHA256 against the pre-callback source-native snapshot to catch any accidental row mutations. Retain the previously proven pair record/vtable, camera child and owner-header integrity invariants and finalizer native four-vector deep-copy result. Never write to original nested row storage or change native pair statuses.

The status2 pair (index 4, endpoints 1→3) remains excluded from **all** getter, residual dispatch and first-point setup execution; log it as a skipped case.

**Explicit limits:** Entry to 0x128b3c and earlier solver cursor remains a bounded ABI-controlled join, model sample-table base at `[sp+0x4c8]` remains test-supplied, original imported `sin` uses an explicit host approximation, and native point setup is STOPPED **before** loss factory `0x129e80` and numerical point residual construction. This does not execute the full `0x1287c0` Ceres optimizer, actual SessionImpl Flush, original calibrated device pixels or seam blending. Do not connect an isolated compatibility model to production PhotosphereRust based only on this result.

## Validation

Use only **public** `Persie0/Playground` Actions, with read-only exact-SHA `Persie0/decompile` checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Validate original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, native original getter/cursor/row/point setup/FOV invariants and original point rows `[25,15,16,11,0,19]`. Delete the original APK/ELF before uploading source-only JSON receipts. Private repo Actions prohibited.

## Next frontier

At `0x128e40`, investigate how the genuine original native loss factory `0x129e80` (previously characterized as `HuberLoss(35)` for explicit options selector1) receives its options selector and how original 28-byte source rows flow into the later numerical cost functor and Ceres Problem. Full source-native residual and optimizer provenance are still open.


## Source-original validation result — 12 November 2026

[Public Playground original ELF run #43287924310](https://github.com/Persie0/Playground/actions/runs/43287924310) **PASSED**, including exact original APK/ELF hashes, Python syntax, original double-`sin` import ABI scan, full four-image native matcher/graph/postgraph replay, all five new original first-point native setup traces, and original FOV copy. It executed pinned private research SHA `1f96fd46d2e577a96e599027203675086d9a4abb` via read-only public Playground checkout and deleted original APK/ELF before source-only artifacts.

Validated original ARM64 observations:

| Pair endpoints | Full-u32 native status | Original 28-byte point-row count | Native first-point setup |
| --- | ---: | ---: | --- |
| `0→1` | 0 | 25 | six PCs to `0x128e40` |
| `0→2` | 0 | 15 | six PCs to `0x128e40` |
| `1→2` | 0 | 16 | six PCs to `0x128e40` |
| `0→3` | 0 | 11 | six PCs to `0x128e40` |
| `1→3` | 2 | 0 | skipped before getter/residual/point setup |
| `2→3` | 0 | 19 | six PCs to `0x128e40` |

The source-original first-point PC sequence for **all five** eligible pairs is exactly `[0x128da8, 0x128dac, 0x128db0, 0x128e38, 0x128e3c, 0x128e40]`. At the stop before the original `0x128e40` BL, **X28 addresses the correct source-owned 28-byte first row** and **X24=X25=0**, while each full original 28-byte row-vector SHA256 remains unchanged. No point-row, pair, or original camera object mutation occurred. The native residual branch points for the five eligible pairs remain `0x128da8`; all six 36-byte vectors remain empty. The same run independently revalidated six original pair status loads with zero writes, the real original solver status predicate, **15 source-native camera getter calls**, and all four original native FOV copy helpers. One imported double `sin` is still explicitly host substituted (not original Android Bionic libm parity).

**No loss-factory body**, model numerical residual builder, Ceres optimization or complete original SessionImpl::Flush was executed. This is a bounded **source-native CPU-state continuation on test-controlled synthetic captured image pixels**, not device-level Photo Sphere equality. Next logical checkpoint: at `0x128e40`, record actual original **W0 loss selector provenance** from `0x128e3c` and, if supported by the source object stack, execute original `BL 0x129e80` before analyzing further cost-function construction. Existing checkpoint382 separately executed the native factory with **test-supplied** selector1, but did not invoke it through this six-pair native caller.

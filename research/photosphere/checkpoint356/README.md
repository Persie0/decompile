# Checkpoint 356 — Reconcile the original fresh-session camera lineage with actual AddImage ownership

Target: Google Camera 8.8.225.510547499.09, original ARM64 `liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Correction to checkpoint 355

Checkpoint 355 correctly proved the **actual** estimator AddImage caller at `0x11bef4`, but its closing sentence treated the upstream model-source at `0x10f3a4` as unresolved in all cases. That was too broad: the earlier [checkpoint217 original source-camera lineage](../checkpoint217/source-camera-lineage.json) and [checkpoint226 original camera execution](../checkpoint226/live-camera-lineage.md) already recovered the **ordinary fresh-session LinearCamera** lineage. The unresolved question applies to other runtime camera types, correction installation, restored sessions, and source execution of the *whole* chain.

## Fresh-session owner/dataflow join

1. `0x10f014..0x10f028`: fresh Init uses original `0x331344` to create a `LinearCamera` with 1600×1200 source tracking dimensions; the manager stores it at `+0x10`.
2. `0x10f118..0x10f140`: manager reads the camera and invokes virtual `+0x10`. On the fresh `LinearCamera` (vptr `0x40d540`), the RELATIVE vtable entry at `0x40d550` targets original clone `0x3315f8`. The returned camera becomes the factory's X4 at `0x10f218`, then `0x10f224 BL 0x10f310`.
3. `0x10f344` saves factory X4 in X23, `0x10f37c` stores X23 into owner `+0x10`, and **`0x10f388` reloads the same owner `+0x10` to X0**. Thus the unknown-looking X0 at checkpoint355 `0x10f39c` comes from the previously cloned source camera, not an arbitrary factory object.
4. `0x10f39c..0x10f3a8`: X0's virtual `+0x10` dispatches to original `0x3315f8` in this branch, returning the second clone as X22. At `0x10f3c4/cc` the wrapper ctor receives X3=X22. `0x11a298` stores it in session/wrapper `+0x58`.
5. `0x11bee0` loads `+0x58` as original AddImage X3, and `0x11bef4` invokes **real** estimator `0x11d570` via the proven concrete estimator vptr `0x3fdca0+0x28` (checkpoint355).
6. Original AddImage `0x11d5c4` clones that camera via `+0x10`, returning X28 at `0x11d5cc`. Its provider `+0x60` call at `0x11d7a8` forwards X28 and the 36-byte metadata. Source original provider `0x3450dc` invokes **another** virtual `+0x10` at `0x345108`, then appends the resulting child pointer to the original `provider+0x28` vector (checkpoint353). On the fresh null-correction `LinearCamera` path this is another clone with vptr `0x40d540`.
7. The real provider getter `0x3448d0` (checkpoint352) selects the already-appended child by the first signed image endpoint. Therefore, **for this fresh-session branch**, the solver's previously test-stubbed child slots resolve to actual `LinearCamera` getters:

| Solver child slot | Native ELF relative vtable target | Camera fields |
| --- | --- | --- |
| `+0x30` | `0x330ebc` | `+0x1c/+0x20`: `cx,cy` |
| `+0x28` | `0x330eb4` | `+0x0c/+0x10`: `fx,fy` |

The original slot meanings and offsets were previously confirmed in [checkpoint181](../checkpoint181/jpeg-camera-identity.md) and [solver gradient research](../../../../docs/photosphere/google-camera-photosphere-checkpoint-173-flow-stop-and-sampling.md).

**Important nuance:** the vtable above applies only if the entire path really starts from the known fresh Init `LinearCamera` with that vptr. The provider appends and getter were source-executed in prior checkpoints with synthetic model callbacks. The *conjoined* fresh-session camera clone → provider append → solver getter/child pair has **not** yet been executed end-to-end on original ARM64. The check below enforces static original opcode and ELF relocation consistency, not that missing runtime proof.

## Check / run

```bash
python research/photosphere/checkpoint356/verify_fresh_linear_child_chain.py \
  /path/to/pinned/liblightcycle.so \
  --output /tmp/checkpoint356-fresh-linear-child.json
```

The verifier rejects any unpinned ELF, pins the actual source instructions linking factory owner `+0x10` through wrapper `+0x58` and provider, and checks RELATIVE relocations for `LinearCamera` clone `+0x10`, focal `+0x28`, center `+0x30`, and resize `+0x70`. It **does not** execute original callbacks, native allocation, real registration or any image pixels.

## Remaining real parity gaps

- Integrate the original native fresh-session clone with real provider append and original solver two child getter calls **without test stubs**; preserve original `s0/s1` outputs and caller side effects.
- Trace corrected/non-null lens models and restored/imported session alternatives. Do not silently assume all sessions are linear.
- Execute nonempty residual branches, Ceres registration and actual status5→0 transitions. Validate the original matcher/RANSAC/refit and calibrated output.
- Compare physical-device input/output images and panorama pixels, including seam and blending.

Validation must run only in **public** `Persie0/Playground`, with exact-SHA pinned read-only private checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Never commit or publish original proprietary APK/ELF or native artifacts.

# Checkpoint442 — live native six-pair solver provider and camera getters

## Starting evidence

[Checkpoint441 public Playground #43151926250](https://github.com/Persie0/Playground/actions/runs/43151926250) source-executed the original GlobalFocalLength adjuster loop at `0x128b10..0x128b38` against six native-created matcher pairs, reading original full-u32 status `[0,0,0,0,2,0]`. Original `0x31701c` selected five status-zero pairs, skipped one status-two pair and exhausted on cursor 6. The pair bytes remained unchanged. Checkpoint440 separately executed original graph/postgraph (host-substituted imported double `sin`) and all four native FOV copy helpers.

Checkpoint357 [previously](../checkpoint357/README.md) resolved three relevant native callback bodies: StandardRosette indexed child method `0x3448d0` at vptr `0x40dc10+0x28`, LinearCamera center getter `0x330ebc` at vptr `0x40d540+0x30`, and LinearCamera focal getter `0x330eb4` at `0x40d540+0x28`. That checkpoint used test-supplied camera bytes; checkpoint442 does not.

## New bounded native experiment

In the same four-image original Unicorn VM, after the source graph/postgraph and six-pair native status predicate but before native FOV vector-copy:

1. Verify solver's original provider pointer `[estimator+0x70]` is precisely the second preexisting `StandardRosette` fixture and native vptr relocation targets match the three original methods.
2. Reuse the original **native-constructed and resized** `LinearCamera` (constructor `0x331344`, resize `0x3317bc`); make four independent additional child camera objects by running original **native clone method `0x3315f8`** on this same VM. The actual native-f32 focal/center data in those objects are read, not fabricated.
3. Explicitly install a **test-controlled, source ABI-compatible four-element child-pointer vector** into the previously empty StandardRosette `+0x28` owner header. This is NOT a source-run StandardRosette.Init/append; it is an **ABI join**. Its original header is restored when done.
4. On the five status-zero **original matcher-produced** pair records, run original ARM64 solver callback caller `0x128b3c..0x128b90` (bounded at `0x128d84`), including three **real original native** vtable callee bodies per pair. Record child identity, original callback entries, real float32 center/focal register bits and source sample offsets `index*32`. Sample-table memory base `[sp+0x4c8]` is explicitly test-supplied (source values are not read before stop).
5. Preserve status-two pair as a genuine solver-gated skip: **no getter calls**. Preserve original pair bytes and original camera bytes, verify native clones are immutable, and restore test-installed provider owner header and temporary stack pointer.

Original solver residual construction at `0x128d84` and beyond, original entire `0x1287c0` body, Ceres, original indexed-camera append, source-real device pipeline and actual rendered panorama are **not** established. Do not port test-owned provider vectors into production.

The probe fails closed when an original native owner is already populated or vtable/camera types do not match these exact native pins. It executes only source code plus documented test ABI setup. No synthetic status0 transition is introduced.

## Validation

Run `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_GETTERS442=1 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py`.

Only public `Persie0/Playground` GitHub Actions may run. Pin a read-only private `decompile` checkout and use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; checksum-check original APK `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, remove both original binaries before uploading source-only JSON and errors.

No PhotosphereRust production changes unless real original solver semantics are independently established.

# Photo Sphere checkpoint439 — bounded original postgraph after imported math

## Scope

Checkpoint437 verified that the exact original four-image six-pair GCam 8.8.225 ARM64 postgraph helper enters at `0x11ccfc` and stops before its pair-status loop at imported native math entry `0x3fbcb0`. Checkpoint438 adds pinned-ELF PLT relocation and original caller-ABI inspection.

This experiment optionally continues that **same** original Unicorn VM using the genuine native source-created 128-byte pair records, native graph and status values `[0,0,0,0,2,0]`, while substituting **only the previously unsupported imported libm function** with a clearly labeled host-math function. The function name is read directly from the checksum-pinned source ELF's `.plt`, `.rela.plt`, and `.dynsym`. The experiment fails closed if the ELF, target PLT slot or imported symbol does not match the explicitly supported host functions.

Only the requested imported math call is intercepted. Original GCam source instructions, graph records, pair statuses and any native model callback remain untouched by checkpoint439. The test-controlled upstream finalizer ABI join and pre-existing runtime stubs from checkpoints 395–436 remain in scope. The host math path is *not* Bionic bit parity, full Android process state, Ceres, or a full flush.

## Verification

Opt in via:

```sh
PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_LIBM439=1 \
  python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py
```

Output adds `checkpoint437_fourth_original_postgraph` with: original imported symbol, host math argument/result words and call count; native source PCs; native `0x11cf10` source status reads, `0x11cf14` status branches and `0x11cfa8` nested weight writes; before/after SHA256 per 128-byte original pair record; and all original native writes to record/status storage. If postgraph cannot return normally, the native PC and exception are recorded rather than forged as a successful result.

Run source verification only via **public** `Persie0/Playground` with SHA-pinned read-only `Persie0/decompile` checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete proprietary APK/ELF before uploading source-only receipts.

No new production PhotosphereRust behavior or claim of numerical/pixel/device parity.


## Verified public run

[Public Playground run #43103348098](https://github.com/Persie0/Playground/actions/runs/43103348098) **succeeded**. The pinned source-original import at `0x3fbcb0` is `sin` (original native call `0x11cd4c` with scalar double input in `d0`). The explicit host approximation was called **once**; the unmodified original native postgraph helper returned successfully, performed **six original full-u32 status reads**, performed **zero writes to those fields**, and retained six original native pair statuses `[0,0,0,0,2,0]`. This is six actual native source-owned matcher records, not synthetic 5/6 statuses or a simulated status-zero transition. Finalizer ABI and imported Bionic `sin` remain test-controlled, and no full Ceres or device panorama is claimed.

The next bounded [checkpoint440](../checkpoint440/README.md) observes the original zero/nonzero branch outcomes per pair and attempts the four-vector FOV ownership handoff after the skipped original solver phase.

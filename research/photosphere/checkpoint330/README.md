# Checkpoint 330 — registration entry control flow and AddImage receiver provenance

Source-original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original execution evidence

- [Public Playground run #42158102535](https://github.com/Persie0/Playground/actions/runs/42158102535) disassembled all **253** instructions from original registration function `0xf1d48–0xf213c` alongside the FOV estimator caller.
- [Public Playground run #42158409065](https://github.com/Persie0/Playground/actions/runs/42158409065) executed original registration entry through its original first virtual-method and image-count branches, with two synthetic virtual-method returns. **Nine cases and eleven exact opcode pins passed**.
- [Public Playground run #42158597214](https://github.com/Persie0/Playground/actions/runs/42158597214) disassembled the 30-instruction setup `0xf1cd0` and its `0x11c86c` model factory.
- [Public Playground run #42158873713](https://github.com/Persie0/Playground/actions/runs/42158873713) resolved the concrete factory-returned object's vtable from original ELF `.rela.dyn` RELATIVE relocations.

### Registration entry outcome

The first virtual registration call is `0xf1e04` (receiver X1 from FOV estimator's `[calibrator+0x198]`, method `+0x10`). Original `0xf1e08` checks **bit 0** of W0. On failure it enters diagnostic entry `0xf2094` without calling the image-count getter. When registration bit 0 is set, virtual `+0x20` on the image source returns image count; `0xf1e1c–0xf1e20` compares the signed count to zero.

| Controlled virtual return W0 | Controlled image count | Source branch |
| --- | --- | --- |
| 0, 2, 0x80000000 | Not called | `0xf2094` — registration failure diagnostic |
| 1, 3, 0x80000001 | 0 or −1 | `0xf20c0` — nonpositive image count diagnostic |
| 1, 0x80000001 | 1 or 2 | `0xf1e24` — start per-image processing |

The actual 32-byte synthetic output buffer remained untouched at these bounded branch stops. Execution stops at the **diagnostic entry or loop entry**, not after the full registration function, its cleanup, or any matching.

### Exact model factory → AddImage link

The setup `0xf1cd0` calls `0x11c86c` at `0xf1cfc` and writes the returned object into `[configuration + 0x10]` at `0xf1d08`. The constructor `0x11c86c` installs vptr `0x3fdca0` at original `0x11c8e0`, confirmed by original `ADRP x8, #0x3fd000` and `ADD x8,x8,#0xca0`.

The producer loop reads `[configuration+0x10]` at `0xf1ed8`, and `0xf1ef4–0xf1ef8` calls through `[vptr+0x28]`. Original ELF `R_AARCH64_RELATIVE` relocation **at `0x3fdcc8`** has addend **`0x11d570`**, in exact original FDE `0x11d570–0x11e3e4` (925 instructions).

**This method is `AlignmentEstimator::AddImage`**, as independently shown in earlier [checkpoint281](../checkpoint281/README.md), not a final status-row writer. Earlier AddImage execution evidence (e.g. [checkpoint256](../checkpoint256/README.md)) covers the native feature-extraction path but not the complete registration producer. Checkpoint330's new evidence resolves its actual caller from the FOV registration function.

The producer advances a `0x24`-byte (36-byte) per-image slot at `0xf1e54–0xf1e58` and passes `[SP+0x30] + image_offset` to `AddImage` as X4 at `0xf1ef0`. The slot's full semantic field layout is still **unknown**. Do not confuse this with the separate 128-byte pair input/output records consumed by `0x318770` and `0xf1100` (checkpoints326–329).

## Reproduction

The original APK and ELF are acquired in **public Playground** and their SHA-256 hashes checked; no proprietary executable is committed. Scripts:

```sh
python3 -m pip install capstone unicorn pyelftools
python3 research/photosphere/checkpoint330/native_original_registration_entry.py original.so --output checkpoint330-entry.json
python3 research/photosphere/checkpoint330/scan_original_factory.py original.so --output checkpoint330-factory.json
python3 research/photosphere/checkpoint330/resolve_original_writer_vtable.py original.so --output checkpoint330-vtable.json
python3 research/photosphere/checkpoint330/scan_original_finalization.py original.so --output checkpoint330-finalization.json
```

`resolve_original_writer_vtable.py` has a historical filename: it resolves the actual **AddImage** slot, NOT a final pair-record status writer.

## Finalization/camera-model update dispatch

[Public Playground run #42159425604](https://github.com/Persie0/Playground/actions/runs/42159425604)
verified two additional relocated vtable entries and their original
unwind-owned function boundaries:

| Callsite in registration | Model slot | Original method | Original ARM64 instruction count |
| --- | --- | --- | ---: |
| `0xf1f7c` | `+0x40` | `0x11e87c–0x11ec84` | 258 |
| `0xf1fc8` | `+0x48` | `0x11ec84–0x11eef4` | 156 |
| `0xf1f90` / `0xf1fb0` | `+0x50` | `0x11eef4–0x11eefc` | 2 |

The `+0x40` method is the concrete finalization path reached by the
registration producer after `AddImage`. It calls `0x122fcc` at
`0x11eaf4`, and masks W25 to bit zero in its own epilogue at
`0x11ec4c: AND W0,W25,#1`. The registration producer stores that
method's returned W0 in W22 at `0xf1f80`, and again masks W22 to
bit zero at its own `0xf206c` return.

The `+0x48` method performs further model/camera updates, calls
the same `0x122fcc` helper at `0x11edb8`, and ends with
`0x11ee8c: AND W0,W20,#1`.

These are **static disassembly / relocation observations only**:
neither original finalization method, `0x122fcc`, nor the
numerical registration solver was executed in this checkpoint.
They **do not** establish the full `+0x40` pair-result status
producer or numerical camera-FOV parity. Next trace the inputs,
outputs and callees of `0x122fcc`, including which native
128-byte record vector (if any) it owns or mutates.

## Next outstanding work

Prove the actual producer of the original `0x80`-byte records/status at `+0x40`, including upstream writers and the original camera numerical optimizer. The registration status returned by the virtual `+0x10` call is only a control-flow bit. Do not extrapolate it to downstream pair status fields. The registered image count, matching results, actual native camera model, and final device output have not been source-executed together.

The companion `PhotosphereCleanroom` checkpoint330 Rust gate model is isolated and never replaces the production calibration. All Actions validation must run in public `Persie0/Playground` with read-only source checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

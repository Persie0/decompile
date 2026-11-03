# Checkpoint 280 — original ELF relocation resolution for the component API

## Original binary and validated run

[Public Playground pinned original Google Camera 8.8.225 ARM64 relocation probe #41560984015](https://github.com/Persie0/Playground/actions/runs/41560984015) **passed**, verifying the APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Correct interpretation of checkpoint279 raw-word matches

The raw file qwords at `0x62a8` and `0x61e8` are **not runtime function-pointer slots**. They occupy byte offset **+16 within 24-byte `.rela.dyn` entries**, where an AArch64 `Elf64_Rela` record stores its `r_addend`. Both entries have `r_info_type=1027`, the AArch64 **R_AARCH64_RELATIVE** relocation type. Their `r_offset` values designate the actual destination slots in `.data.rel.ro`.

| Original function | Qword file offset (relocation addend) | `.rela.dyn` entry start | Relocation target VA in `.data.rel.ro` |
| --- | --- | --- | --- |
| `0x11ef24` image largest-component eligibility | `0x62a8` | `0x6298` | **`0x3fdd10`** |
| `0x11e3e4` image removal/cache invalidation | `0x61e8` | `0x61d8` | **`0x3fdcd0`** |

The two relocated destination slots are `0x40` bytes apart. Their shared `.data.rel.ro` neighborhood **may** represent part of a C++ vtable or dispatch table, but the relocation data alone does not identify the table start, class, caller or actual invocation stage. Checkpoint279 had correctly reported no original direct `BL/B` caller in its scanned instructions, but its description of the raw file word as a function-pointer storage location was imprecise. This checkpoint corrects that interpretation and provides the real table candidate addresses.

The research script uses **original ELF `SHT_RELA` records** to verify the byte layout and resolves each virtual relocation target through its containing `.data.rel.ro` section; it does not treat an arbitrary raw qword as a live table slot.

## Reproduction

Run only the public `Persie0/Playground` workflow with SHA-pinned private `decompile` checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No Actions are run in private repositories.

```bash
python3 research/photosphere/checkpoint280/resolve_original_component_relocations.py original.so
```

## Next step

Inspect all neighboring original `R_AARCH64_RELATIVE` entries around `0x3fdcd0` and `0x3fdd10`, locate the C++ table's initial entries and possible class-related vtable stores, and trace the actual `BLR` dispatch if possible. Do not wire the checkpoint278 Rust eligibility helper into image optimization based only on the relocations.

No original Android RNG or device calibration, seam or pixel parity is established by this static binary investigation.

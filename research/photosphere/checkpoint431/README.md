# Photo Sphere checkpoint431 — original native status field writer candidates

## Verified source results

[Public `Persie0/Playground` run #43052285190](https://github.com/Persie0/Playground/actions/runs/43052285190) passed an ELF-SHA-pinned original Google Camera 8.8.225 ARM64 disassembly, with original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The exact source commit `8043ef02c6e28f661b55be27f8d007e47ac34a90` was checked out read-only in public `Playground`. The workflow also validated the **existing genuine original four-image** source-only checkpoint430 receipt, including both [0,3] and [2,3] pair.status=0 records.

`scan_original_native_pair_status_producers.py` checks exact original ELF unwind FDEs, Capstone ARM64 instruction boundaries and known calls, and enumerates **direct STR/STUR/STP/STNP candidates using base-register offset +0x40** in four original functions:

| Original native function | ELF instructions | Direct stores to base+`0x40` |
| --- | ---: | --- |
| `0x120600` high-level matcher | 673 | **none found** |
| `0x122384` native 28-byte point-row appender | 79 | **none found** |
| `0x316e24` pair constructor | 95 | `0x316e4c` |
| `0x11d570` original outer AddImage | 925 | `0x11d6d0` |

The source-original `0x316e4c` instruction is the previously recovered **`stp w8, w1, [x0, #0x40]`** pair-initialization writer that places a status u32 and first endpoint index; prior checkpoint339 directly source-executed this constructor with **controlled synthetic** constructor arguments. The source exact callsites `0x120914 BL 0x30f860` (robust rotation estimator) and `0x120edc BL 0x122384` (28-byte native row appender) are observed inside the native high-level matcher.

## What is new and what remains unresolved

The original four-image matcher-owned records are **status 0** at original high-level return, not status 5. No direct base+`0x40` status write was found **within the high-level matcher's 673 source ARM64 instructions** or the 79-instruction native row appender. This narrows the possible source of status zero toward initialization, other helpers, or a write through an alias/different offset.

**Crucial caution:** A static store at offset +0x40 does not necessarily target the 128-byte *accepted matcher* pair record. The outer AddImage `0x11d6d0` store's receiver identity is not proven and should not be labeled a pair-status update. Even the constructor's status value depends on **actual source registers for that invocation**, which have not been traced in the same accepted fourth-image session as its later high-level records. This run does **not** identify a native status5→status0 transition, a store of the literal value 0, or a real finalizer/Ceres solve.

## Next bounded execution

On the same original four-image VM used for checkpoints 423–426, hook the actual native accepted pair-owner field at `owner+0x40` as soon as it becomes known, then inspect the original dynamic writes and original store-instruction PCs, *without modifying native memory*. If the field was initialized before first observed row append, capture an earlier owner/ABI boundary and rerun without a guessed status. A full-session finalizer handoff and original numerical global optimization remain later targets.

Original source APK/ELF are deleted before archive, and all GitHub Actions run **only in public `Persie0/Playground`** with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` for SHA-pinned read-only private source checkout. No production Rust changes, no real Bionic PRNG parity, no device panorama pixel parity.

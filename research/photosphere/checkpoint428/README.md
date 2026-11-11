# Photo Sphere checkpoint428 — original final-session dispatch into GlobalFocalLength

## Pinned source validation

[Public Playground original ELF scan #43048962417](https://github.com/Persie0/Playground/actions/runs/43048962417) passed source commit `26a7cac72970098084ffb5edd20bbb6600b96987` and exact original Google Camera 8.8.225 APK/ELF hashes. The pinned source-only static scanner is `scan_original_final_session_dispatch.py`. It reads original ELF relative relocations, original unwind FDEs and ARM64 instructions. The proprietary APK and ELF were deleted before the public run uploaded numeric JSON. **No private repository GitHub Actions** were run.

## Verified static chain

| Stage | Original address or source evidence |
| --- | --- |
| SessionImpl final/flush method | `0x11b5f4–0x11bbc0` original FDE |
| SessionImpl vtable final/flush target | One original relocation to `0x11b5f4` in its vtable region |
| Candidate SessionImpl finalizer dispatch | `0x11b7bc` BLR near original virtual +`0x40` load |
| Estimator vptr | `0x3fdca0` |
| Estimator finalizer virtual slot | `[0x3fdca0+0x40] → 0x11e87c` source `R_AARCH64_RELATIVE` |
| Original finalizer to optimizer | `0x11eaf4 BL 0x122fcc` |
| Original `0x122fcc` solver wrapper | original ELF function and `0x123020 BLR X8` |
| Concrete global-focal adjuster vptr | `0x3fdf88`, method `+0x18` relocated to `0x1287c0` |

The scanner finds **27 indirect BLR calls** in the full original SessionImpl flush FDE, but just **one** candidate where the preceding local instruction window loads virtual slot `+0x40`: **`0x11b7bc`**. It does *not* yet prove that the receiver at this specific indirect call points to the concrete estimator `0x3fdca0`; the source load/receiver provenance should be verified next. The downstream original estimator finalizer, wrapper and concrete solver method are independently source-verified by original ELF relocations and five opcode pins.

Earlier checkpoint330 and checkpoint348 independently mapped these later nodes and source calls. Checkpoint428's new contribution is narrowing the actual **session final/flush** indirect callsite inside `0x11b5f4` from the original pinned ELF, rather than assuming the optimizer is entered during every incremental AddImage. The accepted fourth-image graph from checkpoint426/427 exited `AddImage` normally; global Ceres did **not** execute during that bounded source test.

## Limitations and next target

This is STATIC source code / relocation evidence. It is not execution of `SessionImpl::Finish`, the complete `0x11e87c` native finalizer, `0x1287c0` Ceres, the device's actual sampler, or final panorama pixels. It cannot establish that the session flush reaches this specific candidate for every image sequence.

Next research checkpoint should inspect original `0x11b7bc` receiver-register producer and verify the estimator pointer from SessionImpl `+0x48` and its dynamic vptr. Only after the source caller identity is established should native final/flush execution or production parity changes be attempted. Keep private code checkouts read-only and all Actions in public Playground.

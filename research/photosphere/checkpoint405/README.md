# Photo Sphere checkpoint405 — original ARM64 graph bitset exit and actual constructor address

## Pinned original evidence

- Google Camera 8.8.225 ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- [Public original three-image source run #42921008612](https://github.com/Persie0/Playground/actions/runs/42921008612) established two source graph pairs 0↔2 and 1↔2, a native tree candidate/guard, three original C++ owner objects and an original AddImage return via `0x11e014`. Neither second nor third AddImage in this controlled fixture entered a new relative-pair constructor.
- [Public original static disassembly #42923017429](https://github.com/Persie0/Playground/actions/runs/42923017429) verified the original ELF bytes for the graph-decision instructions without another long native replay.

## New branch-predicate research

`original_postlink_branch_static.py` uses `pyelftools` to map original native ELF virtual addresses to exact file offsets, checks the full window `0x11db50..0x11e050` (320 ARM64 instructions), and disassembles via Capstone. It fails closed unless the original pinned SHA and the archived prior original VM source receipt match.

Key original machine instructions:

| PC | Original instruction | Role |
|---|---|---|
| `0x11dd44` | `cmp w21, #2` | Current native image index threshold |
| `0x11dd48` | `b.lo #0x11e014` | Native early exit when index is below 2 on this path |
| `0x11dd54` | `ldr x8, [x8, x9]` | Source-native bitset word load |
| `0x11dd58` | `mov w9, #1` | One-bit mask base |
| `0x11dd5c` | `lsl x9, x9, x26` | Dynamic mask shift by source native candidate index |
| `0x11dd60` | `and x8, x8, x9` | Source native bitset test |
| `0x11dd64` | `cbnz x8, #0x11e014` | Exit when the selected source bit is set |
| `0x11de1c` | `movi d0, #0` | **Not** a constructor call; previous label was incorrect |
| `0x11de34` | `bl #0x316e24` | **Actual** native relative-pair constructor callsite |
| `0x11e014` | `add x8, x27, #0x10` | Original native function epilogue path |

The *original executed* third-frame source receipt contains **`x8=0x2`, `x9=0x2`** at original `0x11dd64`, with native index `w21=2`. The native `cbnz` therefore takes the `0x11e014` exit. This ties the actual native branch condition to the actual previous source-observed path, **without writing host-generated flags to the original emulator**. The original second-frame source receipt, with native `w21=1`, also took the exit path, but its full bitset gate was not reached.

**Crucial scope:** Static disassembly shows that **clearing** the tested bit would avoid *this particular exit*, not that it would necessarily reach `0x11de34`: later guards and graph topology checks can still exit. No alternative source fixture with that bit cleared was executed by checkpoint405. No original native constructor, global pose optimizer, Ceres, camera calibration, exposure matching, seam processing or output pixel parity is claimed.

## Validation

Run the static source script with the original pinned ELF and archived source-only JSON receipt in the **public** `Persie0/Playground` runner. Compare exact ARM64 opcode words, source bitset register observations, and original 0x11e014 return in one grouped Rust differential via `PHOTOSPHERE_405_STATIC_JSON` and `PHOTOSPHERE_403_NATIVE_JSON`. Do not run private-repository GitHub Actions; use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` for read-only checkouts. Delete APK and ELF before artifact archive.

**Verified:** [Public Playground run #42924057419](https://github.com/Persie0/Playground/actions/runs/42924057419) passed pinned original APK/ELF checksum, exact original ARM64 disassembly, the source-native bitset/conditional branch comparison against the previously archived original execution, and **all 12 grouped Rust test suites**. Source native masked x8=x9=0x2 at original 0x11dd64, so the original branch exits to 0x11e014. Original actual native constructor BL is at 0x11de34. Proprietary source APK and ELF deleted before archiving. No private Actions.

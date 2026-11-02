# Checkpoint 279 — locate original largest-component eligibility caller references

## Verified original binary scan

[Public Playground pinned original GCam ELF run #41466201224](https://github.com/Persie0/Playground/actions/runs/41466201224) **passed**. It scanned **all aligned AArch64 BL/B immediate encodings** in the original Google Camera 8.8.225 `liblightcycle.so`, plus exact eight-byte little-endian data references to these target function addresses.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. Original ELF SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Results

| Native ARM64 target | Direct BL source PCs | Exact 64-bit pointer-word file offsets |
| --- | --- | --- |
| `0x11ef24` — per-image largest-component eligibility | **none** | **`0x62a8`** |
| `0x1252d4` — component cache builder | `0x11ef68` | none |
| `0x11e3e4` — image-removal/cache invalidation entry | **none** | **`0x61e8`** |
| `0x122dbc` — one directed image-graph neighbor insertion | `0x11dba4`, `0x11dbb0` | none |

No direct unconditional `B` references to these four original functions were found by the scan.

**Interpretation:** the original eligibility function `0x11ef24` is **not directly called by any static BL/B immediate** found in this ELF; its address is stored in a 64-bit data word at file offset `0x62a8`. That is consistent with virtual dispatch or an indirect function table, but the scan by itself **does not prove a particular class/vtable offset, caller, or session stage**. The same pattern applies to the removal/cache invalidation entry at raw `0x11e3e4`, whose function pointer is present at file offset `0x61e8`.

The component-builder direct call `0x11ef68 → 0x1252d4` and both reciprocal pair-link calls `0x11dba4/0x11dbb0 → 0x122dbc` confirm earlier original disassembly and executed synthetic-graph runs.

The previous [checkpoint278 native execution](../checkpoint278/README.md) verified all tied-largest original eligibility results **when the function is invoked directly on controlled graph fixtures**. This checkpoint asks how real session code reaches it; it does **not** establish that part yet. Therefore `PhotosphereCleanroom`'s checkpoint278 Rust helper remains intentionally isolated from pose optimization or image output filtering.

## Next research

Identify the containing ELF section and parent function-table region around file offsets `0x62a8` and `0x61e8`, then trace original loads of those tables to indirect `BLR` callsites. Cross-check the original session invocation stage before wiring the Rust helper into runtime output eligibility.

## Limitations

The scanner detects *direct 26-bit AArch64 branch immediates* and exact *unrelocated 64-bit file words* only; it does **not** find all indirect calls, GOT relocations, ADRP+ADD materialization, runtime-transformed function pointers, or imported symbol calls. These are **static original-binary results**, not evidence of component filtering being executed during the two-image AddImage run.

No private-repository Actions were executed. Real Android RNG, camera correction/calibration, seamless panorama output and device pixels remain unverified.

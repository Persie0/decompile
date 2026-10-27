# Original native camera constructor and correction branch

> **Correction:** The provider interpretation below is superseded by the
> [live registration handoff trace](live-registration-handoff.md). `0x31a6bc`
> is a storage helper; `0x3440ec` obtains an image count and repeatedly clones
> one camera prototype to build a `StandardRosette`. It does not enumerate an
> opaque lens-correction provider. The remaining live correction-state and host
> integration gaps are described in the linked trace.

Inspected `/workspace/scratch/a2ee55373e22/decompile189/research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (stripped AArch64 ELF). The focused Capstone script and captured disassembly are in this directory. No native or application sources were changed; no Unicorn camera/renderer probe was run.

The strongest exact evidence is the camera object layout/control flow:

- At `0x331344`, the constructor writes zero to `[x0+0x30]` (`str xzr, [x0,#0x30]` at `0x33134c`), clears fields at offsets `0xc`, `0x14`, `0x1c`, stores the vtable at `[x0]`, then branches to initializer `0x331118` (`0x331364`).
- Initializer `0x331118` stores FOV/dimensions and computes the linear intrinsics. After the focal update call at `0x331204`, it loads `[x19+0x30]` at `0x331208` and branches around correction handling when null (`cbz x0, 0x331230` at `0x33120c`). Only a non-null pointer reaches an indirect callback through that object’s vtable slot `+0x18` (`blr x8` at `0x33122c`), passed the width/height pair and the intrinsics address. Thus the operative predicate for this initializer's correction hook is exactly `object[0x30] != 0`, not FOV, image dimensions, or a camera name.
- The checkpoint218 probe asserts constructor-produced `[obj+0x30] == 0` and exercises clone/resize/projection for that state. It does not exercise a non-null correction pointer.

There is a production-looking caller path, but it shows why constructor evidence alone is insufficient to select the no-correction model:

- A direct call to `0x331344` occurs at `0x31a750`. Immediately before it, the function at `0x31a6bc` obtains dimensions from a virtual provider result (`ldp w21,w2,[x8,#8]` at `0x31a748`) and passes an FOV in `s8` (`fmov s0,s8` at `0x31a740`).
- Immediately after constructing the null-pointer object, the caller invokes `0x3440ec` at `0x31a764`, passing the constructed camera, a local collection at `sp+0x50`, and another virtual provider object. `0x3440ec` calls provider vtable slot `+0x20` (`blr x8` at `0x344118`) to obtain a count; if nonzero, it enumerates entries with more indirect calls (`0x344268`, `0x34435c`, `0x344384`) and passes the resulting list/provider to wrapper/build routine `0x343e74` (`0x3441ac`). The returned object is saved at `[x20]` and a further virtual call at vtable slot `+0x40` runs at `0x31a790`.
- This sequence establishes that a native linear object starts as no-correction, but can be incorporated into a later provider/list/wrapper stage. The ELF is stripped; these indirect interfaces do not identify the semantic meaning of the provider's count/items, and I cannot safely label them a lens-correction selector or equate nonzero count with a corrected camera. Nor does `0x331344` itself reveal whether a downstream wrapper changes rendering semantics.

Exact evidence needed before a Rust production selection change:

1. Identify, from caller data provenance or dynamically observed valid sessions, what the `0x31a6bc` provider and the `0x3440ec` count/items represent, including whether they supply optical correction, and whether/where those values are attached to the source camera.
2. Trace the returned object from `0x3440ec` through vtable `+0x40` and into the actual source pixel mapper/render path; establish whether the null-correction `0x331118` branch remains the selected rendering path or is wrapped/replaced.
3. Establish the factory predicate that selects `0x331344` versus any other camera constructor/model and the relation of that predicate to per-image calibration/session metadata. The constructor itself unconditionally sets null, so its behavior cannot stand in for factory selection.

Consequently, the safe checkpoint219 conclusion is narrower than “native chooses no correction”: `0x331344` constructs a null correction slot, and `0x331118` skips one correction callback exactly when that slot is null. The production-looking caller then composes that object with an opaque virtual provider. The no-correction branch has been reconstructed; the factory/renderer selection contract remains unproven.

## Probe/script scope

`trace.py` scans `.text` for direct BL references to camera constructor/initializer/clone/resize/project/unproject addresses and prints local windows. `regions.py` prints constructor and initializer windows; `more.py` prints the factory/wrapper path. They use pyelftools and Capstone from `/tmp/gcam218-python`. `disasm.txt`, `regions.txt`, and `more.txt` preserve the resulting instruction evidence. No full or large probe was run.

## Retained reproduction

Scripts are adapted to find the private research/native/liblightcycle.so by default or accept its path as argv[1]. Run with pyelftools 0.33 and Capstone 5.0.9. Regions/more reuse the trace setup. The checked-in text files are the original captured disassembly. The broad offset-store scan is a navigation helper, not semantic proof about every object with a field at offset 0x30.

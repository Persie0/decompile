# AddImage vtable target: bounded native follow-up

Artifact: `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Addresses below are ELF virtual addresses from Capstone disassembly. This note resolves the `AddImage` JNI indirect call and inspects its direct target; it does not repeat the Java argument trace.

## Receiver and slot resolution

At JNI `AddImage` (`0xef720`), the outer receiver is loaded from the global cell at `0x4170d0`: `0xef778` forms GOT address `0x412030`, `0xef784` loads the relocated cell pointer (`0x4170d0`), and `0xef788` loads the receiver from that cell. `0xef78c` then loads the receiver's vptr, and `0xef790` loads vtable slot `+0x18`; `blr x9` at `0xef798` invokes it. (The `0xef794` instruction itself is `add x8,sp,#8`, preparing the output-string reference.)

The reset path stores the newly returned outer object into the same cell: `0xed928-0xed938` loads the `0x412030` relocation, obtains `0x4170d0`, and stores the returned object there. The capture/finalization path also reads and clears that cell at `0xee3f4-0xee400` and invokes its virtual slot `+0x98`. This ties AddImage's receiver to the current Reset-created owner rather than an unrelated static object.

The Reset-created object's vptr is `0x3fd478`; this is established where constructor/function `0x10f310` stores `0x3fd478` at object offset zero (`0x10f358-0x10f374`). The RELATIVE relocation entries for that table are:

| Vtable address | Slot | Target |
| --- | ---: | ---: |
| `0x3fd478` | `+0x00` | `0x10f588` |
| `0x3fd480` | `+0x08` | `0x10f614` |
| `0x3fd488` | `+0x10` | `0x10f6a0` |
| `0x3fd490` | `+0x18` | `0x10f6c8` |

Therefore normal JNI `AddImage` calls `0x10f6c8` on this owner, passing the nine-float transform pointer in `x1` and the output-string reference in `x8` (per `0xef77c-0xef798`).

## What target `0x10f6c8` does, and what remains unresolved

The target operates on existing owner members. It loads an existing child pointer from owner offset `+0x38` (`0x10f6f0`), queries that child through virtual slots `+0x50` and `+0x80` (`0x10f6f8-0x10f714`), then calls child slot `+0x40` with the output-string reference (`0x10f718-0x10f728`) and child slot `+0x10` with the output reference plus the nine-float transform (`0x10f72c-0x10f740`). If the queried state is false, it derives a flag from the transform's three vector components (`0x10f748-0x10f77c`). It then loads another pre-existing owner member at `+0x40` and calls that object's vtable slot `+0x48` with the same transform (`0x10f780-0x10f790`), followed by helper `0x110310` on the owner (`0x10f794-0x10f798`). There is no direct constructor call in this target, and no width/height or JPEG byte input appears in its direct call sequence.

This resolves the AddImage outer vtable dispatch and shows that its direct target updates/queries already-held objects using the returned transform/path. It does **not** establish the transitive behavior of the dynamically dispatched child methods at `0x10f6fc`, `0x10f710`, `0x10f724`, `0x10f73c`, or the member `+0x40` slot at `0x10f78c`; those can be implementation-dependent virtual targets. Consequently, there is no evidence here that the normal AddImage target constructs a per-JPEG source camera or reads JPEG dimensions. Whether one is created or associated deeper in the delegated methods remains unresolved. This is consistent with the JNI signature: AddImage receives the ProcessFrame float array, while the later Java JPEG callback writes bytes to the returned path.

The direct `0xf1d48` JPEG-registration routine remains a separate calibration path: its caller chain is confined to `CalibrateFieldOfViewDeg` and is not the `0xef720` → `0x10f6c8` AddImage dispatch.

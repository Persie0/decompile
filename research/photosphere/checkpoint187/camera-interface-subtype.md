# Mode-2 render camera subtype dispatch (checkpoint 187)

Target: `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Addresses are ELF virtual addresses. `camera-interface-subtype.py` verifies the joins and writes `camera-interface-subtype.json` with the relevant disassembly and vtable slots.

The queue worker `0x11976c` loads a polymorphic pointer from its work item at `+0x20` (`0x119870`) and passes it as argument 3 to its renderer virtual `+0x10` (`0x119b08–0x119b34`). Renderer method `0x11a0e8` loads a separate pair from its argument 1 (`ldp x21,x26,[x1]` at `0x11a100`), then invokes argument 3's virtual `+0x10` (`x3` at `0x11a108–0x11a12c`). The result becomes argument 4 to render factory `0x31c618` (`0x11a130–0x11a140`); the pair loaded from argument 1 is passed separately as factory arguments 1 and 2. In the mode-2 factory branch, factory argument 4 receives another virtual `+0x10` call (`0x31c6ec–0x31c6f8`), then that returned object's virtual `+0x68` is called with width from config `+0x38` (`0x31c704–0x31c70c`). The configured result goes to `DirectPixelMapper` constructor `0x33f3e0` (`0x31c710–0x31c718`). These are two distinct indirect `+0x10` calls on two different objects.

The verified `CameraModel` candidates each implement virtual `+0x10` as a heap-allocated clone that installs the same class vtable, and virtual `+0x68` as that model's width/configuration operation:

| RTTI class | vtable address point | `+0x10` clone | `+0x68` configure |
|---|---:|---:|---:|
| `LinearCamera` | `0x40d540` | `0x3315f8` | `0x331690` |
| `FisheyeCamera` | `0x40d480` | `0x330acc` | `0x330b40` |
| `EquirectCamera` | `0x40d3c8` | `0x330638` | `0x330668` |
| `RotatedVerticalEquirectCamera` | `0x40cdb8` | `0x31b25c` | `0x31b28c` |

The four candidate vtables establish that these `CameraModel` implementations use virtual `+0x10` for same-class heap clones and `+0x68` for model-specific width/configuration. They do not establish that either receiver in this queue path has one of those vtables. The exact dynamic type of the work-item `+0x20` receiver, the factory's arg4 receiver, and the configured return remain unresolved; no exact camera class can be inferred from this candidate list. A runtime vptr observation or a complete constructor-to-work-item/provider ownership join is needed.

This also corrects the checkpoint 183 sentence that describes `0x11a108–0x11a12c` as cloning the supplied progress updater. The call there is on renderer argument 3, sourced from queue work-item `+0x20`; the pair loaded from renderer argument 1 is a different object pair and is forwarded as factory arguments 1 and 2. The earlier assignment of the x3 object to `RangeProgressUpdater` was not established by that trace and is superseded for this callsite. This correction does not change the separately verified low/high child updater ownership in checkpoint 186.

## Verification

Run `python3 research/photosphere/checkpoint187/camera-interface-subtype.py`. It checks the pinned ELF hash, queue-to-renderer argument forwarding, mode-2 clone/configuration calls, RTTI strings, and the `+0x10`/`+0x68` relocations for each candidate. The result is static evidence; this probe does not run the native library or inspect runtime objects.

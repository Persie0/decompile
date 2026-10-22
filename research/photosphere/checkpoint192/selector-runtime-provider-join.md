# Active Photo Sphere selector provider join

This checkpoint closes the ordinary mode-0 path from Photo Sphere reset through the output-camera selector factory. It is pinned to `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The `ResetForPhotoSphereCapture` JNI path at `0xedb8c` calls common reset `0xed84c` with mode 0 (`0xedc58–0xedc60`). The provider pointer lives at `0x4170c8` through GOT slot `0x412010`. Its lazy initializer at `0xeda20` calls factory `0x10efd0` when the slot is empty and stores the returned object at `0xeda90`. That factory installs vptr `0x3fd408`; its RTTI identifies `SessionManagerImpl`, and its vtable `+0x10` resolves to `0x10f0fc`.

Common reset calls that provider's `+0x10`; the result is stored at `0x4170d0` through GOT slot `0x412030` (`0xed924–0xed938`). On the mode-0 path, `SessionManagerImpl::+0x10` dispatches its selector switch through the mode-0 case at `0x10f16c`, then calls `0x10f310`. That builder factory installs vptr `0x3fd478`, whose RTTI identifies `CaptureSessionBuilderImpl`. It stores the `SessionImpl` returned by `0x11a204` at builder `+0x38`.

FinishCapture reads the active global, then calls builder `+0x98`; its vtable entry `0x1100fc` returns `[builder+0x38]`, the `SessionImpl`. The subsequent `SessionImpl +0x70` resolves through vtable `0x3fdb10` to `0x11be20`, which returns the low 32 bits of `[session+8]`. The session constructor copies the packed mode/width argument into that field. Helper `0x1188b8` packs the original mode into the low word and 320 into the high word, so ordinary reset mode 0 yields selector value 0. FinishCapture passes that returned value by address as argument 0 to projection factory `0x1189d8`. Selector 0 enters case `0x118a0c` and calls constructor `0x3305bc`, the equirectangular camera path.

The join uses the actual builder `+0x98` vtable entry. `SessionImpl +0x98` still resolves to non-executable data and is not extended into a method. Helper `0xed9c8` is an unrelated string-construction wrapper, not the provider initializer or active-selector producer.

A separate caller supplies mode 5 to the same process-global producer. The static mode-0 flow is therefore established, but runtime execution was not sampled to prove no later path overwrites the global before a particular FinishCapture. The constructor-installed types and exact selector value are static evidence; no runtime vptr or rendered capture was sampled.

Run `python3 selector-runtime-provider-join.py` to verify the pinned digest, RTTI, vtable relocations, selected instructions, mode packing, and factory branch. The compact result is in [selector-runtime-provider-join.json](selector-runtime-provider-join.json).

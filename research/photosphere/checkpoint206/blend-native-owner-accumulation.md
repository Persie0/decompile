# Checkpoint 206: native builder-owner accumulation attempt

## Result

The checkpoint188 source-pyramid builder can be run twice in one Unicorn instance, producing two independently initialized 0x88-byte native owners from different input ramps. Both builder runs complete without error. Passing these owners to the original `0x323f2c` entry still does not yield a valid accumulator fixture: execution reaches the shared cleanup tail and then branches to PC 0 (`UC_ERR_EXCEPTION`) before any of the weighted update PCs (`0x324f80`, `0x324fa8`, `0x324fe0`) execute.

The runtime owner snapshots identify the incompatibility. The builder fills its `+0x10` and `+0x28` per-level vectors, but its `+0x40` and `+0x58` vectors contain only zero pointers and its 24-byte `+0x70` records are all zero. The accumulation routine's selector path expects initialized selected-plane state and per-level views in that owner region. Thus the builder's 0x88-byte layout is not sufficient by itself to create the blend-worker state, despite matching the selector stride. The synthetic mask vector was constructed from valid native grayscale wrappers with the builder's exact pyramid dimensions and all-255 pixels; it does not fill those absent state vectors.

The attempt also accounts for selector addressing: with selector 1, the parent argument is offset so `parent + 1*0x88 + 0x50` lands on the second builder owner. That adjustment does not change the failure. The trace contains only the `0x323f2c` entry marker and then runs through `0x3251f0`, `0x3b57fc`, `0x3d28dc`, `0x3ec068`, and `0x3f45dc–0x3fbb10` before PC 0. None of the signed-pixel update markers is reached.

## Reproduction

```sh
PYTHONPATH=/tmp/gcam206-python python3 decompile189/research/photosphere/checkpoint206/blend-native-owner-accumulation-probe.py
```

The script reuses the original checkpoint188 builder source and pinned ELF, runs it twice with distinct source ramps, builds an all-255 mask vector with matching per-level dimensions, then enters the original `0x323f2c` function. Its JSON output is in [blend-native-owner-accumulation-probe.json](blend-native-owner-accumulation-probe.json). The prior channel-join fixture remains in [blend-channel-join-probe.py](blend-channel-join-probe.py).

## Remaining boundary

This closes the bounded builder-reuse attempt and gives a concrete blocker: the source-pyramid owner is not the initialized per-channel blend state consumed by `0x323f2c`; the missing `+0x40`, `+0x58`, and `+0x70` records need to be produced by upstream blend-worker setup, including its mask preparation and view construction. A production RGB replacement is still unsafe until a real worker invocation or an equivalent native fixture captures the signed planes at collapse entry. The existing static call-chain and byte-join findings remain useful, but this attempt adds no dynamic accumulation evidence.

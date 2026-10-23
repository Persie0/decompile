# Checkpoint 206: native builder-owner accumulation attempt

**Correction from checkpoint207:** the owner offset, store direction and unit-gain conclusions below are superseded where indicated. Complete original builder/accumulation/collapse calls now succeed; the selected canvas receives contributions and s9 can change. See [checkpoint207](../../../docs/photosphere/google-camera-photosphere-checkpoint-207-retained-flow-and-blend-owner.md).

## Result

The checkpoint188 source-pyramid builder can be run twice in one Unicorn instance, producing two independently initialized 0x88-byte native owners from different input ramps. Both builder runs complete without error. Passing these owners to the original `0x323f2c` entry still does not yield a valid accumulator fixture: execution reaches the shared cleanup tail and then branches to PC 0 (`UC_ERR_EXCEPTION`) before any of the weighted update PCs (`0x324f80`, `0x324fa8`, `0x324fe0`) execute.

The checkpoint206 owner snapshots have zero origin/phase pairs at+0x40/+0x58 and zero scratch records at+0x70. Checkpoint207 shows those are valid for its zero-origin calls. They did not cause the failure; the selected-owner pointer was wrong.

The old probe did not correctly account for selector addressing. Selector1 chooses parent+0x88+0x50=parent+0xd8, but the old parent-base calculation subtracted another0x50. It therefore selected a record0x50 too early and took the level-count assertion at0x3251f0. Checkpoint207 fixes that argument and reaches signed/byte stores and normal collapse. The original failed trace remains historical evidence of this harness error.

## Reproduction

```sh
PYTHONPATH=/tmp/gcam206-python python3 decompile189/research/photosphere/checkpoint206/blend-native-owner-accumulation-probe.py
```

The script reuses the original checkpoint188 builder source and pinned ELF, runs it twice with distinct source ramps, builds an all-255 mask vector with matching per-level dimensions, then enters the original `0x323f2c` function. Its JSON output is in [blend-native-owner-accumulation-probe.json](blend-native-owner-accumulation-probe.json). The prior channel-join fixture remains in [blend-channel-join-probe.py](blend-channel-join-probe.py).

## Remaining boundary

The checkpoint206 missing-owner-state blocker is retracted. Checkpoint207 runs complete original accumulation and collapse with these builder owners and records source-unchanged/canvas-changed planes. Real origins, seam-mask generation, actual contrast configuration, chroma footprints and whole renderer integration remain open; the live RGB renderer is not replaced on this bounded result alone.
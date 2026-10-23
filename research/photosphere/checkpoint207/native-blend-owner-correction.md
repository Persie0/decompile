# Whole source-builder → accumulator → collapse, and a corrected failure diagnosis

Original ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint206's owner-reuse probe contains an argument-addressing bug. Original `0x323f2c` selects a channel owner at `parent + selector*0x88 + 0x50`. For selector1 the offset is `0xd8`. The probe instead subtracted `0xd8 + 0x50` when constructing the parent base, leaving the selected owner 0x50 before the intended object. Its path to `0x3251f0` is the level-count equality assertion at `0x323f84..0x323f88`, not evidence that source-builder owners require nonzero region records before use.

The corrected experiment retains two original `0x3297ec` builder runs, their original 0x88-byte source-pyramid owners, padded masks and original `0x323f2c` execution. It succeeds with origin/phase vectors at +0x40/+0x58 containing zero pairs and the +0x70 scratch records also zero. Those zero fields are valid in this zero-origin example; the previous claim that they themselves blocked accumulation is superseded.

The original call adds source-context data into the selected parent canvas. The source owner remains unchanged; the canvas byte and signed planes change. This corrects the earlier mask-to-plane direction interpretation in checkpoint201/206, which described stores as going into the source context. Direct snapshots now establish direction without relying on register naming.

Three complete calls are retained, each with 9×7 byte bases and three level slots:

| Parent +0x10 | Mask byte | Changed canvas samples by level 0/1/2 | Observed masked i16 stores |
| --- | --- | --- | --- |
| 0 | 1 | 62 / 20 / 9 | 0 |
| 2 | 1 | 62 / 20 / 9 | 20 at0x324fe0 |
| 2 | 0 | 0 / 0 / 9 | 0 |

The coarsest tested level follows an unmasked branch even with zero mask; this is not a claim that zero masks suppress all pyramid contributions. The parent+0x10 field is the contrast_matching_levels_ count, already identified by the original assertion and constructor/factory trace in checkpoints75/78/87. The factory derives enabled ? min(pyramid_levels-1,configured_cap) : 0; no universal session default of2 is proved. The tiny fixture retains gain1 because it cannot reach the native sample-count threshold. The earlier checkpoint206 conclusion that s9 never changes is false: see native-blend-contrast-findings.md for the larger complete-call traces.

After each accumulation, original normal collapse `0x32b348` runs on that same canvas owner and returns a reconstructed 9×7 byte plane. Only the known final cleanup call at0x32b42c is bypassed, in addition to checkpoint188's allocation/image-storage plumbing; pyramid reducers, residuals, accumulation and inverse math are original instructions. The JSON records before/after planes, store counts, unchanged source storage, errors, return PCs and collapsed rows.

Reproduce with `PYTHONPATH=/tmp/gcam207-python python3 native_blend_owner_retry.py 0 1`, then `2 1` and `2 0`. The probe reuses the persisted checkpoint188 builder harness. It does not invoke a whole panorama renderer or establish source origins beyond this zero-origin example, true seam-mask provenance, chroma footprints, full color integration, actual session contrast settings or output encoding. Larger numerical contrast-gain cases are recorded separately. No live RGB renderer replacement follows from this bounded result.

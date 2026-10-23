# Native contrast gain is active in complete accumulation calls

Original ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint206's claim that both s8 and s9 stay at one throughout `0x323f2c` is superseded. They initialize to one at `0x323fc8/0x323fd0`, but original `0x3250e4` divides two median coefficients into s9, and `0x325118` participates in clamping it to `[1,2.5]`. The s8 denominator baseline remains one. The complete original-call fixtures below execute this estimator, both weighted byte/signed paths, and normal collapse without substituting image arithmetic.

## Eligibility and update

The collector uses a seven-pixel neighborhood. Original `0x325004..0x325098` selects each middle absolute signed coefficient with `0x328800`. It does not average the two central values. The ratio update needs positive medians and at least256 halfwords in each eligible sample vector: both byte-length checks compare against `0x1ff` at `0x3250b0` and `0x3250d0`. Original `0x3250e4` evaluates the second median divided by the first in f32. Original `0x325100..0x325118` clamps the carried gain to1 through2.5.

A9×7 fixture cannot supply256 eligible samples. A large all-one mask supplies no samples for the second vector; a single vertical split supplies only129 there in this corpus. Those fixtures retaining one are not evidence that the gain estimator is unused. Alternating eight-column mask bands supply both vectors. Each mask level is filled independently as a controlled input; this does not reconstruct production seam-mask generation.

## Complete original-call cases

All cases use129×97 source planes, three pyramid slots, contrast-level count2, and nonzero mask bytes1. The inputs share a deterministic phase with separately controlled contrast amplitudes. Labels describe input amplitude choices, not the eventual ratio. All builder, accumulation and collapse calls return to the stop address; no memory exception is observed. The source owner remains unchanged.

| Input / mask | Eligible counts | Median pair | Ratio before clamp | Carried gain / f32 little-endian bytes |
| --- | --- | --- | --- | --- |
| gain3 / full |2537 /0 |316 /0 |not updated |1 / `0000803f` |
| gainthird / split |1290 /129 |1073 /318 |not updated |1 / `0000803f` |
| gain2 / stripes |1290 /903 |318 /758 |2.3836476802825928 |2.3836476802825928 / `af8d1840` |
| gain3 / stripes |1290 /903 |318 /1071 |3.367924451828003 |2.5 / `00002040` |
| gainthird / stripes |1290 /903 |1080 /314 |0.2907407283782959 |1 / `0000803f` |

The non-unit carried values are observed at both `0x324f80` and `0x324620`, connecting the estimator to signed16 and signed-byte accumulation. Each large JSON retains before/after plane hashes, changed-sample counts, byte arithmetic examples, coefficient medians/counts, gain bits, store counts and collapsed output hash. Small JSON files retain complete planes. Gain3's upper clamp and gainthird's lower clamp execute within complete calls, not detached arithmetic blocks.

The parent `+0x10` field is `contrast_matching_levels_`, recovered previously in checkpoints75/78/87 and reconfirmed in the raw constructor at `0x31f19c` (fourth argument). The factory uses `enabled ? min(pyramid_levels-1,configured_cap) : 0` and shares the threshold with mask feathering. Actual capture settings are still unknown.

## Reproduction and port boundary

Run `PYTHONPATH=/tmp/gcam207-python python3 native_blend_owner_retry.py 2 1 129 97 gain2 stripes`, then replace gain2 with gain3 and gainthird. The same script also reproduces full/split masks and the original three small examples. It uses checkpoint188's pinned-ELF builder and allocation-only image scaffolding. Only final collapse cleanup is skipped; original pyramid, median, gain and inverse math execute.

The app's existing isolated `weighted_accumulate_i16` scale parameter is justified by this native call path and must not be collapsed to an additive-only primitive on the strength of checkpoint206's incorrect claim. No new arbitrary blend normalization follows. Production RGB-to-YUV channel/origin wiring, real seam-mask provenance and full native output comparison remain open.

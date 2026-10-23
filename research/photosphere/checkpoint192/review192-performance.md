# Independent review: checkpoint 192 ROI work bound

## Confirmed contract gap

The stated threshold/chunk formulas match the tested ordinary-size cases, but they omit an important native integer-width precondition. The selected instructions perform both products in 32-bit `w` registers: full image area at `0x3201b0` and ROI span area at `0x3201d4`. The full-image product is then converted by signed `scvtf` at `0x3201c0`; the ROI product is compared with the threshold using signed `cmp`/`b.le` at `0x3201e8`–`0x3201ec`. Thus products wrap modulo 2^32 and the resulting words are interpreted as signed. The formula `max(trunc(f32(width * height) * 0.05), 5,000,000)` and the positive-area comparison are established only while the products fit the positive signed-32-bit domain. For example, an ROI span area over `INT32_MAX` can become negative and take the native direct-ROI branch despite its mathematical area exceeding the threshold.

The probe does not cover this boundary: all seven fixtures keep the products below `INT32_MAX`, and its Python `full_area`/`roi_area` values are unbounded integers. Its `signed32` helper is used only for native-register comparisons; the equality against `roi_area & 0xffffffff` would not correctly express signed wrapped area for a future overflow fixture. This is a confirmed limitation for a port contract that otherwise looks general. Before porting, either constrain and validate image/ROI dimensions so both native products stay in `0..=INT32_MAX`, or model the 32-bit wrapping product and signed comparisons explicitly. Do not use plain `usize` area formulas without that decision.

## Confirmed arithmetic within the measured domain

- `0x3201cc`/`0x3201d0` construct 5,000,000. `0x3201b4`/`0x3201b8` construct f32 bits `0x3d4ccccd`; `scvtf`, `fmul`, and `fcvtzs` implement signed-int-to-f32, f32 multiplication, and truncation toward zero. Signed `cmp` plus `csel ... gt` chooses the greater of that result and 5,000,000.
- ROI area uses coordinate differences with no `+1`; the chunk divisor adds one to the ROI height span. The fixed 5,000,000 divisor budget is distinct from the variable threshold. Signed `sdiv` computes the chunk width. The `b.le` destination confirms direct processing for area less than or equal to the threshold and chunking only above it.
- The f32-sensitive case at area 100,000,012 demonstrates a real difference from exact integer division by 20. The ordinary and odd-origin chunk cases execute the original instruction sequence and capture the first chunk before the ROI-view helper.

## Probe and scope limits

- The probe runs the pinned native instruction sequence through `0x32026c`; its Python calculations are reference assertions, not substitutes for the captured native outputs. It pins the ELF digest and checks selected encodings and branch destinations.
- Assertions cover the threshold compares, constants, chunk division, endpoint alignment, and ROI-view arguments. The selected `wanted` address set requires several additional instructions to decode but does not assert every listed instruction's mnemonic/operands; the pinned digest and emulator output provide the remaining reproducibility context.
- The extreme-height input demonstrates a native zero-width first chunk only up to the call boundary. The ROI-view helper and complete loop are not executed, so this is not evidence that native code successfully handles that ROI.
- This is control-flow/work-size evidence, not a timing measurement, full blender execution, or evidence for moving crop ahead of source-pyramid construction.

No probe or product files were run or modified during this review.

## Follow-up re-review: signed 32-bit area products

The author has addressed the confirmed gap above. The revised contract now defines both `mul w` results as modulo-2^32 words followed by signed-i32 interpretation, and the probe computes and asserts those native values before checking the branch. Added cases cover a negative signed ROI wrap, a positive signed ROI wrap, an exact 2^32 ROI product wrapping to zero, and full-image products whose wrapped signed values affect the f32 threshold. These cases distinguish native behavior from unbounded mathematical area and correctly exercise the signed comparison at `0x3201e8`–`0x3201ec`.

The probe's Python arithmetic remains an independent reference calculation; the selected native instructions are still executed and captured by Unicorn, and the assertion compares emulator registers/branch PCs to the wrapped reference. The specific overflow defect is resolved for the tested positive-i32 dimensions and nonnegative coordinate domain. Signed coordinate-difference overflow, negative dimension words, and pathological nonpositive chunk divisors remain explicitly outside the tested contract, as the revised note states. No performance probe or product source was run or changed during this re-review.

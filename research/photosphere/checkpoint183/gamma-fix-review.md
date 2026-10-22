# Gamma diagonal ownership fix review

## Review result

No concrete blocker found in the focused change. The fix is limited to binding each pair's two normalized logs to the corresponding source identity at matrix assembly (`engine/src/photometric.rs:244-270`). The collector still stores source `i` luma in `[i*n+j]` and source `j` luma in `[j*n+i]` (`:423-431`), so the returned tuple now correctly means `(source_i_log_mean, source_j_log_mean)`. Each diagonal uses its own squared mean log, matching the native transposed load described by `native-gamma-order.md` and `native-gamma-order-oracle.md`. The off-diagonal product is commutative and remains the same cross term; both RHS contributions and the regularization remain unchanged.

The sample contract is untouched: ray generation, projected RGB sampling, paired accumulation, normalization by `count*255`, `count > 5`, and per-camera minimum normalized mean `1/102` are outside the diff (`photometric.rs:391-435, 440-459, 689-715`). The exponent clamp remains `[1/1.75, 1.75]` (`:291-296`), and the LUT has the same clamp and truncating power conversion (`:301-310`). Render preparation applies the resulting LUT to source pixels before projection (`stitch.rs:450-458, 2850-2869`); the seam path also receives gamma exponents, but the regression intentionally disables seams so its sampled pixels measure source-only behavior.

## Regression fixture review

`tests/gamma_balance.rs` adds one integration-test function with two order permutations: `(100,120)` and `(120,100)`. Each fixture renders gamma off and on, so it checks four panoramas while keeping the source geometry and input values controlled. At output row 128, columns 200 and 310 correspond approximately to longitude -39.4° and +38.0°; the views are centered at -20° and +20° with 90° horizontal FOV, so those samples are source-only. Column 256 is at longitude 0° and shared. The test asserts unadjusted source-only bytes equal the inputs, the overlap starts at 110 and changes by at most two levels, source order receives the expected darkening/brightening exponent, and the actual JPEG source-only pixel difference shrinks (`tests/gamma_balance.rs:70-111`). This exercises output pixels in both brightness orders, not only the solver vector.

I did not run the test or full suite because the parent instructed that the root full Rust suite is already running. This is a static review of the code and test assertions; the parent CI result remains the execution evidence.

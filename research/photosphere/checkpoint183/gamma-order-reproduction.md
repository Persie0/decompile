# Gamma source-order API reproduction

This is a two-source public-API reproduction of the discovered source-index bug. The fixture uses solid RGB sources 100 and 120, 128×96 pixels, camera yaws −20°/+20°, 90°×60° FOV, and a 512×256 JPEG output. The selected panorama pixels at (200,128) and (310,128) lie inside the respective source-only lobes; (256,128) and the 40×32 rectangle around it lie in true shared coverage. Gamma-off sets exposure compensation off; gamma-on enables only the gamma solve and leaves overlap-gain fallback disabled.

The original native producer proof is in [native-gamma-order.md](native-gamma-order.md). It traces `FUN_00440994` stores: native flattened pair sum `[row,column]` contains the column camera's luma. The matrix diagonal reads the transposed pair cell for camera `i`, so `M_ii` receives that same camera's own log mean. Rust intentionally retained row-owned pair sums, but its previous diagonal terms gave each source the other source's log mean. The correction binds the two returned logs by source identity and puts source i's own log on `M_ii`; it preserves the cross term, regularization, thresholds, exponent clamps and LUT.

| Rust API output | Gamma-off source lobes | Gamma-on source lobes | Gamma report exponents | Shared pixel (256,128) |
|---|---:|---:|---|---:|
| Before fix | 100 / 120 (difference 20) | 93 / 128 (difference 35) | 1.0706778 / 0.9122268 | 111 |
| After fix | 100 / 120 (difference 20) | 108 / 113 (difference 5) | 0.9122268 / 1.0706778 | 111 |

Across the central 40×32 true overlap region, gamma-off pixels are uniformly RGB 110. Gamma-on pixels after the fix range from RGB 110–111, with mean 110.975; the same overlap area before the fix has the same 110–111 range. The corrected transform chiefly fixes source-exclusive brightness, which is where the constant-source fixture exposes a visible band. In the second test order (120 at −20°, 100 at +20°), the report exponents follow their source brightness and the source-exclusive brightness gap also contracts.

The integration regression `engine/tests/gamma_balance.rs` was run RED before the matrix correction: expected the 100 source's exponent near 0.9122 and observed 1.0706778, then failed. After correction it passes for both source brightness orders. Captured logs are in `gamma-order-reproduction/red-test.log` and `green-test.log`; API reports/pixel values and before/after JPEGs are in `gamma-order-reproduction/`.

This synthetic fixture proves the software source-index mismatch and correction behavior for uniform grayscale overlap. It does not quantify the attached real panorama's remaining brightness variation. The original Photo Sphere path leaves Camera1 AE/AWB unlocked, as documented in `original-exposure-metadata.md`; actual source JPEGs would be needed to separate camera metering variation and white-balance changes from residual native-model and lens-projection differences.

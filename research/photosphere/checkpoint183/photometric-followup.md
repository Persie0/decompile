# Photometric follow-up: confirmed native/Rust source-index reversal

## Finding

The GammaAdjuster pair sums in production Rust associated each source's overlap luminance with the wrong matrix diagonal. For a 100/120 uniform-gray pair, the gamma solver darkened the darker image and brightened the lighter one: the actual API-rendered source-only panorama samples changed from 100/120 with gamma off to 93/128 with gamma on. The source-only brightness difference grew from 20 to 35. The integration test failed RED on this behavior.

The recovered native producer's flattened pair buffer is column-owned: `sum[row*n+column]` accumulates the **column** camera's luma. The native solver loads the transposed cell for diagonal `M_ii`, so it uses camera `i`'s own mean. The full AArch64 ownership trace is in [native-gamma-order.md](native-gamma-order.md). Rust retains its existing row-owned pair sums, but now associates each normalized log with source `i`/`j` explicitly and puts each source's own log mean on its diagonal. After the fix, the same public-API fixture reports exponents 0.9122268/1.0706778 and source-only output samples 108/113; their difference falls to 5. The gamma-disabled baseline remains 100/120. The shared center pixel is 110 without gamma and 111 with gamma; the central 40×32 overlap region is uniform 110 without gamma and 110–111 (mean 110.975) with gamma. This makes the index error a concrete source of large brightness bands between source-only regions.

The root independently verified the native source-order proof and original matrix oracle. No native Camera1 or Rust gamma clamp/LUT behavior was changed. The relevant paired outputs and JSON are in [gamma-order-reproduction.md](gamma-order-reproduction.md).

## Other inspected candidates

- The exponent clamp remains `[1/1.75,1.75]`, matching the recovered native range. The LUT still implements truncation of `255*(i/255)^gamma` for all RGB channels, matching the recovered three-byte GammaAdjuster.
- Pipeline selection prevents simultaneous overlap gain correction when the gamma solve succeeds. Final rendering transforms each decoded source once; seam construction transforms a separate lower-resolution analysis image. I found no double-application or channel-mix issue in those paths.
- Gamma's 320px, affine-gamma thumbnail path and near-2,000-ray sampling still use the recovered contract, but the exact native lens/accessor projection remains a parity limitation.

The original Camera1 Photo Sphere path also leaves AE/AWB unlocked (see [original-exposure-metadata.md](original-exposure-metadata.md)). The source-index bug now explains a demonstrated software brightness amplification; actual source JPEGs remain necessary to quantify how much of the uploaded panorama's residual variation came from metering and white-balance changes.

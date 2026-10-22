# Native GammaAdjuster pair-sum ownership and diagonal meaning

This report compares native ownership with pre-fix source89978045. Sourcefd53435c keeps Rust's row-owned sums but binds each matrix diagonal to that same source log, fixing the mismatch. The raw native observations remain unchanged.

ELF inspected: `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. This reconstructs native pair-sample stores and solver loads from the verified ELF and compares those exact ownership rules with the local Rust source. No engine files were changed.

## Native producer: pair cell `[row, column]` owns the column camera's luma

In `FUN_00440994` (`0x340994`), the outer per-camera sample loop keeps the current camera index in `w27` (`0x340da8-0x340dbc`). Once projection and bounds validation succeed, it reads one RGB pixel and computes weighted luma. At `0x34100c-0x341018`, each survivor is appended to a per-ray record as `{camera_index=w27, luma=d8}`. The pair aggregation loop then walks those records against the current camera:

- At `0x3410fc-0x341104`, it loads a prior record's camera index into `x11` and luma into `d1`. `x27` is the current camera index and `d8` its luma.
- `0x341108` computes `x12 = n*x11 + x27`, i.e. flattened cell `[prior_camera,current_camera]`. `0x341120-0x341138` adds current luma `d8` to the double sum at `x28[x12]` and increments the matching count at `x21[x12]`.
- `0x34110c` computes the opposite flattened cell `n*x27 + x11`, i.e. `[current_camera,prior_camera]`. `0x341140-0x34114c` adds prior-record luma `d1` to that sum and increments its count.

Thus native `sum[row*n+column]` and `count[row*n+column]` hold the *column camera's* luma/count for rays seen by both row and column cameras. The symmetric counts are equal; the two directed sums differ by which camera supplied the pixel. This is the concrete source-index ownership hidden by `L_ij` naming.

## Native normalization and solver: each diagonal uses its own camera's log mean

The native normalization pass at `0x3412d4-0x341328` traverses both orientations. For a row index `i` and inner index `j`, the transposed count/sum slot is `[j*n+i]`; it forms `sum/(count*255.0)` and stores the log for that same directed cell into the normalized double matrix. Both directed means are independently thresholded; the solver proceeds only for count > 5 and accepted means.

In the normal-equation loop (`0x3416d8-0x3417a4`), let `i=x8` be the current outer camera and `j=x16` the inner camera:

- `0x341710-0x341724` reads count and log from `[j*n+i]`. By producer ownership, this log is `log(mean_i)`.
- `0x341730-0x341758` squares that log, multiplies by `2*g*n`, adds `n`, and accumulates into matrix cell `[i*n+i]`. Therefore the diagonal coefficient for camera `i` uses camera `i`'s own logged mean: `M_ii += n + 2*g*n*log(mean_i)^2`.
- `0x341760-0x341770` reads logs from `[i*n+j]` and `[j*n+i]`, multiplies them, and accumulates the negative coupling into `[i*n+j]`: `M_ij -= 2*g*n*log(mean_i)*log(mean_j)`.
- `0x341774-0x341780` adds `n` to RHS entry `b_i`. The reversed traversal updates the other diagonal/RHS symmetrically.

The matrix diagonal is consequently tied to the same camera whose exponent is solved at that row/column. Native does not use camera `j`'s log in `M_ii` for an unordered pair `(i,j)`.

## Concrete local Rust mismatch

At `engine/src/photometric.rs:409-433`, Rust accumulates `lum_i` into `pair_sums[i*n+j]` and `lum_j` into `pair_sums[j*n+i]`. This is the inverse of the native ownership above: Rust row `i`, column `j` stores the *row* camera's luma, while native stores the *column* camera's luma.

Then `gamma_normalized_pair_logs(pair_sums[ij], pair_sums[ji], count)` returns `(l_ij,l_ji)` with Rust's present interpretation `l_ij=log(mean_i)`, `l_ji=log(mean_j)`. Matrix assembly at `engine/src/photometric.rs:269-280` uses `l_ji²` for `M_ii` and `l_ij²` for `M_jj`. Under Rust's current row-owned sums, this means `M_ii` receives camera `j`'s mean, contrary to native's `M_ii` using camera `i`'s mean. The cross term is invariant under swapping the two logs, and both RHS values are symmetric; those facts obscured the ownership error in formula-only comparisons.

To match native at the pair-buffer boundary, store `lum_j` at `[i*n+j]` and `lum_i` at `[j*n+i]`. Then the current log assignment produces `l_ij=log(mean_j)` and `l_ji=log(mean_i)`, so the current diagonal formula assigns each source's own log to its own diagonal. Equivalently, retain current row-owned sums but swap which directed log is assigned to `l_ij`/`l_ji` before assembly. Either is a source-level correction proposal; this note makes no edit and does not decide which location is preferable.

For the reported synthetic constant-gray overlap (means 100 and 120), the current Rust association gives `gamma_A≈1.07068` and `gamma_B≈0.91223` (then outputs 94 and 128). The native ownership proof says the *current Rust association* is reversed relative to the native sample/matrix contract; an actual native synthetic run would be required to claim its resulting numerical exponents or output bytes. A corrected Rust production reproduction should be compared with a fresh fixture before claiming image-level parity.

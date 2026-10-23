# Native GammaAdjuster coefficient-order oracle

The original collector stores a pair's luma means in the opposite directed-matrix ownership from the current Rust collector. The native coefficient span squares the transposed log, which makes each native diagonal use that camera's own mean. I executed the native assembly span on synthetic two-camera statistics to guard the resulting matrix. The original projection/sample collector and native solver were not executed in this probe.

Run `python3 research/photosphere/checkpoint183/native-gamma-order-oracle.py`. It verifies ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, initializes the precise native coefficient inputs, executes native code from `0x3416ac` through `0x3417c4`, then stops before the next native stage at `0x3417c8`. It verifies matrix byte SHA-256 `609a3dd76922d83d55fd53aaab716c8bb8c921d072cc4f1e408b777ba9ebcb92` and RHS byte SHA-256 `e1bdbf186478b66d8884f4d518b524e94c400f0b213fe21166cdd10c61b0dca6`. No external calls occur in this span. The JSON fixture records exact inputs and native output bytes.

The source-order evidence comes from these original instruction spans:

- At `0x340ee4`, `x23 = i*n` is the current camera's row offset. The matching loop at `0x3410fc` loads the other camera index `j` from a collected `{camera index, luma}` record. At `0x341108`, `madd x12,x20,x11,x27` forms `j*n+i`; the subsequent store sequence adds current camera luma `d8` to that sum and increments its count. At `0x34110c`, `add x11,x23,x11` forms `i*n+j`; the sequence through `0x34114c` adds the matched record's luma `d1` and increments that directed count. Thus flat cell `[i,j]` accumulates source camera `j`'s luma, while `[j,i]` accumulates source camera `i`'s luma.
- At `0x341300`–`0x341324`, each sum is divided by its same-index count times 255 and stored back at the same flattened index before logarithm conversion. The collector therefore preserves `log[i*n+j] = log(normalized mean of source j)`.
- In the coefficient block, `0x341720` loads the transposed log `log[j*n+i]`; it is squared at `0x341730` and used for `M[i,i]` through `0x341758`. (`0x341724` loads a separate stack value into x5.) At `0x341760`–`0x341770`, the code loads row-major `log[i*n+j]` and transposed `log[j*n+i]` for the cross term. RHS cell `b[i]` adds overlap count at `0x341778`–`0x341780`; traversal later contributes the symmetric counterpart.

For two cameras with byte means 100 and 120, six accepted shared samples, and `g=1`, the synthetic normalized logs supplied at the native assembly boundary were row-major `[-0.9360933591703348, -0.7537718023763802, -0.9360933591703348, -0.7537718023763802]`; in this layout each row's column value owns that source mean. The executed native span emitted:

```text
M = [[ 16.515249324993615, -8.467209342412602],
     [ -8.467209342412602, 12.818063160692840]]
b = [6, 6]
```

`M[0,0]` uses `log(100/255)²`, and `M[1,1]` uses `log(120/255)²`. The current Rust collector instead stores source `i`'s mean at `[i,j]`, then labels those outputs `l_ij` and `l_ji`; its present formula consequently places the 120 diagonal term at `M[0,0]` and the 100 term at `M[1,1]`. Its current two-camera matrix is the native matrix with those diagonal entries exchanged. Solving the displayed native matrix in host double precision gives approximately `[0.91222678, 1.07067776]`; this is a mathematical inference from the executed native matrix, not an observed native solver result. The separately tested Rust API has its own end-to-end exponent evidence.

The direct execution starts after native sample collection, normalization, and log construction. The source-ownership conclusion is supported by static instruction-level tracing of those collector stores and the executed coefficient block with explicit synthetic logs; this probe does not run the camera projection/accessor or the native linear solver. It makes no claim about thumbnail sampling parity or full native gamma-pipeline equivalence.

# Checkpoint 206: Gamma matrix solve backend

All addresses below are ELF virtual addresses in the pinned original `liblightcycle.so` (SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`). The probe reads the local original binary but saves no binary or full decompilation.

The call at `0x3418d8` is the end of Gamma normal-equation setup. It calls `0x341dd4` at `0x3418e4` to construct the matrix workspace, then calls `0x342fec` at `0x341968` to evaluate the solve. `0x341dd4` is a dynamic dense-matrix/vector constructor: it sizes storage from the supplied dimensions and initializes the matrix entries. It is not the decomposition kernel. `0x342fec` is an expression/evaluation wrapper that tail-dispatches to `0x3430a0`; that path reaches `0x34347c`.

The numerical path is a dense double-precision LU solve with row permutation and triangular solves. `0x34347c` calls the factorization kernel at `0x343598`; it also reaches the permutation helpers at `0x3432a0` and `0x343b44`, and the forward substitution path at `0x3438c4`. The factorization updates the trailing matrix with multiply/subtract operations and calls `0x18be90`, an FMA-capable rank-one update helper. A separate native diagnostic feeds `[[0,1],[1,1]]` with RHS `[1,2]` through the original caller and gets `[1,1]`, proving the solve path handles a required row pivot.

This instruction shape is compatible with Eigen's `PartialPivLU` and nalgebra's `LU::solve`, but the stripped ELF retains no source-level solver class name. The exact pivot comparison predicate (for example, whether the candidate is chosen by maximum absolute value) is not proven by the current static readback. The address/call/pattern checks are in `solver_native_disasm_probe.py`; `solver-native-disasm-facts.json` records only summarized findings.

The production solver does not need a numerical port for LUT parity on the tested corpus. The original caller ran in Unicorn with only allocation/free and standard memory calls stubbed; the native matrix assembly probe itself was run for 40 cases. Those 40 systems include the ten checkpoint205 baselines plus 30 deterministic varied graph systems with 2, 3, 4, 5, 7, or 10 cameras. `solver_native_gamma_system_probe.py` emits all pair inputs and native matrix/RHS bits to `solver-native-gamma-system.json`; `solver_native_gamma_solve_probe.py` executes the original solve from `0x3418d8` to `0x34196c` and emits native solution bits to `solver-native-gamma-solve.json`.

The independent Rust comparator links the restored engine's compiled nalgebra 0.33 artifact and calls `DMatrix::lu().solve`. Across 40 systems, 10 vectors were bit-exact, the maximum difference was 9 ULP, and native-double versus nalgebra-double LUTs had zero differing bytes. This is consistent with small rounding-order differences in the FMA update path, without a product-visible LUT change in these cases. No solve-backend patch is justified by this evidence.

The comparator also prints a deliberately non-production f32 narrowing diagnostic: one synthetic case differs by one LUT byte if the exponent is narrowed to f32 before table generation. The restored production chain keeps `solve_gamma_exponents -> Vec<f64>`, passes that f64 directly into `build_gamma_lut(gamma: f64)`, and narrows only the separate `StitchReport.gamma_exponents` reporting field. Thus that diagnostic is not a current app output mismatch.

Reproduction from this directory (requires the installed Python packages on `PYTHONPATH=/tmp/gcam206-python`):

```sh
PYTHONPATH=/tmp/gcam206-python python3 solver_native_disasm_probe.py
PYTHONPATH=/tmp/gcam206-python python3 solver_native_gamma_system_probe.py
PYTHONPATH=/tmp/gcam206-python python3 solver_native_gamma_solve_probe.py
PYTHONPATH=/tmp/gcam206-python python3 solver_native_pivot_probe.py
```

The saved `solver-nalgebra-comparison.txt` was produced with:

```sh
/workspace/scratch/a2ee55373e22/toolchain189/rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustc --edition=2021 solver_nalgebra_compare.rs -L dependency=/workspace/scratch/a2ee55373e22/target189/debug/deps --extern nalgebra=/workspace/scratch/a2ee55373e22/target189/debug/deps/libnalgebra-655bf2fd02dee496.rlib --extern serde_json=/workspace/scratch/a2ee55373e22/target189/debug/deps/libserde_json-906cb9383affae14.rlib -o /tmp/gcam206-nalgebra-compare
/tmp/gcam206-nalgebra-compare solver-native-gamma-system.json solver-native-gamma-solve.json
```

The comparison uses the restored engine's already-built nalgebra 0.33 and serde_json artifacts. The native probe scope is the assembly-to-solve segment only; it does not validate camera sampling or a full panorama render.

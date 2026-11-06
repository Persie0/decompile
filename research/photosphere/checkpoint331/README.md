# Checkpoint 331 — original Ceres post-solve validation and GlobalFocalLength dispatch

## Original input and evidence

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Checkpoint330 established the producer method table and located
`AlignmentEstimator+0x40 → 0x11e87c` and
`AlignmentEstimator+0x48 → 0x11ec84`. Both call `0x122fcc`.
Checkpoint294 already established the wrapper's rosette pointer
handoff to the adjuster at a static/receiver level. Checkpoint331
adds bounded **source execution** of the downstream gate and wrapper.

## Post-solve original ARM64 source execution

[Public Playground run #42231765748](https://github.com/Persie0/Playground/actions/runs/42231765748)
passed **24 synthetic cases with 16 pinned source instructions**.

`research/photosphere/checkpoint331/native_original_postsolve_gates.py`
executes the **original unchanged instructions** starting at
`0x129620`. It stops at either:

- `0x1299ac`: common cleanup entry, W21=0 for rejection; W21=1
  on the *separate zero-count success* path that executed
  `0x12999c–0x1299a8` and stored the two center float32 values;
- `0x12975c`: entry to the normal quaternion/pose writeback
  branch, **not** the original function's final return.

The original solver is not executed: Ceres summary termination type,
options record, focal, center, image dimensions, indexed model count,
and one model-side float32 scalar are **synthetic inputs**. Native
external camera/rosette vtable callbacks are test stubs. The
original ARM64 control flow, floating-point comparison instructions,
center conversion and accepted-zero-count flag store are executed.

### Exact results on the audited finite-input path

| Gate | Original source result |
| --- | --- |
| Ceres CONVERGENCE = 0 | Continue |
| Ceres NO_CONVERGENCE = 1 | Continue only if options byte `+0x34 != 0` |
| Ceres FAILURE = 2 | Reject regardless of option |
| Noncanonical termination value | Not rejected by the **first** termination gate |
| Optimized f64 focal | Must be strictly positive |
| f64 center | 0 <= x < signed width and 0 <= y < signed height |
| Index count W0 < 1 | Special success (W21=1), skips model-scalar getter and quaternion writeback |
| Count W0 >= 1 | Nested model queried; f32 scalar must be within [10,150], inclusive |
| Count W0 >= 1 with passing values | Reaches original quaternion writeback start `0x12975c` |

The source calls no virtual camera method when termination/focal
rejects; calls four synthetic indexed-camera/dimension methods
for dimension rejection or zero-count; and invokes nine
virtual method stubs total for scalar evaluation on the normal path.

**Important precision:** The numeric scalar's source-level name
and units are still unverified. Its range suggests a field-of-view
constraint, but this experiment does not prove it is degrees or
the value finally returned to the caller. Passing the gate does
not establish successful Ceres optimization.

Inputs containing NaN or infinity are not covered by the native
fixtures. Rust's isolated model rejects these explicitly rather
than claiming unmeasured ARM64 parity.

## Original `0x122fcc` wrapper ABI

[Public Playground original dispatch run #42233062712](https://github.com/Persie0/Playground/actions/runs/42233062712) passed **8/8 synthetic return values and 9 extra opcode pins**. The separate `native_original_adjuster_dispatch.py` executes the
original wrapper from `0x122fcc` until the instruction immediately
after indirect adjuster call `0x123020` (`0x123024`).
Only external provider/adjuster vtable method bodies are stubbed.
The source-original call passes:

| ARM64 argument | Actual operand |
| --- | --- |
| X0 | The supplied adjuster receiver object |
| X1 | Estimator + `0xf8` |
| X2 | Caller-provided options record |
| X3 | Original estimator provider's virtual `+0x10` returned pointer |
| X4 | The estimator's `[+0x70]` rosette pointer |

The wrapper's subsequent native cleanup/return logic and Ceres
adjuster numerical body **do not execute** in this bounded test.
A synthetic high-bit return remains unmasked at `0x123024`;
that does **not** contradict later bit masking elsewhere.

## Reproduce

Run only in public `Persie0/Playground` via
[checkpoint331 source workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-checkpoint331-solver.yml).
For offline reproduction with the exact verified ELF:

~~~bash
python3 -m pip install capstone unicorn pyelftools
python3 research/photosphere/checkpoint331/native_original_postsolve_gates.py original.so
python3 research/photosphere/checkpoint331/native_original_adjuster_dispatch.py original.so
~~~

No proprietary original APK or ELF is committed to a repository.

## Scope and next gap

The companion `PhotosphereCleanroom` module implements the finite
post-solve decision gates with differential fixtures captured from
actual original ARM64 execution. It is deliberately **not**
connected to the production camera calibration optimizer.

Remaining: original Ceres optimizer's actual evaluated parameters,
complete unmodified native FOV producer and its original 128-byte
pair-status records, proprietary model/camera method bodies, real
capture metadata identity, lens correction, seam provenance and final
device/output pixel comparisons.

All GitHub Actions are run from **public Playground** with read-only
private checkouts and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

# Checkpoint 302 — original config-to-srand dataflow

Original: GCam 8.8.225.510547499.09, ARM64 `liblightcycle.so`
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Source-backed result

The original constructor at `0x2d3d98` preserves its configuration pointer
from `x1` into `x25` (at `0x2d3dac`).

On the verified mode-2 path:

- If the configuration pointer is non-null, `0x2d3fec/0x2d3ff0`
  copies the **full 64-bit** value from `[config+0x40]` to `[object+0x60]`.
- If the configuration pointer is null, `0x2d4058/0x2d4068`
  writes the **full 64-bit `-1`** into `[object+0x60]`.
- The constructor's own call at `0x2d41d8` loads that field via
  `x20=x19+0xb0; ldur x0,[x20,#-0x50]`, and calls `0x2d70a4`.
- The separate caller `0x2d4de4` sets constructor mode `w0=2`,
  passes its `x4` to the constructor's `x1`, obtains the constructed object
  at `0x2d4e28`, and calls the same seed entry at `0x2d4e3c` after
  `ldr x0,[x0,#0x60]`.

The previous checkpoint 301 proves the entry replaces only **full-width
`x0==-1`** with `4321` before the imported `srand()` branch. A non-null
config can also explicitly contain `-1` and thereby select that fallback.
No source-backed assumption is made about other constructor modes' seed
initialization.

## Reproducibility

`verify_original_seed_config.py original.so --output checkpoint302-seed-config.json`
checks the pinned ELF SHA, original exact instructions, and all direct
`BL` callsites to `0x2d70a4`, and emits machine-readable conservative evidence.

The two bounded source windows were first executed on the public
[Playground #41742914510](https://github.com/Persie0/Playground/actions/runs/41742914510)
and
[Playground #41743024246](https://github.com/Persie0/Playground/actions/runs/41743024246).
No private repository GitHub Actions are used. The public runner uses
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Explicit parity limits

We have **not** established that this generic numeric constructor is called
by the normal Photo Sphere capture pipeline, what `x4` or `config+0x40`
contains on real devices, how often reseeding happens, Bionic's process-wide
random state or cross-library interleaving. The source does **not**
justify changing the production XorShift sampler or asserting final-pixel parity.

The next useful experiment is tracing the `0x2d4de4` wrapper's inbound
callers and the provenance of `x4` along the real pipeline, followed by
device capture instrumentation if reached.

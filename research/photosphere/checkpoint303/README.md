# Checkpoint 303 — original null-config seed callsite and direct-call ancestry

## Pinned original
GCam 8.8.225.510547499.09 original ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Confirmed mode-2 caller configuration

Exactly **one direct BL** in this ELF targets the mode-2 wrapper
`0x2d4de4`: `0x2bc1f4`.

At `0x2bc1e8` the original caller has `mov x4, xzr`. No instruction
between that write and the BL writes `x4`. At the wrapper entry,
`0x2d4e0c` sets mode 2 and `0x2d4e10` moves the still-null `x4`
to the constructor's `x1`. The original constructor
`0x2d3d98` saves `x1` in `x25`, and on its verified null-configuration
branch writes **64-bit `-1`** to `object+0x60`.
Checkpoint301's **executed original** ARM64 seed-entry gate converts
that full-width sentinel to the `srand` argument word **4321**.

The constructor calls `0x2d70a4` at `0x2d41d8`. The wrapper, if
construction succeeded, loads the same object's seed field and calls
`0x2d70a4` at `0x2d4e3c`. This establishes the **static two-seed-call
path**, not the actual calls' occurrence during a GCam capture or an
observed Android Bionic RNG sequence.

A **separate** mode-2 constructor caller at `0x2c9c7c` forwards
its *incoming* `x4` via `x25` and `x1`; there is **no proof that
this separate caller's config is null**.

## Exact original function owners (not heuristic prolog guesses)

The ELF's `.eh_frame` unwind FDEs put the null-config wrapper call
in the original function `0x2bbe10` (length `0x76c`) with exactly two
direct BL incoming sites `0x2b9dc4` and `0x2b9f74`.
The wrapper `0x2d4de4`, constructor `0x2d3d98`, and RANSAC
`0x30f860` have distinct original FDE owners.

A reverse call graph of **direct BL and FDE-entry tail B** edges,
limited to depth 6, has **no common ancestor** between either
mode-2 constructor route and the original RANSAC `0x30f860`
entry. This negative result is bounded: it does **not** exclude
indirect/virtual calls, dynamic shared libraries, JNI or shared
process-wide `rand()/srand()` state.

## Reproducible evidence

`verify_original_seed_x4.py original.so --output checkpoint303-original-seed-provenance.json`
checks original ELF SHA, exact ARM64 instructions, original FDE ownership,
the direct callers and bounded reverse-call graph. The small JSON
oracle is safe to compare against a Rust fixture: **no production
RNG should be switched based on this investigation**.

Public-only original studies:

- [Playground #41744955704](https://github.com/Persie0/Playground/actions/runs/41744955704) — complete direct caller scan
- [Playground #41745099124](https://github.com/Persie0/Playground/actions/runs/41745099124) — predecessor/boundary analysis
- [Playground #41745218031](https://github.com/Persie0/Playground/actions/runs/41745218031) — exact `.eh_frame` function ownership
- [Playground #41745350135](https://github.com/Persie0/Playground/actions/runs/41745350135) — reverse direct-call ancestry versus RANSAC

All Actions occur exclusively in public `Persie0/Playground`;
checkout tokens use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private-repo Actions. GCam device-level capture seed, process-global
Bionic state and output pixel parity remain unresolved.

## Next

Follow original incoming `0x17d724`/`0x1ad7f4`/JNI ownership and
original capture's actual `rand` call ordering. Do not infer reachability
from shared low-level numeric routines alone.

## Optional device observation (not yet run on a phone)

`device-rng-entry-trace.frida.js` hooks only four original native
function entries: the mode-2 wrapper, its constructor, the seed entry
just before imported `srand()`, and the original RANSAC entry/return.
It emits bounded numeric input words, call origins and thread IDs,
**never JPEG/image buffers or location**, and never invokes or mutates
the RNG. It does not instrument libc `rand()` draws, so it cannot
reconstruct Bionic's process-global stream. The Frida observer itself
can perturb scheduling. JavaScript syntax is checked via public CI,
but no device behavior is claimed until a captured trace exists.

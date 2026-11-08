# Checkpoint 357 — Execute BOTH original native LinearCamera child getters in solver

Google Camera 8.8.225.510547499.09 original `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## What this resolves

The checkpoint352 original-solver stage exercised the actual provider
`0x3448d0` but supplied **TEST-only RET stubs** for its child `+0x30`
and `+0x28` virtual methods. Checkpoint356 identified a concrete type
for the normal fresh null-correction camera path: `LinearCamera` with
original vptr `0x40d540`, child slot `+0x30 -> 0x330ebc` (center
`cx,cy`) and child slot `+0x28 -> 0x330eb4` (focal `fx,fy`).

This checkpoint executes the **unmodified source ARM64 instructions**
from original solver caller `0x128b3c` through its status5 branch
`0x128b90`, including its three indirect calls:

- `0x128b54` provider `+0x28` -> original `0x3448d0`;
- `0x128b70` selected child `+0x30` -> original `0x330ebc`;
- `0x128b80` same child `+0x28` -> original `0x330eb4`.

The original provider getter selects the model at the first image index,
not the second. The two native child getter return `S0,S1` values
are captured without host float operations or artificial callback
returns. The probe checks 22 exact original caller instruction pins and
3 actual ELF `R_AARCH64_RELATIVE` relocations. Five distinct synthetic
test child camera records have deliberately different f32 bit-patterns;
the native outputs must equal that child's original `cx,cy` and
`fx,fy` bytes exactly.

## Critical limitations

All provider and child objects, their 8-byte pointer vector, pair
status5 record and 32-byte-stride model sample array are **TEST-SUPPLIED**
in Unicorn memory. They have the original vptr shapes, but are NOT
created by executing original Init/clone/append constructors in this
same native run. Original `LinearCamera` constructors, clone,
correction/mutation and vector growth are not executed. The original
status5 branch is stopped BEFORE `0x128d84`; no original residuals,
Ceres solver, status5-to-zero transition or real panorama pixels are
claimed. Restored/unknown camera types remain unverified.

Do not generalize the selected native getter targets to arbitrary
camera-model vtables; the verified ABI applies to the original fresh
null-correction `LinearCamera` lineage of checkpoint356.

## Reproducibility

```bash
python research/photosphere/checkpoint357/native_original_solver_linear_child_getters.py \
  /path/to/checksum-pinned/liblightcycle.so \
  --output /tmp/checkpoint357-original-getters.json
```

All GitHub Actions run **only** in public `Persie0/Playground`,
with source repositories checked out read-only at exact SHA using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
The original APK/ELF is private, checksum-guarded and ephemeral. The
JSON result contains synthetic camera records and native observable
getter outputs only, never proprietary source binary bytes.

## Next actual parity work

Join the original source-created and cloned `LinearCamera` objects
and provider vector append **in the same native execution** rather than
testing synthetic objects. Then follow the nonempty native 28/36-byte
residual branches, full Ceres/model solver, original matcher/RANSAC/refit
and physical-device panorama output. Avoid making changes in production
until the exact receiver provenance is established for each camera path.

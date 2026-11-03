# Checkpoint 299 — native correction creation versus conditional cloning

Original target: Google Camera 8.8.225.510547499.09 APK
SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`,
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original ELF RTTI inventory: 466 named candidates, no named correction implementation

The full original `R_AARCH64_RELATIVE` relocation table was walked,
selecting candidate vtable address points for which there is a relocation
at `vptr-8` (potential typeinfo) and six consecutive executable-method
relocations at offsets `0,+8,+0x10,+0x18,+0x20,+0x28`.
This **heuristic** produces **2,605 candidate windows**; the number
is **not a count of genuine distinct C++ vtables**. Of these, **466
candidate address points** have a resolvable ASCII Itanium RTTI type name
through their typeinfo `+8` string pointer, and **33** have names
containing `cityblock`.

The 33 include the confirmed camera classes:

| Concrete class | Original vptr |
|---|---|
| `LinearCamera` | `0x40d540` |
| `FisheyeCamera` | `0x40d480` |
| `EquirectCamera` | `0x40d3c8` |
| `RotatedVerticalEquirectCamera` | `0x40cdb8` |

A case-insensitive search of these **466 named entries** for
`correction`, `distortion`, `undistort`, `lens`, `radial`,
and `calibrat` yielded **zero matches**. This provides a
**bounded naming negative result**, not evidence that no correction
implementation exists anywhere: a library may omit RTTI, a class may
have an unrelated name, virtual functions may be linked from another
component, or registration could be conditional on some untraced mode.
The program's **real per-device pointer state has not been observed**.

The public [original inventory #41714539251](https://github.com/Persie0/Playground/actions/runs/41714539251)
passed with SHA verification. It retained all candidate windows and
matching names in its downloadable JSON evidence, including
the above camera vptr/typeinfo relocations.

## Eleven direct camera-region offset stores; clone-only non-null propagation

The pinned ARM64 instruction inventory for
`0x330000..0x333000` found **eleven** direct non-stack writes with
literal displacement `+0x30`, including **nine writes of null** and
the **two conditional clone-result stores**:

1. `LinearCamera` constructor at `0x331344` writes null at
   `0x33134c: str xzr,[x0,#0x30]`.
2. `LinearCamera` virtual `+0x10 → 0x3315f8`: destination
   correction initialized null (`0x331630`); at
   `0x331650 ldr x0,[x20,#0x30]`, the **source** correction is
   checked, and `0x331654 cbz x0,#0x331680` bypasses the copy
   when null. Only a pre-existing non-null correction invokes its
   virtual **`+0x10` clone** and stores the result at
   `0x33166c str x8,[x19,#0x30]`.
3. `FisheyeCamera` virtual `+0x10 → 0x330acc` similarly
   reads the source pointer at `0x330b0c`, skips at `0x330b1c`
   when null, otherwise invokes correction virtual `+0x10` and
   stores that **clone result** at `0x330b2c`.
4. The other bounded direct-offset sites write zero, but their
   containing classes may differ; do not type them solely because
   the displacement is the same.

This inventory repeats and independently validates the key
checkpoints148–154 and 298 classification. It neither scans every
possible effective-address computation nor proves there is no
correction factory elsewhere in the binary or a dynamically linked
implementation.

## New original-code execution: 8 cases, 12 genuine camera clone stages

`native_optional_correction_clone.py` executes the **actual**
original ARM64 `0x331344` constructor and virtual
`LinearCamera+0x10 → 0x3315f8` clone method on eight finite cases,
including nested source→clone→clone chains:

- Four null-correction cases: the original constructor produces
  `camera+0x30=0`, all six resulting clone stages retain null,
  and **zero correction clone callbacks** execute.
- Four manually preattached-correction cases: original constructor
  again creates null, then the test harness explicitly installs a
  **synthetic correction object** in the source. The original
  clone methods execute six virtual `+0x10` correction clone
  callbacks across six clone stages. The resulting destination
  correction pointer differs from the source pointer; the original
  source retains its pointer, and nested clones preserve ownership
  through distinct cloned objects.

The correction objects and clone callback *implementation* in the
non-null cases are synthetic test doubles, not a newly discovered
Google lens-distortion object or a reachable Photo Sphere creation path.
Original C++ method instructions and original return ownership are
executed; the constructor's imported `tanf` uses host `math.tan`
rounded to binary32 rather than an Android Bionic libm oracle.

The source-backed [public Playground run #41715483062](https://github.com/Persie0/Playground/actions/runs/41715483062)
passed all 8 cases; full original raw native stages are frozen in
`original-native-correction-clone-fixtures.json`.
Original source scan is in the public workflow, and the independent
`verify_original_rtti_correction_ownership.py` freezes the exact
vtable counts, typeinfo mapping, original opcode pins and eleven-store
classification against the SHA-pinned ELF.

## Optional real-device provenance collection (not executed)

`device-correction-trace.frida.js` is a read-only, on-device
Frida instrumentation script for a compatible stock original GCam
8.8.225 ARM64 process. It logs the actual correction pointer from
the verified `LinearCamera` constructor/clone, `FisheyeCamera`
clone, `StandardRosette+0x20` indexed-camera getter, and camera
focal/center/resize entry points. It emits class, runtime camera
pointer, optional correction pointer and transitions using Frida
`send()`, without reading image bytes, location, or JPEG content.

For a suitable Android device running a separately installed
`frida-server`, an example invocation is:

```sh
frida -U -f com.google.android.GoogleCamera \
  -l research/photosphere/checkpoint299/device-correction-trace.frida.js
```

This requires compatible device access, instrumentation privileges
and the **matching original library version**. Injection/observation
may perturb execution timing; output should not be used as timing
parity evidence. The script is only syntax-checked by the public
workflow, **not tested against any physical original-device session**.
It is a future data-collection tool to identify a real first non-null
instance, should one occur.

## Parity decision and next useful evidence

No new Rust distortion correction, camera field, or production
model selection is justified. **The ordinary fresh native LinearCamera
is null-correction and its verified clone lineage preserves null
unless some other, still unidentified path first installs a correction.**
Prior checkpoints218, 226, 286 and 297 already execute the
normal constructor/clone/resize/focal paths and show null correction
in their sampled configurations.

A complete proof that **all** stock capture modes keep this pointer
null requires typed global data-flow (not only direct `STR #0x30`)
or a real device trace. To close the main image parity gap, inspect
actual original captured camera instances and `camera+0x30` along
the frame→AddImage→alignment→render pathway, and recover any non-null
dynamic class and coefficients **before** enabling distortion in Rust.

A bounded negative result is not full 1:1 Photo Sphere parity:
native sampler/refit, Ceres solution provenance, per-JPEG calibration,
sensor timestamps, masks/seams and physical-device output remain open.

All native tests run exclusively via **public `Persie0/Playground`
GitHub Actions**. Private checkouts use
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private-repository Actions are used.

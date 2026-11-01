# Checkpoint 248 — original AddImage-owned detector and descriptor conversion

## Goal

Eliminate the **separate-execution boundary** between checkpoint235 (original
`AlignmentEstimator::AddImage` through extractor entry) and checkpoint244
(original original three-level extractor/FAST detector/converter invoked
independently). The code in
`native_addimage_full_extractor.py` executes the real pinned original
ARM64 `0x11d570` AddImage and original `0x125998` processor constructor,
original `0x126188` native wrapper, original `0x3a2560` extractor,
native detector virtual `+0x20`, and original `0x3a2020` orientation/descriptor
converter in **a single native AddImage call**, to the original
`0x3a2784` feature-scheduler boundary.

Original APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
Original ARM64 `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded controlled experiment

Two deterministic **grayscale byte images** use the exact deterministic
noise formula of checkpoint244 at 96×72 and 128×96, with five extra bytes
per source row initialized to 0xee. No detector or converter is replaced
by a stub. The original feature converter output is read from its original
64-byte-record vector at `0x3a270c` after each level (raw f32 XY/direction
bits, all 64 descriptor bytes).

The entire native call uses original fresh null-correction linear camera
construction, native AddImage camera clones, original two StandardRosette
camera/pose insertion calls, original feature-record vector, three
image-count checks, original registration bitset, original image-width
check, original feature wrapper, and the actual feature processor
constructor before native extraction.

**Explicit stubs**: image-provider count/append callbacks, Android
diagnostic logger, host `tanf`/`sincosf`/`atan2f` rounded to float32,
allocation emulator and synthetic decoded image-holder + descriptor.
Input source pose is identity, camera FOV is 62°, and the image bytes
are synthetic. No actual Android JPEG decode is claimed.

The intended bound is checkpoint244 independent oracle:
- 96×72: native detector per-level scores 138/31/3; converter 9/0/0.
- 128×96: native detector per-level scores 233/55/6; converter 47/0/0.

Both native feature counts are now **confirmed** by [successful original
AddImage ARM64 run #41334505929](https://github.com/Persie0/Playground/actions/runs/41334505929).
The single original `0x11d570` invocation reached `0x3a2784` after
the actual three-level detector and original descriptor converter for
**both** synthetic grayscale images, through the actual native processor
constructor, original wrapper, camera inserts and registration checks.

- **96×72:** original detector `138 / 31 / 3`, original converter `9 / 0 / 0`;
  original six-image pyramid `[96×72,49×37,25×19,13×10,7×6,4×4]`.
- **128×96:** original detector `233 / 55 / 6`, original converter `47 / 0 / 0`;
  original six-image pyramid `[128×96,65×49,33×25,17×13,9×7,5×4]`.

Both cases finished in one bounded emulation chunk. All **56 converted
features** were independently compared against checkpoint244's actual
native `native-full-converter-oracle.json`. Each `xy` (binary32 bit
patterns), direction pair (binary32 bit patterns) and all **64 descriptor
bytes** agree **exactly**. No native pixel/detector/converter output was
substituted. The complete original AddImage-owned output is preserved in
`native-addimage-full-feature-oracle.json` (source script revision
`f7ecf1acc15a6a4356ee4d0e5ca525489fb5cad9`).

The separately committed `validate_original_oracle.py` checks the
independent original ELF SHA, counts, six-image pyramid dimensions and
all 56 converter records against the original checkpoint244 fixture.
It is not a host `Rust` comparison and does not itself prove parity for
physical camera images.

## Validation

The initial [run #41334280528](https://github.com/Persie0/Playground/actions/runs/41334280528) executed the original native probe successfully but the **post-processing CI validator** incorrectly asserted there were three source image cases instead of two. The corrected [public Playground native run #41334505929](https://github.com/Persie0/Playground/actions/runs/41334505929) **passed** the original APK and ELF checksum verification, all native feature count and lifecycle assertions and full 56-feature fixture capture.

The subsequent public run using `validate_original_oracle.py` also guards **independent native-output equality** at all 56 feature records; check its conclusion before merging. Only the
**public `Persie0/Playground`** repository runs GitHub Actions, with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Remaining boundaries even after a successful run

The probe intentionally stops at original `0x3a2784`, *before* the
feature-wrapper returns to AddImage. Thus native feature association with
the original camera record and full pose/matcher provenance is **not**
yet established. Captured real-device distortion/correction, matching,
native random sampler/RANSAC/refit, seam provenance, final canvas,
JPEG and physical-device pixels are also not established.

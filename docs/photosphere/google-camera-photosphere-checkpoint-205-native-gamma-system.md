# Checkpoint 205: original gamma equations and restored capture ports

Date: 2026-10-23. Target: Google Camera 8.8.225.510547499.09.

## Result

An original-binary probe closes the GammaAdjuster normal-equation and isolated-camera anchor gap identified in checkpoints 203–204. The app now follows the measured operation order, removes its unverified global 1e-6 prior, and keeps identity adjustment when every sampled pair is rejected.

The recovered FOV policy and detailed gallery progress have also been restored and merged in [application PR 6](https://github.com/Persie0/PhotosphereCleanroom/pull/6), application main 32d4b521b55362c7a7088a3628ee258a4c7252ed. Public [Playground validation 39942220006](https://github.com/Persie0/Playground/actions/runs/39942220006) passed at exact implementation source f2a393fa7a3aba1df497a41fecea8702aaab0337; the later merge adds private validation evidence without implementation changes. Complete photo and UI parity remain unverified.

## Native equation evidence

The probe uses the 4,286,776-byte ELF with SHA-256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. It enters at 0x3416ac after thumbnail sampling and logarithms, supplies zero-initialized matrix/RHS, pair counts and logged means, and executes the original equation loop and connectivity logic through 0x3418d8. Only logging constructor/string/destructor calls are stubbed. It stops before native decomposition.

A separate initialization probe executes the original vector/matrix constructors at 0x3415f8–0x341624 with allocator memory prefilled with 0xa5. For dimensions 1, 3 and 65, every matrix and RHS bit becomes zero. Only allocation and standard memory primitives are stubbed. This independently verifies the zero-initialization assumption used by the equation probe: [initialization probe](../../research/photosphere/checkpoint205/native_gamma_initialization_probe.py) and [results](../../research/photosphere/checkpoint205/native-gamma-initialization.json).

For each ordered pair with count C > 5, scalar g=1 gives coupling 2*C. The native instructions:

- add C + (2*C)*(L_i*L_i) to M_ii, with the square evaluated first;
- directly assign (L_j*L_i)*(-2*C) to M_ij;
- add C to b_i;
- mark both endpoints in a connectivity bitset.

After all pairs, a camera with no accepted pair gets exactly M_ii=1 and b_i=1. Connected cameras receive no additional epsilon in this measured block. The direct off-diagonal store retains negative zero for white/zero-log inputs.

Ten cases return at the expected end PC without invalid accesses: a single isolate, three isolates, one pair, a white pair, a pair plus isolate, a connected chain, a complete graph, separate components, count exactly five, and an accepted pair crossing cameras 63/64. An independent Python composition matches every matrix and RHS bit produced by the original instructions.

Probe: [native_gamma_system_probe.py](../../research/photosphere/checkpoint205/native_gamma_system_probe.py). Fixture: [native-gamma-system.json](../../research/photosphere/checkpoint205/native-gamma-system.json). [Implementation plan](../../research/photosphere/checkpoint205/implementation-plan.md).

## Rust port and test boundary

The existing sample collector still supplies one valid unordered pair per camera pair. A private equation function updates both corresponding rows in the original order. It uses zero RHS to identify isolated cameras because accepted counts are strictly positive, avoiding another bitset allocation. The native per-pair C terms already anchor participating cameras; isolates receive the explicit identity equation.

Before the port, the new original-output test failed because the no-pair case returned None, and a two-black-image regression likewise returned None instead of identity gamma. After the port, the fixture matches bit for bit and the image-level regression returns [1,1]. The existing LU backend, exponent clamp and byte LUT remain in use. This verifies equation construction; it does not prove native decomposition, camera projection, thumbnail pixels, solved gamma or panorama pixel equality.

The first numeric fixture used decimal log inputs. A one-ULP decimal-parser difference in the Rust test reader changed a chain coefficient; this was a harness input difference. The final fixture stores input logs and expected values as IEEE-754 hexadecimal bit strings. Both the native and Rust probes therefore consume exactly the same input bits.

## Additional native solve comparison

The original decomposition and evaluation now execute from 0x3418d8 through 0x34196c, including calls 0x341dd4 and 0x342fec. Allocation and standard memory operations are stubbed; factorization and solve instructions run in the pinned ELF. All ten measured matrices complete, including the 65-camera case.

Seven solution vectors match the existing Rust LU bit for bit. Three cases (connected chain, complete graph and separate components) differ by at most one ULP. After the existing exponent clamp, a host comparison of all 256 LUT entries finds zero byte differences in these fixtures. This is bounded numerical evidence, not a guarantee that solver differences never affect a photo. No solver replacement is ported on the strength of these small cases.

Artifacts: [solve probe](../../research/photosphere/checkpoint205/native_gamma_solve_probe.py), [native solutions](../../research/photosphere/checkpoint205/native-gamma-solve.json), [Rust comparator](../../research/photosphere/checkpoint205/compare_native_gamma.rs), and [comparison](../../research/photosphere/checkpoint205/native-gamma-lu-comparison.json).

## Capture and gallery recovery

Workspace cleanup restored an earlier checkout and removed the later local-only commits named in checkpoint 203. The source at remote application main 222f37ea remained intact. This pass preserved the surviving edits, recovered all changed implementation files from that exact remote tree, and reapplied the missing local FOV/gallery changes onto it. The new application PR supplies durable remote source pins for those changes.

Camera1 session creation now uses the recovered device policy through the native FFI: HTC m7 family 56.69 degrees, motorola ghost 53 degrees, reported angles through 160 degrees, and 55 degrees above 160. Manual app calibration still wins; the original controller-configured millidegree field is not guessed from the render profile. Valid unadjusted camera H/V are retained; adjusted H or invalid V use the existing square-pixel/aspect calculation for V. Per-device calibration remains a measurement gap.

Gallery progress now distinguishes metadata, resolver preflight, new item creation, byte copying and final publication. The byte counter reports at 1 MiB steps and at the final byte, and notification callback failures do not abort a copy. Publication still completes only after MediaStore clears IS_PENDING. A provider call that blocks indefinitely can still block publication; this change supplies stage visibility and preserves the existing terminal-notification cleanup.

## Verification

- 269 baseline Rust library tests passed after restoring the current remote implementation.
- 308 local Rust tests passed across all 17 targets after the changes.
- The focused fixture test passed again after adding the complete-graph case.
- The FOV FFI regression failed on the absent operation, then passed with device, configured-value, exact-160 boundary and case-sensitivity coverage.
- The GalleryPublisher host harness first failed with no progress callbacks, then passed for 2,097,275 bytes, three increasing checkpoints, exact payload, observer failure isolation and retry URI reuse.
- XML parsing and git diff checks passed.
- Public source-pinned validation passed: 308 default, 302 portable and 308 JNI Rust tests; Android JVM tests and lint; both release JNI libraries and debug packages; 16 KB ELF alignment; and all 28 Android instrumentation tests. Private diagnostics were merged through application PR 7 into PR 6.
- The merged application implementation was read back against the tested checkout; the [source readback](../../research/photosphere/checkpoint205/app-source-readback.json) records the compared file count and zero mismatches.

The previously supplied panorama was visually inspected locally. It contains large black unfilled regions as well as brightness discontinuities. A finished panorama without its source JPEGs and pose records cannot distinguish missing capture coverage from projection/mask faults. This checkpoint does not claim that those image defects are resolved.

No physical handset capture or timing comparison was performed. Remaining 1:1 gaps include solver parity beyond the recorded matrices, camera calibration/projection, the full fixed-point color/blend path, seam-cut ties, preview tracking, exact output encoding/EXIF and device-level UI/capture comparison.

# Checkpoint 359 — native AddImage status-5 pair producer joins native camera provider and solver

**Original build:** Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Previously missing link

Checkpoint 358 created fresh LinearCamera objects via the original constructor and four native clone calls, used the original provider+0x60 to append real child pointers, then read these via original solver provider/center/focal getters. However, **the 128-byte solver pair objects were fabricated** at the solver input, with status5 and endpoints directly written by the test.

Checkpoint 359 removes that pair-record injection. In **one persistent Unicorn ARM64 VM** the unchanged original source instructions now execute:

1. **Four fresh LinearCamera constructors and clone chains**, original provider child append, and retained native camera child records, as in checkpoint 358.
2. For five valid ordered image-index pairs, original AddImage `0x11de1c..0x11de4c` calls actual original `0x316e24` pair constructor, writes native initial full u32 status **10**, changes it to native **5** at `0x11de44`, and calls actual original `0x3171cc` append and `0x1246e8` copy constructor. Each resulting **128-byte record** is appended to the real estimator+0xf8 vector, with an original 3×3 float32 rotation, zero score, signed endpoints, and empty nested 28/36-byte vector headers.
3. Original solver cursor `0x128b10..0x128b38` reads these **original-created records** out of estimator+0xf8 with 128-byte stride, executes actual native predicate `0x31701c`, branches eligible on status5, and loads native signed image endpoints into X23/X22.
4. Original solver `0x128b3c..0x128b90` retains that source cursor's **X26 pair pointer and X23/X22 endpoint registers**, selects original native provider child via getter `0x3448d0`, and calls genuine child center `0x330ebc` and focal `0x330eb4` getters. The solver's original status5 branch then stops at `0x128d84` before residual generation.

No source-generated pair struct, source camera child struct, solver pair pointer, or solver selected indices are overwritten between phases. The original pair vector, native camera children, 8-byte child-pointer array and 36-byte camera metadata remain byte-for-byte identical through solver reads.

### Verification corpus

- 4 fresh camera FOVs: 62°, 74.5°, 91°, 105.25°; all 1600×1200
- 5 original native pair creations: (0,1), (1,2), (2,3), (0,2), (1,3) with test-supplied identity / ±30° Z camera rotations
- 44 pinned exact original ARM64 instruction words; 5 verified original ELF RELATIVE vtable slot targets
- Native output captures **exact test-supplied f32 input matrix words** and **original 128-byte constructed record bytes** to permit independent Rust differential checks
- Unlike checkpoint 358, source-original solver eligibility is verified from an actually original-constructed status5 record, not a synthetic `status=5` record.

## Strict remaining seams

This is **a single persistent virtual machine across manually initiated source-original bounded call windows**, not full continuous execution from Android Init/AddImage to solver completion. The **four camera FOVs** and **five pair image indices / 3×3 rotation matrices** are still supplied at native ABI boundaries. In particular, matrices are **NOT results of a source-executed descriptor matcher, native random sampler, RANSAC or refit**. Camera intrinsics come from real native fresh camera construction, not actual device sensor metadata.

- Original estimator/provider C++ constructors and owner config headers are not executed in this VM.
- Original provider vectors and the estimator pair vector have **test-preallocated capacity**; native C++ growth/allocator service paths are not covered by this joined experiment.
- Original provider config count callback `+0x20` is test-only; imported opaque C++ +0x28 pair-member copier is a declared test-only no-op for empty member arrays.
- Original imported `tanf` is a host `math.tan` approximation rounded to binary32, NOT Android Bionic.
- Synthetic solver 32-byte-stride sample table and eligible pair rotation inputs are still supplied. Original matcher, actual residual construction, Ceres optimization, score/status updates, corrected/calibrated camera variants, final seam and captured-device pixels are not source-executed.
- This original native chain does **not** demonstrate a status5→0 transition, nor establish full 1:1 panorama output parity.
- Rust companion tests remain isolated and **do not change production stitching**.

The original proprietary APK/ELF is checksum-pinned, used transiently in public `Persie0/Playground` Actions, then deleted. Only synthetic oracle metadata, test camera words and pair records are archived. Private repositories are exact-SHA read-only checkouts; no private Actions run.

## Next

Replace synthetic pair rotation matrices/indices using original descriptor matching → random sampling → refit dataflow in the same VM, verify actual nonempty nested residual generation and solver status decisions, then pursue device pixel parity.

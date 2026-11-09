# Photosphere checkpoint 370–372: source-owned point observations and three-image handoff

Original Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

## 370 — actual original vector append of a 28-byte point observation

The source original `0x122384` is the row append helper used from the AddImage grid/feature match path `0x11df1c`. Earlier checkpoints 23/33/34/44 statically established a 28-byte record: source (2×f32), target (2×f32), first/second image IDs (2×i32), scalar weight (f32). Original numerical consumers at `0x128e38` (GlobalFocalLength point residual) and `0x318990` (per-image weight aggregation).

Extend checkpoint368's **one persistent original ARM64 VM** with four original native-created LinearCamera children, real provider append, five source-native AddImage-created status5 pair records, real provider pose getters, solver and FOV. Unlike checkpoint368's test-written nested 28-byte vector header, call original `0x122384` with an explicitly **TEST-SUPPLIED** 28-byte row and the original first pair's point-vector owner. Assert that ORIGINAL native vector allocation/append writes an actual begin/end/cap header and exactly one 28-byte source row. Run the original status5 solver 28-byte-nonempty branch up to `0x128da8` (STOP before numeric row processing), then restore the original source-owned pair before original FOV finalizer.

The 28-byte row **content is still synthetic**; this experiment does NOT yet execute the original feature/grid matcher that produces row coordinates/weights. It specifically closes the row-vector *ownership/append* gap before executing the native solver branch. The original helper ABI must be verified with original source instructions; do not assert success on a failed native append.

The Rust companion uses a typed 28-byte ownership-safe row with exact source field order and separate scale variants: main source `sqrt(original_inliers / row_cap)` (ordinary finite f32 subset) versus the distinct grid-score path choosing literal `0.25` or `0.125`. Neither scale is silently substituted for the other. Native differential checks original source row bytes and the branch entry, with no C++ pointers leaked into Rust.

## 371 — third original AddImage prefix on retained native memory

Reuses the real 2-frame AddImage native VM and original feature/provider/rosette vectors from checkpoint367 **without restarting the VM**. Attempts a third AddImage with a new image descriptor/independent memory allocation (copy of the second synthetic shifted pixels), the SAME estimator, camera and pose source inputs, and provider count beginning at 2. Records source-created third owner/rosette camera/pose count at the source original 0x11d9cc wrapper-return boundary.

This is a **bounded third-image extractor/owner append probe**. The source procedure is stopped BEFORE image matching and graph registration; it does not establish natural index-2 pair creation, a full third original AddImage return, 28-point-row contents or real camera image parity. If the source fixture cannot support a third native append, capture the actual reason without fabricating a success or changing the branch.

## Validation approach

One combined public **Persie0/Playground** workflow: exact source-SHA read-only private checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, original APK/ELF checksum validation, bounded original native runs, then a single Rust library/integration batch on exact app SHA. Proprietary binary files are deleted before artifacts, and outputs contain only synthetic numeric data and PC observations. **No private repository GitHub Actions**.

Other remaining gaps include natural continuous matcher→provider pose update, real captured-frame pixel-center conventions, native model-created point/line residual content and Ceres, Bionic RNG/libm, seam provenance and device pixel equality.

## Verified source-original results

[Combined public Playground run #42611379414](https://github.com/Persie0/Playground/actions/runs/42611379414) **PASSED both original-native research stages** (the Rust stage is separately checked below). This replaced the initial bounded ABI mistake that passed `pair+0x50` as the receiver to `0x122384`: the original method actually expects **the complete 128-byte pair receiver X0** and a pointer X1 to the packed 28-byte observation. Passing the nested vector member itself entered an original C++ error path; no exception was bypassed or imported abort stub forged.

**370 native source:**

- Original source-produced pair record remained status 5 with image endpoints (0,1).
- Original native `0x122384` executed **61 original opcode hooks**, appended **one exactly 28-byte allocation** and wrote the original C++ begin/end/cap vector header.
- The bytes of that native-allocated row were precisely `000054410000dc4100008e410000f94100000000010000000000803e`, encoding 13.25, 27.5, 17.75, 31.125, first index 0, second index 1 and scalar f32 0.25. The coordinates and weight were **TEST-SUPPLIED**; the append/allocator were source-native.
- The subsequent original status5 solver executed `0x128d84 → ... → 0x128da8` using **the native-written vector header**, rather than an injected header; stops BEFORE the original nonempty residual body. The original pair header/record is restored before the previously verified FOV-finalizer copy.

**371 native source:**

- Reused the SAME VM after the first and second original AddImage operations, including the 25-match / 550-trial / refit / postlink path on the accepted second synthetic image.
- A third descriptor with a distinct native image allocation (but pixel bytes copied from the second synthetic image) entered the original AddImage `0x11d570`, cloned/retained its original feature model and advanced **both** original provider counts from 2 to 3 without host branch overrides.
- Reached the ORIGINAL feature-wrapper return **`0x11d9cc`**, with an original third feature-owner vector length 3 and **three cameras and three poses in each of the two original rosettes**.
- The hook stops at the third wrapper return and does not execute the third high-level matcher, RANSAC/refit, reciprocal graph insertion, or pair construction. **No natural index-2 pair status is asserted.** This is a proven session cardinality/owner handoff, not an end-to-end third AddImage.

The Rust production panorama renderer remains unchanged. Real device metadata/pixels, original Bionic RNG, real matcher-produced 28-byte observation weights, nonempty residual numeric body and Ceres remain open.

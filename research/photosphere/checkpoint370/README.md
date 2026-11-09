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

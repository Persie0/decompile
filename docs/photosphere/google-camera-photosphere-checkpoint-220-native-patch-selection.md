# Photo Sphere checkpoint 220 — native patch-selection corrections

[The complete findings](../../research/photosphere/checkpoint220/native-patch-selection.md) correct checkpoint 19's interpretation of matcher field `+0x128 = 30`: it specifies world-latitude bin boundaries, not accepted matches per pyramid level. The matcher scans adjacent target bins, retains the previous record minimum for the descriptor ratio, accepts eligible singleton candidates, and emits matches without the Rust baseline's 30-output cap or target deduplication.

The separate higher-level matcher configuration supplies a point-row cap of 35. The native point multiplier is binary32 `sqrt(original_inlier_count / 35)` without a numerator clamp. The original support count can exceed the number of spatially retained rows.

The findings pin the original APK/ELF hashes, raw instruction addresses, latitude arithmetic and boundaries, candidate order, acceptance state and concrete configuration lineage. This is static evidence and arithmetic reasoning; no new whole native matcher execution or device validation is claimed. Equal-key library-sort order, the full spatial reducer, actual camera/lens projection and solver equality remain open. This research commit changes no app code.

# Checkpoint 220 — native patch selection corrections

The [native patch-selection findings](native-patch-selection.md) correct three earlier registration interpretations against the pinned original ARM64 instructions:

- Matcher field `+0x128 = 30` is the latitude-bin boundary count, not a per-level match cap.
- The descriptor comparator retains the previous record minimum, not the conventional second-nearest distance. Candidate order therefore affects acceptance.
- The separate point-row configuration supplies cap `35`; the point residual multiplier is binary32 `sqrt(original_inlier_count / 35)` without clamping the numerator.

This checkpoint is static research. It includes arithmetic examples and instruction addresses, but no new original-code execution, Android validation, device capture or full registration parity claim. Native equal-key sorting, spatial reduction to 35 rows, concrete camera/lens projection and full solver equivalence remain open. No APK, ELF or copied decompiled function body is included.

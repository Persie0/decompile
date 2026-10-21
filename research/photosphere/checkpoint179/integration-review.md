# Final integration review

Reviewed the three task briefs, combined final-review-package.diff, cache implementation/review reports, blend fixture provenance/report, corner UI report, and current production/test sources. This is an independent static review; no production edits or GitHub operations were made, and no broad test matrix was rerun.

## Verdicts

| Area | Specification | Code quality |
| --- | --- | --- |
| Complete inverse-plane helpers | Approve | Approve |
| Guidance manager cache | Approve | Approve |
| Persistent corner badge and instrumentation | Changes requested | Changes requested |

No critical findings. Three important findings affect the Android addition; one previously reported minor benchmark limitation remains.

## Important findings

1. **Every localized bitmap assertion has an undersized destination array for its requested stride.** `engine/android/app/src/androidTest/java/at/persie0/photosphere/GuidanceOverlayTest.kt:60–63` allocates `(right-left)*(bottom-top)` pixels but passes `bitmap.width` as the `getPixels` output stride. For the first corner ROI, the array has 7,800 entries, while the last requested row ends at `59*400+130 = 23,730`. Android's destination-array bounds validation therefore throws before any assertion can verify the drawing. All current ROIs have this problem. Use `right-left` as the packed output stride. Android instrumentation remains unverified, so the old green run cannot cover this failure.

2. **The corner test assumes pixel geometry that changes with device density/font scale and layout direction.** `GuidanceOverlayTest.kt:21,37,46` fixes a 400x300 pixel view and corner ROI x=270..400/y=0..60, while `GuidanceOverlay.kt:110–146` scales badge width, text, inset, and icon placement with device metrics. At common 2x density, the badge's left-side blue icon is well left of x=270; the test fails even with a correct badge after finding 1 is fixed. RTL moves the badge to the opposite corner. The right-edge ROI also ceases to cover the arrow at sufficiently large density. Use a controlled density/font-scale/layout-direction context and dimension the view/ROIs in dp, or derive suitable independent ROIs from device metrics. Keep the corner ROI separate from the center marker and the edge ROI separate from the badge so these remain meaningful regression tests.

3. **Clamped RTL text can draw over the directional icon.** `GuidanceOverlay.kt:145,172–178` moves the icon to the badge's right side in RTL but always measures/clips the text against `rect.right-horizontalPadding`. In a narrow overlay or with a large font, after text reaches the minimum size and badge width is clamped, the text's drawable range includes the icon's full region. Text is drawn after the blue arrow/ring and can obscure it. Reserve the icon and gap from the RTL text right boundary (`iconX-iconSize/2-gap`) and clip/ellipsize within the resulting text rectangle. Add a controlled narrow-view/large-font RTL test that distinguishes the icon from text/background pixels.

## Approved areas and integration reasoning

The full-plane helper validation (`fixed_point.rs:96–134`) rejects source dimensions below 2x2, independently validates both destination axes as 2N-2 or 2N-1, checks arithmetic and buffer/stride bounds, and completes before destination mutation. The horizontal/vertical access patterns remain within the validated ranges, including truncated final axes. Padding is untouched. Horizontal narrowing preserves -32768. Signed reconstruction adds the raw vertical value before the single final clamp (`:240`), and byte reconstruction uses the existing signed-base-byte and Q7 rule (`:282–289`). The shared small mathematical helpers are reasonable and the code remains isolated: a source search found only definitions and tests for the new full-plane entry points, with no production RGB calls. Numeric fixture tests cover the required minimum dimensions, extent variants, padded signed input/output, minimum-sentinel saturation order, signed byte bases, rounding thresholds, and error atomicity. Fixture provenance explicitly identifies SHA-verified original-oracle numeric outputs rather than self-generated expectations. The parent reports 144 signed plus 144 byte original-ELF cases passed; these are supporting evidence, not a claim that I reran them.

The cache (`ffi.rs:856–970`) is one thread-local entry, keyed by exact FOV/pitch bits, coverage policy, and the full ordered captured sequence. A miss builds and validates a fresh manager, then replaces the entry; unknown/duplicate IDs and invalid geometry preserve the preceding entry. Invalid directions return before cache access. Every hit still executes `evaluate_capture` with the current direction and freshly derived gate. The legacy top-level angular-speed fallback retains its precedence. Complete parsed-response comparisons and build-count tests cover live inputs, key changes, capture edits, and invalid requests followed by valid input. No process-wide lock or unbounded map was introduced.

For the badge, normal-size LTR rendering uses the selected projected hint, keeps the original ring/edge geometry, draws the edge chevron last, and uses a dark background plus blue cue and readable resource-backed direction. Paint style is set to fill before the badge/arrow, the center-ring branch restores fill, opaque text/icon color assignments reset alpha, and the next frame resets the reticle stroke; no additional paint-state defect was found. Accessibility text assignment is conditional on a changed string, avoiding unchanged announcements on each draw. The RTL placement itself mirrors correctly; the text bounds defect above blocks approval of the promised narrow/large-font RTL behavior.

## Minor limitation

The benchmark in `ffi.rs:1775–1815` omits `coverage_guidance`, so it measures the legacy default policy. This was already identified in `research/cache-task/review.md`. Keep its reported results labeled accordingly or measure coverage policy separately before using the timings to characterize production coverage guidance. It does not block cache correctness approval.

## Verification status

Android compile, the added instrumentation tests, and a post-change emulator screenshot are **pending**. The earlier public 20-Android/45-JVM run predates these changes. The parent owns the current complete Rust matrix; this review does not mark that run complete. Final Android approval requires the three fixes above plus fresh compile/instrumentation evidence and visual inspection. No production pixel-parity or phone-speed claim is supported by this review.

## Scoped fix review, round 1

Reviewed only `research/corner-ui-fix-review.diff` and the updated corner report against the three original findings. All three original production/test defects are addressed: packed ROI reads use ROI width as stride; view dimensions and assertion regions scale with density; RTL text clipping ends before the icon and its gap. The center and edge assertions remain spatially separate. The production RTL fix is small and correct.

**UI production specification: approve. UI quality including the new regression test: changes requested**, for one new important test defect introduced in this fix round. Android compile/instrumentation remain pending.

- The new `rtlNarrowLargeFontBadgeKeepsArrowClearOfText` test locates its badge using exact equality to translucent `Color.argb(220,12,18,27)`. ARGB_8888 canvas output stores premultiplied channels, and unpremultiplied pixel readback can differ from that input color by rounding (green 18 can read back as 19). Consequently this scan can leave `badgeRight=-1` for a correctly rendered badge. Locate dark pixels using a narrow alpha/channel range or determine the badge bounds independently. This only concerns the new test; the production background is correct.
- Make that test decisively reach the old text-over-icon path. At width165dp, the text area is 105dp and the adaptive size can shrink to its minimum; depending on font metrics the label may fit or only intrude into the 6dp gap, allowing the pre-fix clipping bug to pass the icon assertion. A width120dp/height160dp case at fontScale1.7 provides a clearly constrained text area and keeps the icon region vertically separate from the central reticle. This is a targeted strength improvement for the original finding, not an expansion of review scope.

The parent reports that the previously minor benchmark limitation has separately been corrected to measure `coverage_guidance: true`, with actual host measurements. That change does not alter production cache logic; timing execution was not rerun by this reviewer.

## Scoped fix review, final round

Reviewed `research/corner-ui-final-test.diff` only for the remaining RTL-test finding. **UI specification: approve. UI code quality: approve.** No unresolved critical or important static-review findings remain.

The new test identifies the translucent badge with alpha/channel tolerances, removing dependence on exact premultiplied color readback. Its 110x160dp view at fontScale1.7 makes the label substantially wider than the available text area; the explicit minimum-size measurement assertion confirms the width clamp is exercised. The icon ROI remains spatially separate from the central reticle, requires the blue cue, and rejects bright white text in that cue's region. Packed ROI stride and density scaling are preserved. The previously approved production clipping change is unchanged.

These are source-review approvals. Android compilation, actual instrumentation execution, and post-change visual inspection remain **pending**; no passing Android result is inferred from this review. Full-plane and cache specification/quality approvals remain unchanged.

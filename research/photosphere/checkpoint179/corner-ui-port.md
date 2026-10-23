# Next-scan corner cue implementation

## Changes

- `engine/android/app/src/main/java/at/persie0/photosphere/GuidanceOverlay.kt` draws a compact, translucent dark badge at the top end of the overlay for every valid selected target. It includes a blue arrow aimed from the same preview center bearing as the selected hint and readable `Next scan · [direction]` text. Center targets use a blue ring and dot. Badge dimensions use density and scaled density, fit within the overlay with a 12dp inset, and mirror to the top-left in RTL. RTL text is clipped before the icon so a narrow badge cannot paint text over the arrow. Existing target projection, selection, center ring, and edge-chevron geometry are unchanged; the badge is drawn before the edge chevron so the chevron stays visible if they meet. Accessible direction is localized and only changes its content description when the direction changes.
- `engine/android/app/src/main/res/values/strings.xml` adds the badge, eight direction sectors, and accessibility strings.
- `engine/android/app/src/androidTest/java/at/persie0/photosphere/GuidanceOverlayTest.kt` checks the front-center cue in a density-derived top-end ROI, checks its readable center direction, and independently checks the right-edge chevron ROI and rightward accessibility direction for a behind-camera target. A 110dp-wide, large-font RTL case proves at runtime-measured minimum text size that the label plus icon cannot fit, then verifies the blue cue remains visible and white text does not overlap its icon. The badge scan tolerates premultiplied-channel rounding. The corner check does not use a global blue-pixel assertion. ROI reads use their own row stride and derive physical bounds from density.

## Verification and limits

- `git diff --check` passed in `engine/`.
- Python XML parsing passed for `strings.xml`.
- Android instrumentation tests and compilation were not run here because the Android SDK is not available in this environment. The added instrumentation assertions need the root CI/emulator run before they can be considered passing.
- The supplied baseline screenshot `research/current-capture.png` was inspected; it has no persistent corner cue. No post-change emulator screenshot is available from this task.

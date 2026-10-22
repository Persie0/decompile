# Checkpoint186: capture UI and service regression review

## Scope

Read-only review of the current `engine186` baseline (`0e62aef`) and its
uncommitted host-orientation changes in `CaptureActivity.kt`,
`CaptureGeometry.kt`, and `CoverageOrientationPolicy.kt`. The review checked
the named stable capture header, selected-target corner guidance, RenderService
terminal notification cleanup, and Android mapping of measured seam progress.
No product files were changed for this review.

## Finding

**P3 — The host roll rejection reuses an aiming message that can be misleading
when the target is already centered.** In `CaptureActivity.kt:304–317`, a
non-polar hit with a rejected host orientation changes `capture_allowed` to
false and sets `host_orientation_rejected`. In `:336–339`, that flag selects
the same `rotate_device` message used for native orientation failures. The
string at `android/app/src/main/res/values/strings.xml:35` says “Rotate the
camera to line up the target.” At a centered hit, the target itself is already
lined up; the actual action is to roll the phone back into the saved plan's
allowed axis class. `GuidanceOverlay` continues to show the selected target
and its next-scan badge from the native guidance state (`GuidanceOverlay.kt:48–69,
111–123`), so it does not explain that the roll class is what blocks capture.
The static footer does mention rotating around the lens, but it does not say
that the current axis is blocking an otherwise centered shot.

Recommended follow-up: use a host-policy-specific status string such as
“Level the camera to match the starting orientation” when
`host_orientation_rejected` is true. The fixed two-line status field can
accommodate this without changing the preview's vertical position.

## Named behavior checks

- **Stable header: retained.** The header still consumes system-bar insets,
  and `status` uses a fixed two-line allocation (`CaptureActivity.kt:92–125`).
  Host rejection changes only the text selected in the existing status slot.
- **Corner guidance: retained.** The selected target still uses its edge inset
  and the “Next scan” badge/edge arrow path. The host policy changes only
  `capture_allowed` and adds a diagnostic field; it leaves target states and
  coordinates intact. This is why the status-copy issue above is visible.
- **Terminal notification cleanup: retained.** `RenderService` remains
  unchanged by the host-policy diff. At terminal completion it removes the
  foreground notification ID 42 before publishing the separate ordinary
  result notification ID 43 and stopping the service (`RenderService.kt:118–128,
  214–216`).
- **Measured seam progress: retained.** The Rust seam builder emits stage-local
  completed/total source counts (`src/seam.rs:456, 483, 524, 560`); the service
  maps `seams` to the “Finding seams…” label (`RenderService.kt:202–205`,
  `strings.xml:42`). The host-policy changes do not touch the service or this
  progress path.

## Validation and limits

This was a static read-only review. The focused Android unit-test command was
attempted with:

```sh
bash gradlew :app:testDebugUnitTest --tests at.persie0.photosphere.CoverageOrientationPolicyTest
```

It could not run because the wrapper tried to download Gradle 8.9 and network
access was unavailable. The wrapper file is also not executable directly in
this workspace, so it was invoked through `bash`. The existing orientation
policy test source was inspected, but no Android test result is claimed here.

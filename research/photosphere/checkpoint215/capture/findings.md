# Checkpoint 215: original capture metering and camera handoff

## Source and scope

This capture-side comparison uses the recovered Google Camera 8.8.225.510547499.09 Java archive, SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65` (12,693,580-byte ZIP; 11,855 Java files), and the source audit documented in `docs/photosphere/google-camera-photosphere-checkpoint-182-183-capture-quality.md` and `research/photosphere/checkpoint183/original-exposure-metadata.md`. It describes the inspected legacy Camera1 Photo Sphere path, not every GCam mode, camera backend, or device.

## Findings

- The original Photo Sphere Camera1 configuration sets focus/flash/scene, a 30-fps-containing preview range, still/preview sizes, and JPEG quality 100 (`p000/ewt.java:50-74,108-120`). It does **not** set AE lock or AWB lock. Generic Camera1 code can apply these locks when capability markers and request flags are present, but Photo Sphere leaves the flags false; the stock Camera1 Photo Sphere path is therefore unlocked in the inspected setup. This is source evidence, not a measurement that every device continuously varies exposure.
- The original still path accepts a preview frame, calls native `AddImage`, then starts an asynchronous still-capture worker (`p000/exp.java:986-990,1031-1043`). The worker requests a still with shutter/JPEG callbacks (`p000/exm.java:262-264`). No explicit Camera1 AE-convergence callback, stable-frame counter, or deliberate post-parameter settling delay appears in this path. The JPEG callback resumes preview and continues asynchronous JPEG writing; it does not apply source-exposure compensation (`p000/exk.java:20-48`, `p000/ewo.java:176-191`). Camera1 has no standard measured AE-convergence callback, so the code evidence cannot establish how many frames a particular driver needs to settle.
- Photo Sphere later reads the saved JPEG's EXIF `ExposureTime` to tune the gyro movement threshold (`p000/ewo.java:205-222` → `p000/exr.java:19-31`). That value is not fed into the render brightness solver and the Java output-metadata writer does not merge source exposure/ISO/WB into panorama metadata. The separate native GammaAdjuster is a post-capture rendering correction, not an AE/AWB lock or a guarantee of uniform brightness.
- Ordinary Photo Sphere chooses a still size near 3000 px, prefers 4:3, and pairs a preview under 640 px near 320 px. Its native reset FOV normally comes from `Camera.Parameters.getHorizontalViewAngle()` plus device/outlier handling, or a positive `field_of_view_millidegrees` override; Init computes a separate FOV and does not read that override (`research/photosphere/checkpoint183/ordinary-intrinsics-followup.md`). The ordinary path uses Camera1's current selected camera. The static source does not establish runtime FOV stability across all camera/device sessions, but it does not show an intentional per-shot zoom/FOV change in the inspected Photo Sphere configuration either.
- Preview/sensor rotation and still JPEG orientation are distinct paths. The Camera1 Photo Sphere setup applies display orientation for preview; `ProcessFrame` output supplies the pose sent to `AddImage`, while the later JPEG callback independently reads the live sensor filter for `orientations.txt` (`research/photosphere/checkpoint183/original-pose-handoff.md`). The caller does not pass that matrix into the still callback. Generic Camera2 JPEG_ORIENTATION code exists but is not evidence that a given legacy Camera1 Photo Sphere session rotated JPEG pixels that way. Therefore no specific JPEG raster rotation or dark/missing-region cause should be inferred from display orientation alone.

## Implication for the host's one-preview-callback gate

The host's stateless 214 policy reads the camera's current AE/AWB lock values, writes only supported unlocked controls, and waits for a preview callback after a change before capturing. That callback is a reasonable minimum application barrier: it establishes that the parameter write was followed by live preview delivery before the still request. It is **not** equivalent to AE/AWB convergence and does not recreate a behavior found in stock Photo Sphere, which leaves these controls unlocked. The available original source gives no basis to prescribe a larger fixed number of preview frames or milliseconds as an exact stock parity value.

Recommendation: keep the one-callback barrier as the bounded host quality improvement unless device traces demonstrate a stale first post-lock still. Do not describe it as full exposure settling, stock parity, or the explanation for any particular dark frame. If convergence quality is the target, validate with timestamped preview/luma and still EXIF across representative Camera1 drivers; Camera1 source alone cannot supply a convergence threshold. Continue propagating requested-parameter failures as implemented rather than silently treating a rejected supported lock as success.

## Evidence limits

No original-device trace with per-frame AE/AWB state, actual source JPEG exposure metadata, or a before/after changed-lock capture pair was available. The code audit proves the stock Photo Sphere lock policy and lack of an explicit settle step; it does not prove a particular user's missing pieces, dark frame, sensor-to-JPEG pose delta, or amount of exposure drift.

### Primary reports

- `docs/photosphere/google-camera-photosphere-checkpoint-182-183-capture-quality.md`
- `research/photosphere/checkpoint183/original-exposure-metadata.md`
- `research/photosphere/checkpoint183/original-pose-handoff.md`
- `research/photosphere/checkpoint183/ordinary-intrinsics-followup.md`

# Checkpoints182–183: capture quality and native investigation

Target: Google Camera 8.8.225.510547499.09. These continuations used six parallel Luna workers for camera geometry, exposure, service lifecycle, seam coverage, native numerical behavior and original fixture restoration, followed by independent reviews. Every conclusion below distinguishes reproduced behavior, source evidence and remaining uncertainty.

## Implementation and validation status

Independent implementation source is `89978045c5833bb9b3723153a67026bdcae089de`, following checkpoints `9b50b50282f13e8f52d8f02ebc4766aa0361f3a3` and `54a26a2faae16d3358e1bd567c87da5d3bec70a5`. Both feature branches retain the source; main is unmerged. The version is0.7.0/code7.

The fresh local all-target Rust run passed271 tests in14 suites with no failures or ignored tests. The pure Kotlin/JUnit run passed50 tests. Android compiler, lint, both release JNI ABIs, instrumentation and the complete packaged camera flow are running from that exact source in [Playground39702138937](https://github.com/Persie0/Playground/actions/runs/39702138937). No new APK is described as verified until that run succeeds. Public output contains no original binary, personal panorama or private build artifact.

**Follow-up:** that run passed all Rust/JVM/lint/native-build checks and25 Android tests; the camera UI smoke was blocked by a Pixel Launcher ANR before capture. [Checkpoint184](google-camera-photosphere-checkpoint-184-gamma-source-order.md) records the exact failure, bounded emulator handling and a subsequently proved gamma source-index defect/fix in sourcefd53435c. Its new source-pinned validation supersedes this pending status; source89978045 was not released as a verified APK.

| User-visible problem | Reproduction and implementation | Evidence / boundary |
| --- | --- | --- |
| Preview jumps when top text changes | Reserve two font-scaled status lines and single-line title/count; test actual SurfaceView bounds across blank, long and narrow layouts | [Plan and scope](../../research/photosphere/checkpoint183/app-continuation-plan.md); Android test pending in the pinned run |
| Finding seams gives no measurable progress | Emit actual completed source passes,0/N throughN/N; report final completion after map/crop/distance construction; compare complete JPEG bytes with and without callback | `tests/stitch_progress.rs`; no guessed elapsed-time percentage or deliberate UI delay;200ms polling can miss short intermediate states |
| Foreground card remains at Saving to gallery | Remove foreground notification42 when the render queue drains; post terminal result as ordinary notification43, with no ongoing flag or progress bar | [Lifecycle](../../research/photosphere/checkpoint183/service-lifecycle.md), [independent review](../../research/photosphere/checkpoint183/service-final-review.md); actual gallery/notification instrumentation pending |
| Capture targets can use the wrong orientation | Begin-time plan axes and pre-first-source live axes could differ after rotating the phone; v2 gating now uses persisted initial pose until a first source exists | [Geometry](../../research/photosphere/checkpoint183/geometry.md), [fix](../../research/photosphere/checkpoint183/geometry-fix.md), [review](../../research/photosphere/checkpoint183/geometry-final-review.md); v1 display-based behavior remains versioned |
| Black seam holes despite valid source coverage | A14-view,82° synthetic sphere has zero geometric holes but previously92 multiband seam holes at2048×1024; preserve first valid source RGB across bounded groups for pixels below the base-weight threshold | [Coverage reproduction](../../research/photosphere/checkpoint183/coverage-holes.md), [review](../../research/photosphere/checkpoint183/coverage-final-review.md); normal weighted pixels retain their calculation |
| Brightness/white balance shifts between photos | Lock only supported Camera1 AE/AWB controls after first-shot AF and pre-shutter acceptance; retry after driver rejection and reset after camera release | [Exposure](../../research/photosphere/checkpoint183/exposure.md), [review](../../research/photosphere/checkpoint183/exposure-final-review.md); this is an intentional quality improvement, not demonstrated stock PhotoSphere lock behavior |

The supplied2048×1024 JPEG was inspected locally. Both uploaded names contain identical423,552-byte content, SHA-256 `dd50869a53aeeb547c5867dace0bfa16d50a4430236b03577def5dc3a224a203`. There are110,251 exact-black pixels (5.2572%), visible wedges and broad brightness transitions. No EXIF, XMP, session or source-photo sidecars accompany it. Black pixels also include legitimate dark scene content; the synthetic92-pixel defect does not quantify all black regions in this panorama. No raw personal image was published.

The geometry probe's wrong-axis landscape plan at±30° leaves852/64,800 sampled one-degree rays uncovered; matching axes leave zero in that fixture. Other pitches/directions behave differently. Neither that probe nor the seam reproduction proves which transition occurred in the supplied capture.

## Corrected original FOV and camera ownership

The55°/65°/45° JPEG registration sweep at native`0xf1d48` belongs to the exported `CalibrateFieldOfViewDeg` path at`0xf0784`. It is not proof of ordinary capture or per-source FOV. This explicitly supersedes broader source-camera interpretations in180/181; older reports remain preserved.

The fresh whole-archive Java trace in [ordinary intrinsics](../../research/photosphere/checkpoint183/ordinary-intrinsics-followup.md) joins the ordinary path:

- `exm.m8003a()` supplies `ResetForPhotoSphereCapture(String,float)`. A positive dynamic `field_of_view_millidegrees` setting takes precedence; otherwise the legacy camera horizontal view angle passes through `exd` device/outlier handling.
- Separate `Init(width,height,fov,callback)` at `foc.java:734–744` uses the camera capability horizontal FOV through `exd` and does not read that dynamic override. Init and Reset can therefore receive different FOV values.
- Dimensions also enter `ProcessFrame`; filtered sensor rotation enters `SetFilteredRotation`. Neither is an extra ordinary Reset argument.
- `eym.java:40` writes a positive calibration result to `photoSphereCalibratedFieldOfView` after capture. This is the only occurrence of that key among11,855 Java files: no reader joining it into ordinary Reset was found.

Recovered182 static ownership joins the Reset return object to the exact singleton slot read by FinishCapture. Its child mode accessor returns ordinary PhotoSphere ID0; the equirectangular camera getter selects the corresponding collapse branch. Queue configuration value2 is not a projection ID. This is a static ownership proof, not a complete live-session native oracle.

The [ordinary native source-camera follow-up](../../research/photosphere/checkpoint183/ordinary-source-camera-followup.md) confirms Reset's scalar slot write, ProcessFrame dimensions, AddImage's9-float input and returned destination path, and the later Java still-JPEG write to that path. It also corrects a Java-signature inference: this ELF's Init JNI entry does not read its incoming integer dimension arguments before overwriting them. The hidden AddImage vtable method is still not joined to an actual per-JPEG camera constructor or shared FOV reader.

## Native numerical work

The restored4,286,776-byte ELF has SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The12,693,580-byte Java ZIP has SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65` and passes ZIP integrity. [Fixture restoration](../../research/photosphere/checkpoint183/artifacts.md) records the verified reconstruction.

[Native color probe](../../research/native_color_probe.py), [numeric vectors](../../research/183/native-color-vectors.json) and [port contract](../../research/183/native-color-port.md) directly execute the signed base residual, two higher-level16-bit scalar updates and inverse Q22 Y/Cb/Cr→RGB loop. Independently authored Rust helpers and nine color tests pass. These helpers remain private to their module and outside the production RGB renderer until complete builder, extents, phase and sampling contracts are proven.

The inverse oracle covers131,072 pixels: Cb outer, Cr inner, each0…255; two shared-chroma pixels per pair with Y=(Cb+Cr)&255 then255−Y. Exact RGB output SHA-256 is `4bb01a923def3f2b5dc11b12dafabb34d79a6699380816dbd90cf8ea39c96ca6`, FNV-64 `ceb0bf50aec6345e`. The probe compares every pixel with the independent formula. The earlier182 digest `b553…`/`d7b9…` remains historical and unreproduced because its exact input packing was lost; the fresh corpus never assumes that constant.

The [fresh resize probe](../../research/photosphere/checkpoint183/native-resize-followup.md) recreates equal-size gray,9×3→8×2 gray and interleaved RGB inputs through the original gamma-aware initializer/row core. After correcting AAPCS64 stack-slot spacing, the whole`0x39e91c` RGB wrapper also runs and matches the direct core and three separately executed native planes. The exact RGB SHA-256 is `127afe0475ff470f1389e2efecd27cd4dbf969ef4d31a080df45aad4b4835b8d`. State offset0x28 is a Q30 destination-area/source-area normalization scale, not a phase. These fresh cases do not recreate all216 earlier cases or justify production integration on their own.

## Further original lifecycle and exposure traces

[Original processing lifecycle](../../research/photosphere/checkpoint183/original-progress-lifecycle.md) traces the full Java archive: ProcessingService updates one ongoing ID2 and removes it in `onDestroy` after queue drain. PhotoSphere finishes native render/XMP synchronously within its task, schedules a separate capture-session save, queues an image-shadow barrier and fires listeners. The barrier is not proven to join the exact final gallery-publish future. The host intentionally awaits its own gallery publication before persisting complete, then removes foreground ID42 and posts result43.

[Original exposure metadata](../../research/photosphere/checkpoint183/original-exposure-metadata.md) confirms Camera1 JPEG quality100 and default unlocked AE/AWB. Source `ExposureTime` tunes movement rejection; no Java path feeds it into the photometric solve or copies exposure/ISO/WB into the output panorama EXIF. The original renderer has a separate GammaAdjuster stage. None of this promises uniformly exposed pixels, so the host's supported first-shutter metering lock is recorded as a deliberate quality improvement.

[Original pose handoff](../../research/photosphere/checkpoint183/original-pose-handoff.md) traces the accepted ProcessFrame matrix into AddImage before an asynchronous still capture, then a separate live sensor-filter read in the JPEG callback for `orientations.txt`. No shutter timestamp joins those reads in the inspected Java. That distinction is established; movement between reads and a defect in the supplied panorama are not. Generic Camera2 JPEG_ORIENTATION code is a separate backend boundary and does not prove which raster orientation this PhotoSphere session used.

## Preserved earlier findings and open boundaries

[Recovered182 ledger](../../research/photosphere/checkpoint183/recovered-182-findings.md) retains the prior216-case Q30 single-channel downsizer,40-case RGB path,15-case whole forward reduction,288 scalar/36 SIMD higher residual cases, expanded flow sampler, projection-owner proof, FOV calibration correction, target-lattice gaps and exposure-pose handoff. A workspace reset removed those uncommitted raw probes. They are identified as earlier observations, not silently relabeled fresh183 runs; recreated probes are kept separately. This distinction includes the old native-color checksum and temporarily failing fixture that the fresh oracle corrected.

The crop coverage report has a pre-existing limitation: it caps the full-sphere covered count by cropped area rather than recounting valid pixels inside the crop. It can overstate cropped coverage. The seam fallback review records this separately; black RGB counts cannot replace a geometric validity mask.

Still open: complete fixed-point color-pyramid integration; ordinary per-JPEG native camera ownership and intrinsics; whole optimizer/flow iteration and other capture graphs; and original-device source images, sensor/exposure timestamps, UI and timing comparisons. The app fixes, scalar oracles and emulator tests do not establish complete1:1 parity. Subsequent worker reports and the final pinned CI outcome are appended to this checkpoint.

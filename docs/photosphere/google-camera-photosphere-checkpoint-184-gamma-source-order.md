# Checkpoint184: correct gamma source ownership

The native sample producer and executed coefficient oracle expose a real source-index error in the independent renderer. Gamma correction could darken an already darker source and brighten the lighter one. The minimal port now associates each normal-equation diagonal with that image's own logged overlap mean.

Implementation source: `fd53435c233dd29dc2c3a9fc357940065c39a3fa`, version0.7.1/code8. Both feature branches retain this source; main remains unmerged. It adds only the photometric correction, one public-renderer regression and version metadata after0.7 source89978045. The fresh local all-target run passed272 tests in15 suites. [Pinned Playground39704390980](https://github.com/Persie0/Playground/actions/runs/39704390980) is checking all three Rust configurations, Android compiler/lint, both rebuilt release JNI ABIs, instrumentation and the complete camera flow. The new APK is not described as verified until that run succeeds.

## Why the symbolic formula was misleading

[Native source ownership](../../research/photosphere/checkpoint183/native-gamma-order.md) traces the original producer at0x3410fc–0x34114c: native `sum[row,column]` contains the column camera's luma. The solver loads its transposed cell for diagonalMii, so that diagonal uses camera i's own logged mean. The Rust collector stores the row camera's luma instead. Copying the native transposed-log formula while retaining Rust's row-owned storage exchanged the diagonal sources; the symmetric cross term and identical-brightness tests concealed the error.

The fix keeps the Rust collector's existing representation, names the two logs by source identity and puts each source's own log on its diagonal. It leaves pair sampling, thresholds, counts, cross term, RHS,1e-6 anchoring, clamp and RGB LUT unchanged. [Independent review](../../research/photosphere/checkpoint183/gamma-fix-review.md) found no blocker.

[Executed original coefficient span](../../research/photosphere/checkpoint183/native-gamma-order-oracle.md) runs0x3416ac–0x3417c4 in the hash-verified ELF with explicit two-camera statistics. Matrix byte SHA-256 is `609a3dd76922d83d55fd53aaab716c8bb8c921d072cc4f1e408b777ba9ebcb92`; RHS SHA-256 is `e1bdbf186478b66d8884f4d518b524e94c400f0b213fe21166cdd10c61b0dca6`. No external calls occur in that span. This directly verifies native coefficients; native projection/sample collection and the complete native solver were not executed. Root independently reran the oracle and disassembled the producer/matrix instructions in `parent-gamma-disassembly.json`.

## Real-renderer reproduction

The [public-API fixture and RED/GREEN logs](../../research/photosphere/checkpoint183/gamma-order-reproduction.md) render partially overlapping128×96 gray sources at−20°/+20°,90°×60° FOV, into a512×256 JPEG. The probe pixels lie in each source's exclusive region and a separate shared overlap. Root independently decoded the stored JPEGs.

| Configuration | Dark-source pixel | Light-source pixel | Difference |
| --- | ---: | ---: | ---: |
| Gamma disabled |100|120|20|
| Before fix |93|128|35|
| Corrected source ownership |108|113|5|

The gamma report changes from approximately1.07068/0.91223 to0.91223/1.07068. The shared central pixel is110 without gamma and111 with gamma. The integration test first failed on the old source association, then passed after the fix; it checks actual JPEG pixels and exponents for both brightness assignments. It does not merely repeat the implementation formula.

This establishes a software cause of brightness amplification. No original source JPEGs/session metadata accompany the user's final panorama, so the exact share of its variation due to this bug, AE/AWB metering, lens/projection differences or scene motion remains unmeasured. The supported first-shutter metering lock from183 is a separate, deliberate quality improvement.

## Preserved follow-up investigations

- [Original Camera1 raster request](../../research/photosphere/checkpoint183/original-camera1-raster.md): the PhotoSphere Camera1 adapter separately applies preview display orientation and requests `setRotation(0)`. This does not prove a vendor's returned raster/EXIF or the backend used by an unknown session.
- [Normal AddImage vtable target](../../research/photosphere/checkpoint183/add-image-vtable-followup.md): Reset's current owner and slot+0x18 resolve to0x10f6c8. Its direct body uses the transform and existing owner members; deeper virtual camera-construction association remains unresolved.
- [Original render progress mapping](../../research/photosphere/checkpoint183/original-progress-transform.md): native clamps normalizedp to[0,1], maps render to20–95% with float32 arithmetic, adds0.5 and truncates to integer. This closes the outer range/rounding join; underlying stage weights remain unknown. The host's measured stage counters remain an intentional distinct UI contract.
- [Accepted-pose coverage](../../research/photosphere/checkpoint183/accepted-pose-coverage-followup.md):96 sampled pitch/FOV/roll combinations have no uncovered one-degree rays under the3.5° margin. Blocked45° roll diagnostics are preserved separately; grid sampling is not a formal continuum proof or device calibration.
- [Fresh native resize corpus](../../research/photosphere/checkpoint183/native-resize-corpus183.md):216 original wrapper calls,108 one-channel and108 RGB3, include tiny/equal/odd/padded layouts.144 cases each use source/destination padding; destination sentinels remain intact. The exact329,722-byte manifest SHA-256 is `ac94e34ef817a6ee55abc748d0281d037f903eca583358fc682161138170a971`. Root reran it independently. This fresh corpus is distinct from the lost182 vectors.

All earlier findings and corrected assumptions remain in [182–183](google-camera-photosphere-checkpoint-182-183-capture-quality.md), including the calibration-sweep scope, original exposure metadata, service publication boundary, pose timing and complete native-fixture hashes. Full fixed-point builder integration, ordinary per-JPEG intrinsics, other optimizer/capture paths and original-device pixel/sensor/timing/UI comparison remain open. Complete1:1 parity is not claimed.

## First Android attempt and retry scope

Source89978045's [Playground39702138937](https://github.com/Persie0/Playground/actions/runs/39702138937) passed271/265/271 Rust,50 JVM and25 Android instrumentation tests, lint, both release JNI builds and16KB alignment. The packaged camera smoke timed out before Start capture because the emulator displayed “Pixel Launcher isn't responding”. It did not produce a verified release. [Private diagnostics](https://github.com/Persie0/PhotosphereCleanroom/tree/ci/start-pose-39702138937/docs/validation/runs/39702138937) retain the exact window XML, failed smoke trace and passing instrumentation log; evidence commit3f3f8b53 has source89978045 as its sole parent.

The retry handles only that exact launcher ANR title by stopping the disposable emulator's launcher. It does not dismiss a PhotoSphere ANR or relax product assertions. It also includes the separately discovered gamma fix and new regression, so final validation uses the new source pin rather than reusing old app-code results. Public artifacts remain empty.

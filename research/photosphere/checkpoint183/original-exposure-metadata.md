# Original GCam Photo Sphere exposure and metadata path

## Source identity

This read-only trace uses `research/google-camera-8.8.225.510547499.09.zip`, SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65` (11,855 Java source files). The Java lines below are from the matching recovered archive; relevant copies are also in `research/photosphere/checkpoint183/p000/`.

## Capture control and JPEG writing

- `p000/ewt.java:50-74,108-120` is the Photo Sphere Camera1 configuration path. On initial configuration (`z == true`) it sets focus, flash and scene modes, frame rate, still/preview sizes, and JPEG quality 100, then applies the `boi` parameters. There is no AE-lock or AWB-lock assignment in this setup block. It selects an automatic focus mode when the capability/policy resolves to `bny.AUTO` (`:52-55`); that does not lock metering.
- The generic Camera1 adapter can apply `boi.f4006w` / `f4007x` as AE/AWB locks when device capability markers are present (`p000/bnc.java:199-205`; support is enumerated in `p000/bni.java:169-174`). The Photo Sphere setup does not set those booleans. In `p000/boi.java`, they default false and this archive's Java writes to the flags are copy propagation only (`:73-88,183-184`). This supports the conclusion that the legacy Photo Sphere path leaves AE and AWB unlocked; it is not a claim that every GCam capture mode does so.
- After a selected frame, `p000/exk.java:20-30` invokes `ewt.m7956a(..., false)` to resume the camera, then its worker queues the callback's JPEG bytes for writing (`:47-48`). `p000/ewo.java:176-191` writes those callback bytes directly for ordinary models. The `GalaxySZ` special case decodes and recompresses at quality 100 (`:183-190`). Thus ordinary Photo Sphere stills retain camera-produced JPEG/EXIF; there is no Java per-image exposure or white-balance override in the write path.
- JPEG quality 100 is a compression setting, not an exposure lock or photometric normalization.

## What per-image metadata is consumed

`p000/ewo.java:205-222` reads only the saved JPEG's EXIF `ExposureTime` for this Photo Sphere capture-side metadata consumer. Missing, malformed, and unreadable values are represented by `-1`, `-2`, and `-3`. It passes the value to `exr.m8023a()`.

`p000/exr.java:19-31` uses exposure duration to select a gyro-movement threshold and calls `LightCycleNative.SetSensorMovementTooFast(boolean)`. For exposure above 25 ms, threshold is `0.0025000002`; below 10 ms it is `1.0` (or `0.010000001` on Nexus 5); otherwise or when metadata is unknown, it is `0.16000001`. This is a motion-rejection aid, not an exposure correction. It does not write exposure back to the JPEG or feed exposure time to the native brightness solver.

An archive-wide Java source scan found `ExposureTime` in only `p000/ewo.java` and the generic EXIF implementation `p000/ajl.java`. The Photo Sphere callback write path does not read ISO, WB, or color-temperature metadata. The generic `ajl` EXIF parser recognizes `PhotographicSensitivity`, `ExposureBiasValue`, `WhiteBalance`, and related tags, but recognition by a general EXIF parser is not evidence that Photo Sphere's stitching path consumes them.

## Output panorama metadata

The Photo Sphere export helper `p000/eyb.java:264-305,315-352` opens the rendered panorama EXIF and sets Make, output dimensions, timestamps/time-zone fields, Model, and optional GPS fields before saving attributes. In the visible assignment block it does not copy source `ExposureTime`, ISO, or WB values into the stitched panorama. It copies the first source JPEG's Make only (`:265-268`); it is not a merge of per-image exposure metadata. The renderer output may contain other metadata from native code, but that is outside this Java setter block.

## Photometric normalization in original native render path

The Java JNI facade `com/google/android/apps/lightcycle/panorama/LightCycleNative.java` exposes capture and render calls (`ProcessFrame`, `TakeNewPhoto`, `AddImage`, `FinishCapture`, `RenderNextSession`) and no Java brightness, exposure, gamma, or white-balance control parameter. On the original native rendering side, the existing binary trace in `research/implementation-map.md:595-618` identifies a `GammaAdjuster` and a per-image gamma estimation/apply path reachable through the generic `RenderNextSession` workflow (section 13). That is post-capture image adjustment used in panorama rendering, distinct from Camera1's per-shot metering and distinct from EXIF exposure-time use. It provides a native correction stage for source-image brightness differences, but it does not establish that the correction always removes visible seams or any particular attached panorama's brightness variation.

## Evidence limits

- No recovered positive AE/AWB-lock write was found on the traced legacy Photo Sphere `foc -> exm/ewt -> bnq` Camera1 path. Generic Camera1 support/application code exists, and separate generic Camera2 3A code contains locking logic; neither establishes a lock request for Photo Sphere.
- The source establishes that still JPEGs are produced by the camera and that Photo Sphere does not lock AE/AWB in its initial Camera1 parameter setup. It does not show the device's actual per-frame metering values, whether a particular driver happens to hold values steady, or measured brightness deltas between a specific session's JPEGs.
- The gamma solver's presence and generic render reachability are supported by native binary analysis; the exact native image accessor type and full source-to-output pixel behavior remain bounded by the reverse-engineering notes in `research/implementation-map.md`. No claim is made that gamma correction is a capture-time lock or that it guarantees uniform final brightness.

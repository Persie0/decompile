# Checkpoint 206: original Photo Sphere JPEG and metadata policy

## Finding

The recoverable output contract is a native-rendered panorama image followed by a Java metadata pass. The native path has a `YUVMonolithicMultibandBlender`; after native rendering returns, Java reads `session.meta` and mutates the generated JPEG with EXIF and GPano XMP. The available evidence does **not** establish the final panorama JPEG encoder's quality setting, JPEG quantization tables, or an original-device byte/pixel match. The capture camera's JPEG quality is 100, but that is a source-photo setting, not evidence about final panorama encoding. Native thumbnail quality 90 is likewise a separate path.

This matters for a parity port: matching the renderer's YUV/chroma construction does not by itself match the JPEG file. Treat the output encoder and the Java post-render metadata pass as separate stages.

## Proven metadata behavior

The pinned native `liblightcycle.so` SHA-256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Checkpoints 87–89 identify the native session metadata writer and storage vtable. It appends nine newline-delimited rows to `session.meta`, in this order:

1. `version`
2. `filepath`
3. `full_pano_width`
4. `full_pano_height`
5. `cropped_area_width`
6. `cropped_area_height`
7. `cropped_area_left`
8. `cropped_area_top`
9. `yaw_correction_deg`

The native writer uses append mode (`fopen(path, "a")`). Its reader also accepts `source_photos_count`, but the nine-row writer does not emit it. The latest consolidated Java trace (checkpoint 155–159, summarized in `decompile189/docs/photosphere/google-camera-photosphere-progress.md`) establishes that the post-render Java code reads the path stored in `LocalSessionStorage`, parses each line at the first comma into a map, and uses that map to populate EXIF/GPano metadata. Duplicate keys are last-value-wins. Java creates the `session.meta` path; it does not pre-seed those nine native rows.

The Java pass writes ordinary EXIF fields including make/model, output dimensions and capture date/time fields; it adds GPS when available. It writes the Google GPano namespace `http://ns.google.com/photos/1.0/panorama/`, including viewer flag, Photo Sphere flag, equirectangular projection, cropped and full dimensions, crop origin, and largest-valid-interior-rectangle values. The Photo Sphere path sets `IsPhotosphere`; `UsePanoramaViewer` uses a recovered 70-degree horizontal-coverage threshold. When values are present, it also writes first/last photo dates, source-photo count, and pose heading. Pose heading is `(pose_heading + yaw_correction_deg + 720) % 360`.

The native writer's omission is significant: absent another producer, Java's null checks omit `FirstPhotoDate`, `LastPhotoDate`, `SourcePhotosCount`, and `PoseHeadingDegrees`. Current evidence does not identify a producer for the three optional source/timing values or prove that another append never supplies them. Do not synthesize these values in a port or treat them as always present.

## Encoding and source-image quality boundaries

- Java configures Camera1 still capture to JPEG quality **100**. This applies to captured source photos.
- The Java source-save task normally writes callback JPEG bytes directly. On devices whose `Build.MODEL` starts with `GalaxySZ`, it decodes and re-encodes those source images at JPEG quality **100**.
- Native thumbnail generation uses JPEG quality **90**. That is thumbnail-only evidence.
- No inspected evidence maps a quality constant or quantization policy to the final stitched panorama JPEG encoder. Do not port 100 or 90 as the final panorama quality based on these neighboring paths.
- The renderer/blender's YUV output path is established separately; no proof here establishes final output plane ordering, encoder input conversion, subsampling, or quantization.

## Minimal parity recommendation

Keep the existing native geometry/plane output and the final JPEG encoder as independently testable stages. After encoding, write EXIF and GPano using the nine established geometry/path fields. Add optional date/count/heading tags only when their source keys exist; compute heading with the exact modulo rule above. Preserve native full-sphere and crop dimensions in GPano even when the encoded JPEG is only the crop. Until a stock output sample or encoder callsite is recovered, expose final JPEG quality as unresolved and compare decoded pixels plus metadata separately from JPEG bytes.

## Reproduction and source trail

This is a documentary audit of already recovered original-artifact evidence, not a new native execution. Re-open the checkpoint's provenance in:

- `decompile189/docs/photosphere/google-camera-photosphere-progress.md`, especially checkpoint 87–89 for the append writer and checkpoint 155–159 for the Java post-render mutation.
- `decompile189/docs/photosphere/google-camera-photosphere-implementation.md`, sections 17–18 for the metadata schema, EXIF/GPano fields, and viewer threshold.
- `research/jfs.java` contains an unrelated EXIF helper and is not sufficient to establish the final Photo Sphere metadata path by itself.

The native binary hash can be reproduced with `sha256sum decompile189/research/native/liblightcycle.so`. These conclusions establish static/source-level policy, not device execution, final JPEG encoder quality, or byte-for-byte parity.

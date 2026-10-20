# Photo Sphere mapping index

Target: Google Camera 8.8.225.510547499.09. Latest work: 2026-10-20.

- [Latest checkpoint 160–162: concrete manager, render queue and renderer](google-camera-photosphere-checkpoint-160-162-render-manager.md)
- [Consolidated implementation map](google-camera-photosphere-implementation.md)
- [Progress history](google-camera-photosphere-progress.md)
- [Java metadata, XMP and DEX corrections, checkpoints 155–159](google-camera-photosphere-checkpoint-155-159-java-metadata-xmp-dex.md)
- [Camera correction ownership, checkpoints 148–149](google-camera-photosphere-checkpoint-148-149-correction-clone.md)
- [Independent Rust implementation](https://github.com/Persie0/PhotosphereCleanroom)

The consolidated map and historical “completion summary” contain findings from different investigation dates. Newer checkpoint evidence supersedes older inferences where explicitly corrected. Neither static coverage nor successful Rust tests establishes complete Google Camera behavior or image equality.

The immediate remaining static target is the typed post-render metadata writer chain through 0x119ff0. Runtime calibration, original-device fixtures and numerical comparisons remain required for 1:1 parity.

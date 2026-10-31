# Checkpoint 236 — native extractor, image pyramid, descriptor owner

Original ARM64 `AlignmentEstimator::AddImage` and its original processor run
through the first `0x3a2560` extractor instructions and the native
`0x3a2e18` pyramid preparation. The original `0x325770` constructor
copies 40 bytes from the synthetic image descriptor into a 56-byte
allocated holder, requires descriptor field `+0x18 = 8` for its short
path, and stores `holder+0x10` at `holder+0x08`. This was observed in
four controlled executions in the original ELF, not inferred from host code.

[Original research, probes, fixtures and limitations](../../research/photosphere/checkpoint236/extractor-image-owner.md) ·
[Successful native holder run](https://github.com/Persie0/Playground/actions/runs/41159803699).

The original image pixels were not supplied: synthetic image descriptors have
null backing pointers and synthetic provider callbacks. No keypoint, orientation,
descriptor, camera-ray or device-image parity is asserted. The Rust/Android
application code is unchanged in this checkpoint.

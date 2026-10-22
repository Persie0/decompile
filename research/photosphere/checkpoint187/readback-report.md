# Checkpoint186 immutable readback verification

**Result:** all 51 expected files match commit `18d5cfddf3c8752dac81ac5f881b43a3ba7d2951` in `Persie0/decompile`.

The expected file set came from the immutable commit's changed-file list: 49 files below `photosphere/checkpoint186/` plus `docs/photosphere/README.md` and `docs/photosphere/google-camera-photosphere-checkpoint-186-coverage-workspace-native.md`. They map to the local `research/` paths. Each file was fetched at that commit with base64 encoding, decoded in memory, and checked by recomputing the Git blob SHA-1 from the decoded bytes and comparing byte length with the local file. Every decoded SHA matches both the API blob SHA and local Git blob SHA; no mismatches.

The earlier local-hash attempt used an incorrectly escaped NUL in the Git blob header and produced false mismatches. It was discarded; the corrected recomputation uses the standard `blob <length>\0<bytes>` header and validates all files.

Per-file hashes and sizes are recorded in `readback-report.json`.

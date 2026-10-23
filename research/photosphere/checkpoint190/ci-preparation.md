# Prepared current-source validation and observed limitation

Public repository: `Persie0/Playground`. Final workflow commit: `f6e201d1a328ecb254c2508cc31db15a49fc3d3e`. Source pin: `b12589791e4ea9f2c70569ababe879efb8c67964`.

- `.github/workflows/photosphere-native-chroma-validation.yml`
- `scripts/record_photosphere_chroma_validation.py`

Both files were downloaded at the immutable workflow commit and Git-blob verified: 2 files / 16,915 bytes. Across this checkpoint only those two public CI paths were changed. The workflow supports push on its own path and manual dispatch. It retains the exact `${{ secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN }}` fallback in token checks, private checkout and private diagnostic preservation.

The gates require fresh 289/283/289 Rust tests, exactly 17 suites each, zero failed/ignored, five new chroma regressions plus the existing source-pyramid/crop/seam/gamma checks. Android gates retain 58 JVM / 25 instrumentation tests, both rebuilt JNI ABIs with 16 KB ELF alignment, lint, packaging and the real two-photo emulator recovery/undo/native-session/progress/notification/gallery flow. Full Rust logs and other evidence remain private; no public Actions artifact upload is defined.

No Actions run has been observed for the new API commits at the current check. A contents-API workflow update also produced no observed run. A Git transport trigger was prepared in a separate local worktree but push failed because no GitHub credentials were available. The remote tunnel client is disconnected. No secrets were printed or requested, and no automatic approval rejection occurred.

The concrete workflow is ready for manual start. Current-source Android, emulator, notification, JNI packaging and APK verification remain **incomplete** until a real run executes. The previous successful checkpoint-189 run uses another source pin and is not substituted. No new release/tag is created.

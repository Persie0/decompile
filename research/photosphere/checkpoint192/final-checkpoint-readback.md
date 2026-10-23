# Checkpoint 192 final readback

Exact app source: `968a83ab05975c462baaa7aa8f085933b7c9bb11`. Local validation evidence: `c12223d39df667c68d1cd8263268014dbfe842e4`; Android CI evidence: `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`.

- All six changed app files (304,373 bytes) match the compiled source blobs. All 127 non-validation files remain identical in both evidence commits.
- All 19 local evidence files (213,329 bytes) and all 36 Android CI evidence files (1,061,362 bytes) were downloaded from exact commits and Git-blob/size verified.
- Fresh local and CI matrices pass **297 default / 291 portable / 297 JNI**, exactly 17 suites per mode, zero failed or ignored. Root independently parsed the committed raw logs.
- [Exact-source Android run 39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) passed: **58 JVM / 25 emulator** tests, both native ABI builds and 16 KB ELF alignment. The complete two-photo flow passes capture, recovery, undo/recapture, measured stitch/seam progress, notification cleanup and gallery saving. Public artifacts: **0**.
- The alignment evidence includes the exact workflow assertions, successful step 19 and explicit stdout for both ABIs. Root independently parsed the committed XML: 58 JVM and 25 instrumentation cases, zero failed/error/skipped.
- All 36 initial research files (3,075,689 bytes), nine canonical report files (510,208 bytes), and seven Android closure files (504,946 bytes) passed exact-commit readback. Root independently compared all seven closure contents. The earlier export path correction is preserved in the manifests.
- Both app feature branches agree at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`. Both PRs were read back open, unmerged and mergeable. Both main branches remain unchanged.

The latest user APK remains **0.8.0 / code 9**. These results verify the bounded phase-aware pyramid port and existing app flows. Complete native accumulation/normalization, live calibration and original-device pixel/capture/speed equality remain open. Full 1:1 parity is unverified.

The JSON record retains exact hashes, run identity, independently parsed counts, readback manifests and the checked PR snapshot. No private implementation, raw app logs, user imagery or original binary is included here.

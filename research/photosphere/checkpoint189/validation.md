# Checkpoint189 final validation

[Public Playground run39803603034](https://github.com/Persie0/Playground/actions/runs/39803603034) completed successfully. Workflow `cdc6d5484753b98caab1d065f5abb25c39e79563` checked out exact private source `e6ae443ab86b77a5ececd6a8573c2ee0e73b0378` and ran fresh checks; no previous result was reused.

- Rust:284 default,278 portable,284 JNI;17 successful suites per mode, zero failures/ignored tests. Required new pyramid and existing crop, coverage, gamma and seam-progress regressions are asserted by name.
- Android:58 JVM and25 emulator tests, lint, APK/instrumentation packaging, both rebuilt JNI ABIs and16KB ELF alignment passed.
- Packaged Camera1 flow:two Camera1 emulator captures, process-death recovery, undo/recapture, retained native session, measured stitch/seam progress, terminal foreground-notification cleanup, gallery publication and unchanged source JPEG hashes passed. Saved GPano output is6308×6290 with4:2:0 sampling.
- Private evidence `e92f86461f5b5ea7d5970fbd3c68501b4e5dcfba` has the exact tested source as its sole parent. Full Rust `.txt` logs, all9 test XML files, both summary files, report and5 screenshots were downloaded and Git-blob verified:20 files/558,174 bytes. Capture/saved screenshots were visually inspected. No public Actions artifacts exist.
- Final private head `dc27d8cb95e367d659307587435acf84a9596e69` additionally retains12 local evidence files/236,361 verified bytes, including RED checks, final local matrix and the private panorama diagnosis. All120 non-validation blobs are unchanged from tested source. Both feature branches adopt this head; main remains untouched.

[Machine-readable verification](ci-verification.json), [port results](builder-port.md) and [initial source/research readback](checkpoint-readback.json) preserve exact pins and evidence boundaries. No new release/tag was created for isolated helpers; verified0.8.0 from source830a8efc remains the user-facing APK.

The original/Rust whole-pyramid comparison is24 synthetic zero-origin single-channel cases/N2–6,41,028 exact bytes. Production YUV origins/mapping/chroma/masks, dynamic mode choices and real-device pixel/sensor/timing parity remain open. The user-uploaded JPEG's missing session data prevents identifying its precise failure stage; it is not evidence that the new isolated port fixes that particular image.

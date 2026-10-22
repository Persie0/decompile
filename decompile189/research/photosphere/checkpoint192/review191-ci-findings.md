# Checkpoint 191 CI recorder/workflow review

## Confirmed findings

None found in the reviewed pinned workflow and recorder.

The workflow pins the private checkout to `f66f1a06ed7505584be918ea1d3ef2958a68a8ef`, checks the source `HEAD` again before recording, and uses the requested private-token fallback consistently for validation and checkout. The recorder independently requires exactly 17 Rust summaries and 293/287/293 passing tests with zero failures/ignored tests for default/portable/JNI. It requires all four source-mask regressions, along with the broader chroma/source-pyramid checks, in each mode. JVM and instrumentation XML checks reject failures, errors, and skipped cases and require the expected 58 and 25 testcases plus named regressions.

Private Rust subprocess output is redirected to `RUNNER_TEMP`; only pass/fail and Cargo summaries reach the Actions log. The recorder copies full Rust logs into the private source checkout, while diagnostics preservation pushes to a private-repository branch. There is no public artifact upload. The recorder checks same-run camera summary assertions, and the report explicitly limits emulator evidence to the packaged emulator flow rather than claiming physical-camera or stock-device parity.

I ran the recorder only against synthesized temporary inputs: a fabricated all-pass set passed the gates, then changing one Rust summary to report an ignored test was rejected. This checks recorder logic only; it is not Android execution or validation evidence.

## Assumptions / scope limits

- The provided checkpoint source pin and `engine191` checkout are the intended comparison points; I did not access remotes or secrets.
- Android counts and coverage were reviewed from workflow/recorder assertions, not from a new Gradle or emulator run. The named tests and the camera smoke script cover the packaged UI path on the API 35 emulator; they do not establish physical-device camera behavior.
- No app or workflow files were changed.

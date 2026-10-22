# CI Rust log retention review (checkpoint 187)

## Finding

Workflow run `39763937685` passed the private 0.8.0 validation gates: Rust default/portable/JNI counts were 277/271/277 with at least 17 test-result groups per mode; JVM and instrumentation counts were 58 and 25; the two-camera UI/emulator gate passed. The run's evidence commit was `a45b69fde3d13191bd83bc61feea3877f53c4c0d` and retained eight validation files.

The original Rust wrapper logs were written under `RUNNER_TEMP` and consumed by the recorder, so the test-count, suite-count, required-test-name, and failure checks ran against fresh logs from that workflow run. However, the recorder copied those logs into the engine checkout with the `.log` suffix. The engine root `.gitignore` contains `*.log`, so Git omitted all three raw Rust logs from the evidence commit. The prior report's statement that those raw logs had been retained was incorrect. The passing gate summaries and eight committed evidence files remain present; the raw runner logs themselves were not retained in that commit.

## Correction

`playground/scripts/record_photosphere_start_pose_validation.py` now copies the three checked logs to `private-rust-logs/<run-id>/parity-rust-<mode>.txt`. Before writing its success report, the recorder runs `git check-ignore -q -- <destination>` from the engine checkout and requires exit status 1, proving Git does not ignore the retained file. The workflow still has no public artifact upload; these logs stay in the private source checkout.

The helper fix is local only and is intended for a future workflow run. This review did not trigger CI or modify application code. The corrected recorder passed Python compilation, and the current engine ignore rules were checked directly: the `.log` path is ignored by `.gitignore:2:*.log`, while the matching `.txt` path is not ignored. No fresh raw logs from run `39763937685` were available in this workspace to reconstruct the missing copies.

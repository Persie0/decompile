# Checkpoint 189 CI provenance and corrections

Validation runs only in public `Persie0/Playground`; application source and diagnostics remain private. Exact token fallback is `${{ secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN }}`.

Public main was read back at `444bfa02381e8a4512a09799c565da9aef4baf6a` before the targeted update. The new workflow and recorder are the only changed paths in `cdc6d5484753b98caab1d065f5abb25c39e79563`. Existing unrelated workflows are preserved. Private source pin is `e6ae443ab86b77a5ececd6a8573c2ee0e73b0378`.

An initial agent search incorrectly reported that the earlier source-pinned workflow was absent. Default `rg` skipped `.github`; `rg --hidden` and Git history showed the tested workflow and corrected recorder were already present, and `6d78ea4bcc6217b0320d9272f5f2ea388613f906` is an ancestor of main. No workflow restoration or unrelated-token change was necessary.

The new path-scoped push workflow checks all three fresh Rust feature modes, exact 284/278/284 counts, at least17 suites per mode, required new and existing regressions, 58 JVM/25 instrumentation tests, both rebuilt JNI ABIs/16KB alignment, lint/APK packaging and the packaged two-photo camera flow. Its success recorder preserves full raw Rust logs as `.txt` and checks that ignore rules do not exclude them. Generic failure diagnostics may be shortened; they are not represented as the full success logs.

No original binary download or public artifact upload is added. No new release or tag is created for this isolated port. Successful evidence is written to a private CI branch parented by the exact tested source; later adoption must preserve that ancestry.

Final result: public run39803603034 succeeded. Private evidencee92f8646 is a direct child of tested sourcee6ae443a and was adopted without changing120 non-validation blobs. Full raw Rust logs are retained and byte-verified, with allXML/screenshots. See [validation.md](validation.md).

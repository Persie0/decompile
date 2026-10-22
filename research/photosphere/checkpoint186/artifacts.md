# Checkpoint 186 artifact restoration

The original native fixture remains private under `research/native/liblightcycle.so`; it was not added to the implementation repository or published.

- Source: private `Persie0/decompile` repository, branch `research/native-fixture-878feb4a`, commit `ceff85d80605a108ea844d0f55597d821f2eb2e0`.
- Fixture manifest: `native-fixture/manifest.json` at that commit; source entry `lib/arm64-v8a/liblightcycle.so`.
- Restored path: `research/native/liblightcycle.so`.
- Verified file size: 4,286,776 bytes.
- Verified SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- ELF identification: AArch64, shared object (`ET_DYN`).
- Restoration: fetched the manifest and 22 ordered base64 fixture parts by GitHub blob SHA, decoded and concatenated locally; no binary payload was printed. The assembled file matches both size and manifest SHA-256.
- Local analysis dependencies: Capstone 5.0.7 and pyelftools 0.33 were already installed; Unicorn 2.1.4 was installed for ARM64 emulation.
- Verification: `research/photosphere/checkpoint183/native-resize-followup.py` completed and its built-in hash checks and three resize probes passed, including the RGB3 wrapper result matching the direct initializer/row-core execution.

Temporary base64 parts were kept under `/tmp/gcam-native-fixture` for assembly and are not part of the workspace deliverables.

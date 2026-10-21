# Checkpoint 168–177 research probes

Original ARM64 code stays in this private research repository, separate from the independently written engine. These probes execute narrow original contracts; they do not establish complete Android or image-pipeline equality.

## Restore the audited native input

Fetch `native-fixture/manifest.json` and all `part-*.b64` from private branch `research/native-fixture-878feb4a` into one folder. Run:

```sh
python3 reassemble_native_fixture.py /path/native-fixture/manifest.json /path/liblightcycle.so
export LIGHTCYCLE_ELF=/path/liblightcycle.so
python3 -m pip install capstone==5.0.7 pyelftools==0.33 unicorn==2.1.4
```

The reassembler checks every chunk and the complete SHA-256. The expected complete ELF is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). The complete original Java archive is restored using the repository's existing `tools/reassemble_sources.py` and retains SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`.

## Run the narrow native oracles

```sh
python3 blend_parity/scalar_reference.py
python3 blend_parity/unicorn_edge_probe.py
python3 blend_parity/unicorn_inverse_probe.py
python3 rotational_flow/unicorn_stop_probe.py
```

The deterministic sweeps report 391 edge comparisons and 240 inverse-interior comparisons. The stop probe uses controlled projection/solve stubs and runs the original branch loop/norm/threshold to test first possible exit and maximum exhaustion. Extra fixture/minimum-size calls described in the Markdown are separate from those sweep totals.

Disassembly probes accept the ELF path; see each script's arguments. Ghidra exports retain original program addresses and warnings. Default Ghidra image base adds `0x100000` to raw ELF addresses. Capstone branch targets and bounded execution supersede invalid isolated-decompiler CFGs.

## Decompiler setup

`ghidra-scripts/ExportPhotoSphereFunctions.java` is a focused research-only exporter. Use official Ghidra 12.1.4 and Java 21. Keep the script directory separate from the entire JADX archive. Ensure native Ghidra executables retain executable permissions; a blank `Failed:` body is not useful evidence. Prefer analyzed exports for control-flow interpretation and verify against raw instructions and the pinned ELF.

No research original, private APK, diagnostic or screenshot should be uploaded to public Actions artifacts/caches. This workflow uses public Playground compute and writes results to private branches/releases.

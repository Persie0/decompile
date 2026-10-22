# Checkpoint 189 restoration provenance

Restored a private working copy under `decompile189/` from the exact research refs below. The original native ELF and all source fixture parts remain private in the local workspace; no payloads or new artifacts were published.

| Material | Source | Local destination |
| --- | --- | --- |
| Photo Sphere predecessor research | `Persie0/decompile`, `research/photosphere-160-162` at `4eee2186380e9facdd50c69c4790253062db665b` | `research/photosphere/checkpoint186/`, `checkpoint187/`, `checkpoint188/` |
| Original native fixture | `Persie0/decompile`, `research/native-fixture-878feb4a` at `ceff85d80605a108ea844d0f55597d821f2eb2e0` | `research/native/liblightcycle.so` |

The checkpoint directories were restored at their repository-relative paths, preserving nested entries. The API directory listings contained 43 file entries for checkpoint186, 37 for checkpoint187, and 8 for checkpoint188. Full-tree verification found 53, 37, and 8 files respectively; nested paths were preserved.

The fixture manifest and 22 ordered base64 parts were read from the native-fixture ref. Assembly stripped whitespace from the concatenated encoded parts before base64 decoding. The resulting `research/native/liblightcycle.so` is 4,286,776 bytes and matches the expected SHA-256:

`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

Checkpoint188's eight files, including its probe scripts, corpus and review JSON, are ready for reproduction. The checkpoint186/187/188 Unicorn probes require `pyelftools==0.33` and `unicorn==2.1.4`; both versions are installed in the current Python environment. Capstone was not required by these restored probes and was not installed.

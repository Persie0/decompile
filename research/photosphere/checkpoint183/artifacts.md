# GCam fixture restoration checkpoint

All artifacts were restored locally from `Persie0/decompile`; no GitHub writes were made.

## Native fixture

- Source ref: `research/native-fixture-878feb4a`
- Manifest: `research/native-fixture/manifest.json`
- Parts: `research/native-fixture/part-000.b64` through `part-021.b64` (22 parts)
- Result: `research/native/liblightcycle.so`
- Verified size: 4,286,776 bytes
- Verified SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

To reproduce, fetch `native-fixture/manifest.json` from the source ref, call GitHub `fetch_blob` for each manifest part's `blob` SHA, write the returned base64 text verbatim, decode each part once, and check the decoded length and SHA-256 against the manifest before concatenating in manifest order. The assembled ELF's size and SHA-256 must match the manifest. (The manifest `size` and `sha256` refer to decoded binary data, not the base64 text.)

## Java fixture

- Source commit: `939ae00c58509abdaaa074fff677f06a22d7b368`
- Source path prefix: `decompiled/google-camera/8.8.225.510547499.09/part-`
- Restored parts: `research/google-camera-8.8.225.510547499.09/part-000.b64` through `part-025.b64`; fetch with `encoding=base64`, decode each separately, then concatenate in numeric order.
- Result: `research/google-camera-8.8.225.510547499.09.zip`
- Verified size: 12,693,580 bytes
- Verified SHA-256: `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`
- ZIP integrity check: passed (`ZipFile.testzip()` returned no corrupt member)
- Entries: 12,332 total, including 11,855 `.java` files

Key classes extracted from `google-camera/8.8.225.510547499.09/sources/p000/` to `research/google-camera-8.8.225.510547499.09/key-p000/`: `exi.java`, `exk.java`, `exm.java`, `exp.java`, `eyi.java`, `exd.java`, `eym.java`.

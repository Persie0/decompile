# Photo Sphere checkpoint438 — postgraph imported-math ABI (source-only)

## Question

Checkpoint437 reached original ARM64 postgraph helper `0x11ccfc` on the live six-pair source matcher graph but stopped at original ELF PLT entry `0x3fbcb0`. The six original pair status fields were unchanged **at that early stop**, with no status loop entered. This is not completion of the native postgraph helper.

## Exact source analysis

`scan_postgraph_import_abi.py` opens only the checksum-pinned original GCam 8.8.225 ARM64 `liblightcycle.so`, identifies the imported dynamic symbol from `.plt`, `.rela.plt` and `.dynsym`, and records source-original pre/post-call instructions in the native helper `0x11ccfc..0x11d0f0`. It fails closed if the expected PLT relocation or direct native call is missing.

This scanner **does not execute the imported Bionic function**. Identifying an ELF import symbol is not bit-exact reconstruction of a Bionic implementation, ARM64 floating-point corner cases, source global state or the original native finalizer. No synthetic 5/6 → 0 pair status changes and no production Rust port are justified by the static scan alone.

## Validation

Run in **public** Persie0/Playground only, with SHA-pinned read-only `Persie0/decompile` checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Only source-level opcode and symbol evidence may be uploaded. The proprietary APK and ELF must be removed before artifact upload.

See [public checkpoint438 workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-438-original-postgraph-import.yml). No private Actions.

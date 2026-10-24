# Photo Sphere checkpoint 215

Baseline app: `a8293331434263fc12ce80cb34a62ea6bfc28b54`.
Tested product source: `7de49499b8b3a50a19373c6c0757d48166471e84`.
App PR: https://github.com/Persie0/PhotosphereCleanroom/pull/22 (merged main `307a7502956daca977699de12b2467dd7b63d692`).
Android exact-source workflow: https://github.com/Persie0/Playground/actions/runs/40054108458.
Target ELF SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

| Evidence | Files | Scope |
| --- | --- | --- |
| Serial source warp | `native_patch_warp_probe.py`, `native-patch-warp-fixtures.json` | Three new original grid/sampler cases, 671 sampler calls; extends eight checkpoint213 cases. Camera point callbacks and storage controlled. |
| Capture repairs | `coverage/reproduce_coverage_probe.py`, `coverage/geometric_probe.txt`, `coverage/coverage-gap-findings.md` | Host geometric reproduction and spherical-grid interior selection. Seven focused coverage tests; full final Rust suite 357 checks / 17 targets / zero failures. |
| Source camera | `source-camera/source-camera-init-chain.py` and adjacent JSON/stdout | Supplied-FOV LinearCamera initialization, JPEG-dimension resize, off-axis projection; constructor-to-session pointer identity remains unresolved. |
| Output camera | `output-camera/native_camera_oracle_probe.py`, `output_camera_chain.py`, `compare_native_rust.py` and adjacent results | Factory/vtable path; 64 compared records, 64 validity checks, 228 valid scalar f32 comparisons. Imported libm uses host-math stubs; no Android/bionic bit claim. |
| Driver boundary | `native-render/full-blend-driver-probe.py` and JSON | 14 original driver cases / 42 intercepted worker dispatches, complete input bytes/views. No worker output oracle. |
| Bounds revalidation | `native-render/renderer-mask-bounds-probe.py` and JSON | Nine original cases; existing port revalidation, not a new border-padding contract. |
| Photometry | `photometry/findings.md`, test source, log, diff and digests | Corrected exact-baseline synthetic identity-Gamma/robust-overlap interaction. No new hybrid correction enabled. |
| Review and provenance | `product-review.md`, `source-proof.json`, `source-pin.json`, `android-validation.json`, `artifact-manifest.json` | Independent scope review, full-source equivalence, grouped validation and final refs. |

The native probes require the privately supplied original ELF at `research/native/liblightcycle.so`, Python Unicorn 2.1.4, Capstone 5.0.9, pyelftools 0.33, and retained checkpoint186/188/209/213 helpers from this repository. They prefer the repository's own inputs. The sibling `decompile189` fallback exists only for the restored combined workspace, and is not the preferred archive path. The original ELF is not uploaded as a checkpoint artifact.

Typical commands from the decompile repository root:

```bash
PYTHONPATH=/path/to/probe-dependencies python research/photosphere/checkpoint215/native_patch_warp_probe.py
PYTHONPATH=/path/to/probe-dependencies python research/photosphere/checkpoint215/source-camera/source-camera-init-chain.py
PYTHONPATH=/path/to/probe-dependencies python research/photosphere/checkpoint215/output-camera/native_camera_oracle_probe.py
python research/photosphere/checkpoint215/output-camera/compare_native_rust.py
PYTHONPATH=/path/to/probe-dependencies python research/photosphere/checkpoint215/native-render/full-blend-driver-probe.py
python research/photosphere/checkpoint215/coverage/reproduce_coverage_probe.py
```

The camera comparison consumes the retained Rust reference JSON; regenerate it by compiling the adjacent `rust_projection_reference.rs` against the pinned app's `photosphere` library. The photometry reproduction is a private Rust unit-test snippet because it exercises nonpublic solver functions; the retained patch/log identify exactly where it was inserted in an isolated baseline copy.

The production renderer remains RGB. Full 1:1 camera/seam/native-worker, encoding and physical-device parity remain unverified. The dark frame's exact cause is not established by the flattened photograph.

Final exact-source validation passed: 357 Rust checks / 17 targets, 29 Android instrumentation tests, JVM tests, lint, both release JNI ABIs, APK/instrumentation builds and 16 KiB ELF alignment. All 141 merged app product blobs match the tested source. Research PR: https://github.com/Persie0/decompile/pull/25.

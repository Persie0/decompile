# Continuation probe reproduction

Original fixture: private branch research/native-fixture-878feb4a, native-fixture/manifest.json plus22 base64 chunks. Reassemble with the existing checkpoint168 tool and require ELF size4,286,776 and SHA-256878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. Never substitute another version or publish the fixture as a public artifact.

Python probe dependencies used: Unicorn2.1.4, pyelftools0.33, Capstone5.0.7. Native API/runtime hooks are deliberately narrow and noted in each script.

Run from this repository root, pointing to the restored original ELF:

```sh
export LIGHTCYCLE_ELF=/absolute/path/to/liblightcycle.so
python3 tools/photosphere/checkpoint178/blend/scalar_reference.py
python3 tools/photosphere/checkpoint178/blend/direct_caller_probe.py
python3 tools/photosphere/checkpoint178/blend/direct_byte_probe.py
python3 tools/photosphere/checkpoint178/flow/fd9ac_probe.py
python3 tools/photosphere/checkpoint168/rotational_flow/unicorn_stop_probe.py
```

Continuation results: signed caller144 cases/124 interior entries; byte caller144 cases/128 interior entries; padding unchanged, hooked imports onlyfree/malloc/memset and unknown imports fatal. The added signed-minimum/base1 fixture corrected premature scalar saturation. The Rodrigues constructor has an asserted1e-6 tolerance (observed maximum3.81e-8) and leaves delta unchanged. The stop-loop coordinator is stubbed at its numerical boundaries and establishes only5/50 iteration control.

The frozen-reference patch applies to independent PhotosphereCleanroom source622b9f7cd2d4c3a61f5eef8032875a7a4543e2ca alignment.rs. It is a research-copy experiment, not a production recommendation: pure-roll error was slightly worse and the mixed-axis fixture remained rejected. See research/photosphere/checkpoint178/flow-followup.md for exact commands/results.

All companion reports live under research/photosphere/checkpoint178/ and the indexed summary is docs/photosphere/google-camera-photosphere-checkpoint-178-continuation-audit.md. Original binaries and extracted Java are restorable inputs, not duplicated in this checkpoint.

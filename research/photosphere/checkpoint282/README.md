# Checkpoint 282 — invoke original eligibility through actual constructor vtable

## Scope

Checkpoint280 resolved the original ARM64 `R_AARCH64_RELATIVE` relocation of largest-component eligibility function `0x11ef24` to true runtime slot `0x3fdd10`. Checkpoint281 [original ELF run](https://github.com/Persie0/Playground/actions/runs/41561490457) proved the `AlignmentEstimator` constructor stores vptr **`0x3fdca0`** at its object's first word, making `0x11ef24` method index 14, offset **`+0x70`**.

This checkpoint executes the same four synthetic native graph cases as checkpoint278 but **loads the actual method address from the relocated original C++ virtual table**, rather than passing the literal `0x11ef24` to the ARM64 emulator's entry point.

It constructs only the minimal estimator graph owner state needed by the component function, writes the original constructor's **verified exact vptr** at offset zero, and:
1. Reads the original ELF loader-relocated `[0x3fdca0+0x70]` and requires `0x11ef24`.
2. Independently reads original removal slot `[0x3fdca0+0x30]` and requires `0x11e3e4`.
3. Calls original ARM64 graph-link function `0x122dbc` twice per accepted undirected edge, maintaining original reciprocal C++ graph pointers.
4. Host-dispatches the original native component function from the **actual loaded original vtable target** with estimator `x0` and image index `w1` on each valid image, preserving the original ARM64 lazy cache builder, component traversal and return values.
5. Validates four expected behaviors: linked pair `[1,1]`; linked pair + isolated `[1,1,0]`; tied pairs `[1,1,1,1]`; isolated three `[1,1,1]`.

## Explicit limit

**The harness issues the function call after loading the original vtable target. It does NOT execute the original production caller's `BLR` instruction or discover the actual JNI/session-stage caller.** Native component implementation is genuine ARM64, while the estimator graph owner records are synthetic and the invocation is controlled. This is an ABI-consistency check, not device/session registration parity.

Pinned original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Run only from public `Persie0/Playground` Actions using SHA-pinned research source and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`:

```sh
python3 research/photosphere/checkpoint282/native_original_component_vptr_dispatch.py
```

Do not wire the Rust helper into `solve_alignment_from_edges` without proving the actual original caller and its purpose. Real Android RNG, device camera calibration/correction, seams and output pixels remain unverified.

## Verified native result

[Public Playground original native vtable run #41561982822](https://github.com/Persie0/Playground/actions/runs/41561982822) **passed**. With the actual ARM64 ELF relocations applied, the host loaded the real original estimator virtual function pointer from `0x3fdca0+0x70 = 0x3fdd10` and verified it resolves to `0x11ef24`. The independently loaded removal slot `0x3fdca0+0x30 = 0x3fdcd0` resolved to `0x11e3e4`.

All four previous native graph cases passed with the method address obtained through the original C++ vptr: `[1,1]`, `[1,1,0]`, `[1,1,1,1]`, `[1,1,1]`. The original component cache had 1, 2, 2 and 3 records respectively, and was reused across each graph's image-index queries.

The fixture `native-original-vtable-invocation-compact.json` preserves actual original run provenance and the limited ABI claim. **This does not resolve the real production caller:** the emulator harness initiates the native function after reading the genuine virtual-table entry; it does not execute GCam's (as yet unknown) original callsite.

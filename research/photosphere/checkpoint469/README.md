# Photosphere checkpoint469 — source-original residual owner constructor entry

## Verified predecessor

[Checkpoint468](../checkpoint468/README.md), [public Playground native run #43782279878](https://github.com/Persie0/Playground/actions/runs/43782279878), passed the full prior original GCam four-image Ceres chain through the source **32-byte allocation** at `0x1348b8 BL 0x3f19f4`. It traced **11 instruction-entry events**, confirmed the resulting allocation pointer `0x7829dfe0` on the synthetic fixture, and stopped before the source-original `0x1348dc BL 0x14d238` call into the apparent residual owner initializer.

Original Google Camera 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New opt-in original ARM64 constructor frontier (candidate)

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES469=1` to select the complete predecessor native chain through checkpoint468 automatically. Earlier modes remain unchanged by default.

`live_residual_owner_constructor_frontier.py` resumes the exact same original-source ARM64 VM at **`0x1348dc BL 0x14d238`**, with source-proven ABI arguments `X0` pointing to the freshly allocated 32-byte native object, `X1` the original point cost owner, `X2` the original HuberLoss owner and `X3` the source-owned four-parameter pointer vector on the caller's stack. It enters the original **`0x14d238`** function rather than substituting a Python constructor, with original ELF bytes unchanged. Its original static function region `0x14d238..0x14d3d8` was identified in checkpoint453's independently checksum-pinned disassembler.

The probe executes original source instructions until **the first nested `BL/BLR` in the constructor**, stopping before that dependency executes, or, if no nested call is encountered, until the genuine `RET` reaches the original caller **`0x1348e0`** (stop before the caller instruction). It captures the exact original path, call arguments, live stack pointer, and first nested dependency; it records SHA256 digests of the 32-byte residual candidate before and after source execution. It does not claim the constructor returned unless the original source actually returns.

The source-owned 192-byte Ceres Problem PImpl, all **four** registered 48-byte map nodes and four 80-byte parameter owners, source native auxiliary four-entry vector, original four-pointer result array, source input parameters, 28-byte point observation, cost owner and Huber loss are compared byte-for-byte to the verified checkpoint468 state. Original provider-owned cameras, match graph and all six pair records must remain unchanged. Unexpected entrypoints, source branches outside the original constructor, duplicate nested imports, premature exits and unintended owner mutations fail closed rather than being hidden.

## Public verification and limits

Run only public `Persie0/Playground` GitHub Actions with exact-SHA read-only private research checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Validate original APK/ELF SHA256, predecessor native checkpoints 454–468, the source-native 469 receipt and source camera/point/matcher invariants. Remove original APK/ELF on success or failure before any source-only diagnostic upload.

Checkpoint469 is **not** proof of a fully returned residual-owner constructor if it stops at a nested call. Even a returned constructor does not prove that the residual object has been linked into the Ceres Problem, that 86 residuals have been registered, that nonlinear optimization runs, or that exposure/pixel parity has been achieved. Imported malloc in the preceding checkpoint remains an explicit VM host substitute, not Android Bionic. No PhotosphereRust app behavior should be changed from this internal bookkeeping stage without concrete output parity evidence.

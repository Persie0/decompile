# Checkpoint 366 — native camera-provider pose getter supplies original AddImage pair constructor

Original GCam 8.8.225 ARM64 `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Source-derived change

The previous checkpoint361 test supplied synthetic or RANSAC-derived 3×3 rotation matrices directly at the pair constructor. Checkpoint362's original disassembly, combined with checkpoint364's native postlink results, identifies the concrete source sequence:

- `0x11dddc`: provider pointer from `estimator+0x68`;
- `0x11ddfc`: provider vtable `+0x30` fetch for image index W26, destination `X8=SP+0x1a0`;
- `0x11de18`: same virtual method for index W21, destination `X8=SP+0x170`;
- `0x11de34`: unchanged native pair constructor `0x316e24`;
- `0x11de44`: status10→5 patch;
- `0x11de48`: native vector append.

The new original-native experiment keeps the four native-created LinearCamera children and the real provider+0x60 append from checkpoint360. For each camera, it supplies a **proper 3×3 synthetic rotation as native provider metadata** at the 36-byte input ABI, *not* directly into either pair matrix buffer. It then runs the unchanged original `0x11ddd4..0x11de4c` source instructions to dispatch the **actual provider vtable+0x30 getter implementation twice**, write both stack matrices, construct/append five original pairs and continue the original solver status5 empty-residual branch and FOV-owner copy in the same VM.

For each pair the native source must prove the returned 36-byte matrices equal the corresponding original-append-owned 36-byte metadata, that both indirect calls execute their original receiver, and that the pair record and FOV copy match exact original native bytes. **All matrix stack buffers start poisoned**, so merely observing the constructor cannot fabricate a successful getter.

## Limits

This remains a bounded manually initiated original-ARM64 call window, not a full natural Android AddImage entry-to-return flow. In particular, 36-byte camera orientation metadata and FOVs are controlled inputs, not real sensor/pose results. The real matcher/RANSAC is not executed in this checkpoint366 VM; checkpoint364's attempt to naturally cross the postlink boundary ended without pair creation under its synthetic inputs. Bionic math, real device calibration, nonempty residual rows/Ceres, seam provenance and device pixel parity are unverified.

Validation is grouped with the Rust source-model check and original residual branch classifier in one public `Persie0/Playground` workflow using exact-SHA read-only private checkout and ephemeral original ELF.

## Verified public ARM64 result

[Playground run #42545761846](https://github.com/Persie0/Playground/actions/runs/42545761846) **passed the original-native stage**: 48 pinned original ARM64 instructions, five prior verified vtable slots and the additional **exact original ELF R_AARCH64_RELATIVE** provider vtable slot at `0x40dc40`, whose actual native method address is **`0x344978`**.

All four camera children were original-created/cloned and appended with test-supplied proper 36-byte poses. For all five image pairs the *original AddImage* vtable getter at `0x344978` executed **twice**, wrote the complete two 36-byte stack matrix buffers (initially poisoned, not populated by the test), and the original pair constructor consumed those results. All five original status5 records then followed the previously verified original solver empty-residual and FOV-copy path unchanged.

This establishes the source-generated provider metadata → getter → original pair constructor link, **not** the natural original matcher→pose dataflow or Bionic/device parity. The Rust differential and full regression status are checked separately in the same grouped public workflow.

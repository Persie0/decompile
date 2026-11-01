# Checkpoint 257 — original post-extractor candidate graph and overlap gate

## First original registration instructions, not a fabricated matcher

Checkpoint256 [research PR #64](https://github.com/Persie0/decompile/pull/64)
executed **two** original `AlignmentEstimator::AddImage` calls
on the same retained native estimator with original source and x+1-shifted
synthetic grayscale. Both native feature wrappers completed at
`0x11d9cc`; the second call had two original estimator feature-owner
records, two original StandardRosette cameras/poses per child, and
9 or 47 actual native descriptors per source.

The new bounded probe resumes the **second original native call directly
at `0x11d9cc`, preserving the live ARM64 stack and registers**, rather
than invoking the matcher standalone. It permits the original C++
post-extractor registration tree / candidate gate to execute.

Original ARM64 disassembly from checkpoint252 identifies:
- `0x11da30–0x11dae4`: original ordered registration-tree insertion
  with 32-byte node allocation / estimator `+0xe8` root and `+0xf0`
  native count.
- `0x11daf0`: current image index > 0 enters comparison loop.
- `0x11db38–0x11db4c`: original rosette overlap/candidate gate
  `bl 0x316a40` for image-index pairs.
- `0x11db64–0x11db88`: original registers `x0..x7` assembled and
  native robust matcher `0x120600` called.
- `0x11dccc`: comparison loop exhausted; `0x11dd00` downstream
  no-comparison status path.

This experiment **bounds execution at the native matcher callsite
`0x11db88`, before calling the unconstructed robust matcher config**,
or at exhausted candidate loop. It archives observed original gate
return words, index arguments, estimator config pointer, original
feature-record pointers and decision path. No register is fabricated to
force a successful match.

The synthetic estimator now allocates 0x280 bytes because original
post-extractor instructions read at offset +0x214; the previous
fixture's 0x200 allocation was only sufficient for its earlier stop.
Fields remain zero unless populated by original native execution.

## Limits

The original FIRST AddImage is still bounded at `0x11d9cc` in this
probe, meaning the first frame's post-extractor registration-tree
insertion has NOT run. Therefore a candidate gate skip on the second
frame could be caused by this missing initial graph state. Do not
interpret that as a native production rejection decision; it is a
diagnostic and motivates the next research step: allow the original
first frame's postlude to complete, then invoke the second.

The original robust matcher `0x120600`, sampler/RANSAC, model
selection and refit, Bionic libm, camera correction, seam provenance,
and device-level image output remain outside this bounded experiment.

## Validation

Original GCam 8.8.225.510547499.09 APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
and ARM64 liblightcycle.so SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Run **only in public Persie0/Playground**, single-use workflow
with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private repository Actions.

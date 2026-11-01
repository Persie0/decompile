# Checkpoint 256 — two original AddImage invocations on one retained estimator

## Objective

Checkpoint255 proved original native StandardRosette second camera
insertion and matching with indices 0→1 and 1→0, but appended
index1 through a standalone `0x3450dc` call. It did not run the
estimator's own second AddImage.

This experiment executes **original `AlignmentEstimator::AddImage`
at ARM64 `0x11d570` twice**, with the same original estimator and its
unchanged first feature-owner, bitset, processor and image-provider
state. The second image is a *separately allocated* grayscale input
`pixel_at(x+1,y)`, not a copy of the first pixels/descriptors.

The original first `AddImage` runs through its original feature
wrapper return at `0x11d9cc`, as previously validated. The second
is then called with the retained native estimator, image providers,
rosette objects, first feature-owner vector, native camera and pose,
and MUST independently reach its own original `0x11d9cc` wrapper
return. This bounds the run before higher-level registration and
native RANSAC.

Required assertions:
- Original estimator's growable `+0x98` feature owner vector grows
  from **one to two** distinct native 48-byte owner objects;
- The two original synthetic image provider callbacks each append
  **twice**, with matching returned index counts of **two**;
- Both real native `StandardRosette::+0x60` camera/pose vector
  insertions occur **again inside the second original AddImage**, so
  both rosettes retain two native camera pointers and two complete
  9-f32 pose matrices;
- Second AddImage actually invokes original 3-level native
  detector/converter, 64-byte descriptor conversion and 30-bin
  matcher wrapper and returns normally at the bounded stop.

This is a strict test, not a wrapper substitution: no native owner,
rosette or feature vector is artificially populated to make it pass.

## Verification and scope limits

Original pinned APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
Original liblightcycle.so SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Native imports use declared host libm stubs and synthetic grayscale
and providers. Stop at original `0x11d9cc`: do **not** yet claim
successful higher-level registration, original `0x120600`,
RANSAC, random-sampler/refit, camera lens correction, seams or
device-level output.

Only run GitHub Actions via the public `Persie0/Playground`
repository, with token
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`;
never on private repositories.

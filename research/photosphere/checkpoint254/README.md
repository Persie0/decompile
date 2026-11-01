# Checkpoint 254 — native descriptor matching of independently extracted images

## What executes

Checkpoint253 [research PR #61](https://github.com/Persie0/decompile/pull/61)
proved original native `0x1263f0` descriptor matcher self-matching:
9/9 and 47/47 matches, all zero SSD. It did **not** contain two
different inputs. This experiment changes that.

`native_distinct_image_matcher.py` starts with the validated original
`AlignmentEstimator::AddImage` first-image path, then executes
the real original `0x126188` feature wrapper **again** on a second
independently allocated byte-backed grayscale image:
`second(x,y)=pixel_at(x+1,y)`. Both images have the same dimensions
(96×72 or 128×96), but different verified pixel checksums.

The second input passes through the full original 3-level FAST detector,
oriented 64-byte descriptor converter, camera world-ray mapping,
latitude-key sorting and 30-bin boundaries. It is not populated from
copied, modified or fabricated descriptors. Its own caller-owned
three-level output vector is retained independently of the first.

Then original `0x1263f0` is called in **both directions** with original
native outputs. It records full 20-byte match tuples in **five raw
f32 bitwords**: original source XY, target XY and SSD. The bounded
validator verifies every reported source and target coordinate belongs
to a feature captured from the respective original native source.

## Strict parity boundary

This demonstrates **different pixel-source native extraction and
matching**, but not a complete native two-camera AddImage. Both original
feature wrapper calls use the same identity-pose StandardRosette
and camera index 0. This isolates original descriptor matching and
candidate rejection without introducing unverified additional-camera
constructor/session state. It deliberately does not enter
native RANSAC/refit or seam/render code.

Original `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Imported Android/Bionic `tanf`, `sincosf`, `hypotf` and `atan2f`
remain explicit host-libm shims. That is not Bionic float parity.

## CI and next work

Native run MUST occur only in public `Persie0/Playground`, with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
and a single-use path-filtered workflow. Do not trigger Actions in
private repositories.

If native execution is successful, retain exact original permutation,
match order, SSD and rejected features. Check the existing production
Rust `match_pair` on the same native descriptor inputs; port only
verified algorithmic mismatches. Then reconstruct native second-index
rosette/camera state and run actual `AddImage` multi-frame
registration/RANSAC/refit.

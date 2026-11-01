# Checkpoint 255 — original StandardRosette index 1 and two-source native matcher

## Original native boundary

Checkpoint254 [decompile PR #62](https://github.com/Persie0/decompile/pull/62)
validated independent original ARM64 feature extraction of grayscale
`pixel_at(x,y)` and `pixel_at(x+1,y)`, followed by original native
`0x1263f0` descriptor matching. For 96×72 and 128×96 sources,
it observed 9 and 47 features respectively, with 5+5 and 25+25
nonzero-SSD matches in both directions. **Both source and target
indices remained zero** in that checkpoint.

Checkpoint255 executes the **original** `StandardRosette::+0x60`
native entry at `0x3450dc` a second time in that same native VM,
appending a second original camera clone and exact 36-byte pose to the
original rosette's two native C++ vectors. The synthetic source-provider
count becomes 2, making the original 0x345300 cardinality check
meaningful. The experiment verifies exactly 2 different retained
camera pointers, 2 original 36-byte poses, original LinearCamera vptrs,
null correction pointers, and all binary32 retained camera intrinsics.
No camera/pose vector contents are injected manually.

Original `StandardRosette::+0xa0 = 0x34587c` is then executed on
the same two input pixels for both **index 0** and **index 1**,
requiring bitwise-identical world rays because both cameras share
the controlled 62° FOV and identity orientation.

The same two independently native-extracted feature vectors are
then passed to original `0x1263f0` in both
`sourceIndex=0,targetIndex=1` and the reverse
`sourceIndex=1,targetIndex=0`. The native 20-byte match records
are preserved and compared to the checkpoint254 original index0→0
output; identical cameras/poses should give bitwise-identical matches.
This directly exercises native matcher camera selection at index 1.

## Strict limitations

This is **real original rosette index1 camera attachment**, but it
is *not* original `AlignmentEstimator::AddImage` called twice.
The test's two source images use the same synthetic camera FOV and
identity pose, the original image-provider count is a declared
host-side callback, and original AddImage higher-level
`0x120600`/RANSAC/refit has not yet run for two actual image
indices. Native Bionic math, real-device calibration/lens correction,
seam provenance and rendered output remain open.

## Validation plan

Verify pinned GCam APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
and original native `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Run `native_second_index_rosette_matcher.py` and
`validate_second_index_rosette.py` exclusively in public
`Persie0/Playground`, with single-use workflow and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Do not trigger Actions in private repositories.

Do not merge until the original ARM64 two-index test actually passes.

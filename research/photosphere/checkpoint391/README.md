# Photosphere checkpoint 391 — third original AddImage, native matcher-owned point rows

**Original**: checksum-pinned GCam 8.8.225 ARM64 `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint388–390 independently verified the **third** original AddImage uses genuine native descriptor matching, creates 25 projected-ray matches, executes 550 ARM64 rotation RANSAC trials with the explicitly test-controlled `rand()=[0,24]×550` stream, runs native support scoring and a real full-inlier refit, and returns **W0=1 at original `0x120918`**. Native SVD/refit output matches the existing source-backed Rust 9×f32 rotation model bit-for-bit. This was merged in decompile #179 and PhotosphereCleanroom #192.

**Next missing boundary**: does that accepted third-image robust result generate the same source-original 28-byte packed per-inlier point observations in the highlevel matcher and return success to its natural AddImage caller?

The `native_third_highlevel_matcher_owned_points.py` experiment inherits the genuine three-frame native VM and retains every original source return, calculation and stack frame up to `0x120918`. At that exact instruction it **observes** W0 but does not replace the original PC or synthesize a return. The original `0x120600` highlevel matcher then continues through each real `0x122384` 28-byte point-row append. At each original `0x120ee0` writer return the experiment verifies that the native-owned vector `pair+0x50` has grown by one 28-byte row and all original source bytes equal the actual original ARM64 writer's supplied input bytes. It records source values (four pixel f32s, two image i32s and original scale f32) and the actual C++ receiver/vector header.

At original natural highlevel return boundary `0x11db8c`, capture the original W0, **full native pair status/index fields, all 25 source-owned row bytes**, and then stop *before* AddImage's original reciprocal graph updates `0x122dbc`. Do not assume the highlevel succeeds or the pair has status0 until that source branch is executed and verified in public CI.

## Limits

This is still controlled synthetic imagery. The third image is a new C++ owner and new pixel buffer but its pixel content is a **copy of frame #2**; it is not a new independent sensor scene. All `rand` calls are controlled test-only values, not Android Bionic process state.

No native Ceres solver, full third AddImage graph return, pair matrix update, real camera calibration, seam blending or panorama image parity is claimed. The Rust companion only owns and decodes original packed records without keeping any raw C++ pointer; production `alignment.rs`, `stitch.rs` and Android camera capture remain unchanged.

## Validation

Use one **public** `Persie0/Playground` run with exact read-only SHAs of private source/app repositories, and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The original APK and ELF are checked by SHA, used ephemerally and deleted before archiving only synthetic source observations. No private-repository GitHub Actions.

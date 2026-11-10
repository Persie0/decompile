# Photo Sphere checkpoints 393–394 — genuine third-image reciprocal graph links

Original `liblightcycle.so` Google Camera 8.8.225 ARM64 SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## 393 — extend native third AddImage through real 0x122dbc

The merged checkpoint391 native same-VM experiment proved the third synthetic AddImage entered original descriptor matcher and produced 25 native match observations from genuine 550-trial native RANSAC, full-inlier SVD/refit and 25 source-appended 28-byte matcher point records. The original first graph-edge candidate was an image-0→image-2 pair with status0 and successful native highlevel return W0=1 at `0x11db8c`.

This research **does not stop at that return**. It executes the original ARM64 `TBZ` success branch and both unchanged original native `0x122dbc` reciprocal directed link calls at source `0x11dba4` and `0x11dbb0` on original C++ graph owners. It retains original owner pointers and native C++ 8-byte-element vector begin/end/capacity at `owner+0x10`, reads the full old and new vector content, and asserts:
- After the first call, owner A's prior elements remain byte-for-byte intact and **exactly one new opaque 8-byte element** is appended; B is unchanged.
- After the second reversed call, B's prior elements remain intact and **exactly one opaque 8-byte element** is appended; A is unchanged.
- The source AddImage success flag W28 is one at `0x11dbb8` before source postlink tree and subsequent pair candidates.

All link contents are recorded as **opaque raw bytes**; the two halves of each 8-byte element are not presumed to be image indices, pointers or scores. Neither host emulator nor Rust creates/mutates native graph-vector content. The original two-image graph remains in source memory: this is a third image added to an existing graph, not a reset pair.

**Stop at `0x11dbb8`**, before subsequent native AddImage postlink, dynamic pair selection, other candidate image matching, native Ceres or panorama rendering. Completing two reciprocal link calls does not imply those later paths executed or parity with full GCam final pixels.

The third frame uses a new image buffer but copies the second frame's synthetic pixels, and the original 550 native RANSAC trials use explicit test-only `rand()=[0,24]×550`. Do not claim independent camera viewpoint or Android Bionic PRNG parity.

## 394 — safe Rust graph-vector append receipts

Isolated Rust `native_graph_link_receipt` validates source-observed opaque 8-byte vectors. Rejects missing/new multiple elements, mutation of any prior element, changes to the wrong owner, and overlong input before allocating a Rust-owned copy. A differential test checks all original before/intermediate/after graph-vector elements against one independent ARM64 native source JSON oracle; no C++ pointers are stored in Rust, and no production graph/link, `alignment.rs`, `stitch.rs` or Android camera changes are introduced.

## Validation

One **public `Persie0/Playground` grouped workflow** with exact-SHA, read-only checkouts of PRIVATE decompile and PhotosphereCleanroom, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Download the original APK from private release only in the public CI runner; checksum both APK and extracted ELF and delete them before archiving **only synthetic numeric/source trace output**. Original native step must actually return successful links or CI fails. Then validate all Rust library + integration tests with native oracle in the same workflow. Never trigger GitHub Actions in private repos.

## Runtime native owner-pointer provenance established

The successful original numeric [Playground #42734360315](https://github.com/Persie0/Playground/actions/runs/42734360315) source oracle shows graph owner **A** started with degree **0**, graph owner **B** with degree **1**; after both native `0x122dbc` calls they had **1** and **2** elements, respectively. The original first new 8-byte element is precisely the original B graph owner's 64-bit little-endian native address, and the second new element is precisely original A's native address. Prior B neighbor content is unchanged.

Thus **for this source-verified third-image case**, the eight-byte element is a native pointer to the adjacent original graph owner — an observation that extends beyond the earlier opaque-byte-only ABI guarantee. The Rust companion verifies the original A→B and B→A exact address equations and normalizes the result to two directed edges plus **initial/final degrees**, without retaining emulator/native addresses in the safe normalized result. It still does not infer whether this native structure has additional tags or lifetime semantics for other camera/graph fixtures; no full postlink tree or pair-selection parity is claimed.

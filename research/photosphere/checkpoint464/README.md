# Photosphere checkpoint464 — source-original third Ceres RB-tree registration

## Prior native boundary

[Checkpoint463](../checkpoint463/README.md) passed on the public Playground runner on 15 November 2026. The original GCam 8.8.225 ARM64 Ceres owner receives its third parameter (the original stack-backed dimension-two pointer), traverses the original two-node map, calls the original overlap helper, allocates and initializes an 80-byte owner, then stops **before** insertion at `0x133ddc`.

## Opt-in original source-native probe

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES463=1 PHOTOSPHERE_FOURTH_CERES464=1`. Only the checkpoint463 probe invokes checkpoint464, and it does so **after** all checkpoint463 pre-insertion invariants are checked. Previous modes remain unchanged.

`live_third_parameter_tree_insert.py` resumes from the actual source-original VM/register/memory state at `0x133ddc`. It admits only original insertion, source red-black balancing and original vector-growth function PC ranges, plus existing explicit host-import shims for malloc, memmove and free. It requires original opcode pins; original 48-byte tree-node allocation; a lower-key third node inserted as the left child of the black root; real native balancing; original tree count 3 and updated leftmost pointer; unchanged registered 80-byte objects; a 32-byte vector allocation and 16-byte source-requested memmove before freeing the previous vector; and an original source return to caller `0x134858`. The post-return caller should still contain only its first two result pointers because the third lookup return has not yet been stored.

The assertions below were **verified** by the pinned original-native public run documented at the end of this page. An unexpected branch, rotation, native error, or different allocator growth behavior still fails rather than being silently simulated. The source ARM64 bytes, original cameras, observation/cost/loss, and owners are never patched by the 464 probe. Original APK and ELF integrity must be pinned to checkpoint463 hashes.

## Validation

Run only public `Persie0/Playground` GitHub Actions with a read-only SHA-pinned private research checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify the binary SHA256s from checkpoint463, previous checkpoint receipts, and the nested `original_source_464_third_tree_insert_probe` result, then remove the original binaries before uploading any source-only diagnostic.

No private repository GitHub Actions; no PhotosphereRust change until native proof passes. The fourth parameter, residual registration, Ceres numerical solver, exposure equalization and device panorama parity remain outside this checkpoint.


## Native diagnostics and corrected header interpretation (15 November 2026)

The first [public run #43763912507](https://github.com/Persie0/Playground/actions/runs/43763912507) passed source syntax and original APK/ELF SHA256 checks. Original ARM64 execution reached the post-return tree checks but the probe failed an over-specific 192-byte PImpl assertion. The second [public diagnostic run #43764806478](https://github.com/Persie0/Playground/actions/runs/43764806478) preserved all original bytes and gathered *all* state differences rather than stopping on the first mismatch: the only failing state was exactly four changed bytes in the two pointers at `PImpl+0x30` and `PImpl+0x38`. Source-original registration, native RB-tree shape and owner vector were otherwise verified by the strict nested probe before that final assertion.

The actual source initializer sets `PImpl+0x30` to its sentinel at `PImpl+0x38` in the empty-tree case. The populated tree uses `+0x30` for **leftmost** and `+0x38` for **root**. Adding the new minimum source key updates **leftmost** to the third red child; the black root remains the first tree node. The count at `+0x40` becomes 3. The corrected checkpoint464 PImpl comparison preserves every other byte unchanged.

The third [public run #43765363055](https://github.com/Persie0/Playground/actions/runs/43765363055) passed the corrected 464 native probe and then failed the **outer checkpoint455 postcondition**, which still assumed the older two-owner source map. The opt-in 464 path now propagates the third native tree pointer through the 455 postcondition while keeping the checkpoint454–463 no-464 behavior byte-identical. [Public run #43765677240](https://github.com/Persie0/Playground/actions/runs/43765677240) **PASSED** the corrected outer-stage assertion and complete original source-native regression chain using read-only pin `9eaca1b3660a994b8405e0346dfe8c3aacb7a02c`.

## Verified original-native result — 15 November 2026

[Public Playground Actions run #43765677240](https://github.com/Persie0/Playground/actions/runs/43765677240) **PASSED**. It checked original GCam 8.8.225 APK and `liblightcycle.so` SHA256 hashes, Python syntax, all earlier original-native stages 454–463, and the new opt-in stage 464 via the true original source ARM64 execution path. All original APK and ELF files were removed before the source-only artifact was uploaded; all GitHub Actions ran in **public Playground**.

Checkpoint464 executed **93 source-original ARM64 instruction entry points**, including **10 in the original red-black balancing helper**, from native Ceres `0x133ddc` to original caller `0x134858`. The third source dimension-two Ceres parameter inserted as the **red left child** of the existing black root; the previous second node remained its red right child. The PImpl header preserved the original root at `+0x38`, moved the leftmost pointer at `+0x30` to the new third node, and advanced the native map count at `+0x40` to **3**. No rotation was needed on this concrete source key order; the source original balancing helper nevertheless ran and returned.

The third 48-byte tree-node fixture pointer was `0x7829df10`, SHA256 `afd00c8b840d8aeb7dbaf9674a16ec189aff39cacae5d07530053d04346c7874`; the source-native 32-byte owner-vector allocation was at `0x7829df40`, with its **24 bytes of three used owner pointers** SHA256 `4d291d1ddccef4a897f0a5290adf7d420273131e85ac93260711450458e0d136`. All three original 80-byte parameter objects and the source 4-pointer input, 28-byte observation, native cost/loss, and earlier tree-node fields were verified unchanged outside the new left-child link. The actual source requested a 16-byte vector copy through the explicitly declared VM host memmove and freed the previous two-owner vector through the explicit host free service.

The stage stops at `0x134858` **before** the caller stores the third object pointer in its four-result-pointer array. Fourth source parameter lookup (dimension one), residual registration, nonlinear solver, exposure equalization and finished panorama pixels are **not** covered. The imported allocator/copy/free services still do not establish original Android Bionic parity. No PhotosphereRust port is justified by Ceres bookkeeping alone.

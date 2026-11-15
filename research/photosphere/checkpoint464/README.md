# Photosphere checkpoint464 — source-original third Ceres RB-tree registration

## Prior native boundary

[Checkpoint463](../checkpoint463/README.md) passed on the public Playground runner on 15 November 2026. The original GCam 8.8.225 ARM64 Ceres owner receives its third parameter (the original stack-backed dimension-two pointer), traverses the original two-node map, calls the original overlap helper, allocates and initializes an 80-byte owner, then stops **before** insertion at `0x133ddc`.

## Opt-in candidate, not yet verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES463=1 PHOTOSPHERE_FOURTH_CERES464=1`. Only the checkpoint463 probe invokes checkpoint464, and it does so **after** all checkpoint463 pre-insertion invariants are checked. Previous modes remain unchanged.

`live_third_parameter_tree_insert.py` resumes from the actual source-original VM/register/memory state at `0x133ddc`. It admits only original insertion, source red-black balancing and original vector-growth function PC ranges, plus existing explicit host-import shims for malloc, memmove and free. It requires original opcode pins; original 48-byte tree-node allocation; a lower-key third node inserted as the left child of the black root; real native balancing; original tree count 3 and updated leftmost pointer; unchanged registered 80-byte objects; a 32-byte vector allocation and 16-byte source-requested memmove before freeing the previous vector; and an original source return to caller `0x134858`. The post-return caller should still contain only its first two result pointers because the third lookup return has not yet been stored.

**These are assertions to test, not findings.** An unexpected branch, rotation, native error, or different allocator growth behavior must fail rather than being silently simulated. The source ARM64 bytes, original cameras, observation/cost/loss, and owners are never patched by the 464 probe. Original APK and ELF integrity must be pinned to checkpoint463 hashes.

## Validation

Run only public `Persie0/Playground` GitHub Actions with a read-only SHA-pinned private research checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify the binary SHA256s from checkpoint463, previous checkpoint receipts, and the nested `original_source_464_third_tree_insert_probe` result, then remove the original binaries before uploading any source-only diagnostic.

No private repository GitHub Actions; no PhotosphereRust change until native proof passes. The fourth parameter, residual registration, Ceres numerical solver, exposure equalization and device panorama parity remain outside this checkpoint.


## Native diagnostics and corrected header interpretation (15 November 2026)

The first [public run #43763912507](https://github.com/Persie0/Playground/actions/runs/43763912507) passed source syntax and original APK/ELF SHA256 checks. Original ARM64 execution reached the post-return tree checks but the probe failed an over-specific 192-byte PImpl assertion. The second [public diagnostic run #43764806478](https://github.com/Persie0/Playground/actions/runs/43764806478) preserved all original bytes and gathered *all* state differences rather than stopping on the first mismatch: the only failing state was exactly four changed bytes in the two pointers at `PImpl+0x30` and `PImpl+0x38`. Source-original registration, native RB-tree shape and owner vector were otherwise verified by the strict nested probe before that final assertion.

The actual source initializer sets `PImpl+0x30` to its sentinel at `PImpl+0x38` in the empty-tree case. The populated tree uses `+0x30` for **leftmost** and `+0x38` for **root**. Adding the new minimum source key updates **leftmost** to the third red child; the black root remains the first tree node. The count at `+0x40` becomes 3. The corrected checkpoint464 PImpl comparison preserves every other byte unchanged.

The third [public run #43765363055](https://github.com/Persie0/Playground/actions/runs/43765363055) passed the corrected 464 native probe and then failed the **outer checkpoint455 postcondition**, which still assumed the older two-owner source map. The opt-in 464 path now propagates the third native tree pointer through the 455 postcondition while keeping the checkpoint454–463 no-464 behavior byte-identical. [Public run #43765677240](https://github.com/Persie0/Playground/actions/runs/43765677240) was started with this outer-stage correction and read-only pin `9eaca1b3660a994b8405e0346dfe8c3aacb7a02c`; **its overall result must be checked before any verified/merged claim**.

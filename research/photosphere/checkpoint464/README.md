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

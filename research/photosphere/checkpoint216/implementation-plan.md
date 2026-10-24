# Checkpoint 216 implementation plan

Finish the bounded, serial source-camera callback to native color-worker join. Reuse the recovered ROI warp, clipping, mask crop, extension, color pyramids, occupancy and accumulation. Retain the current live renderer until the real camera identity, upstream seam labels and complete canvas memory contract are established.

1. Restore app main 307a750 and research main 44d98cb after workspace cleanup; verify all 141 app product blobs against GitHub.
2. Correct the checkpoint215 probe's mistaken constructor argument: the first argument is mapping thread count, not a step. Confirm explicit single-thread execution without pthread/futex replacements.
3. Capture the original complete source worker with its actual serial mapper. Preserve callback order, samples, intermediate canvas hashes and complete final RGB.
4. Port one bounded composed adapter with prechecked layouts, binary masks, level counts and shared five-million-pixel allocation guard. Keep it private until the remaining production contracts are proved.
5. Group Rust and Android validation at the end, review the diff, publish and merge app plus research. Update all three research indexes and retain corrections and limitations.

Work is sequential. No agent review is claimed. Existing authorization covers pushes, pull requests and merging these changes.

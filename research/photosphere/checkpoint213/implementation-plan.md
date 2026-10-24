# Checkpoint 213 — renderer handoff and live warp arithmetic

Continue the user-authorized GCam mapping/port work from merged app b60b879a7d6403aec2213a65084f4fb0c520b1f5 and research b2af895e86a77ac077a68cac0dc06fd54902fdb9. Integrate and merge verified changes. Group product validation at the end, as requested.

1. Restore the exact merged source after workspace maintenance; preserve older local worktrees.
2. Recreate native numeric fixtures from the pinned ELF for FastPixelMapper, RGB sampling, blend strips, projected bounds, ordered wrapping and level granularity.
3. Port native binary32 interpolation and RGB rounding into the selected NativeFast10 renderer, preserving global crop/tile anchors and mixed-validity fallback.
4. Port checked private strip/wrap planning and projected bounds; leave their production selection pending the actual native source/mask adapter.
5. Retain camera/renderer findings, corrections and unresolved dependencies. Recheck state ownership with bounded instruction assertions.
6. Review the complete diff; run the grouped Rust suite and public Playground Android validation against a fixed app commit. Preserve evidence privately, then merge app and research changes.

The current implementation is an independent RGB multiband renderer. These ports do not establish complete native YUV-renderer selection, actual camera/lens identity, physical-device or UI equivalence.

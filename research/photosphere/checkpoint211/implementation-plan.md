# Checkpoint 211: warped patch and unit-mask handoff

**Goal:** connect the original warped RGB patch and cropped unit mask to the existing native color-pyramid chain, retaining direct original-code evidence and explicit limits.

**Architecture:** extend the existing private Rust path. Execute original crop/view 0x31fb10 and RGB boundary propagation 0x3252b0, then the actual source worker with a declared controlled mapper. Port the confirmed patch handling and source-origin/chroma geometry. Keep the production renderer selection until the camera/seam producers are established.

**Baseline:** app main 5ed46544b2310f27e443a0d5c262e511593a76b5; research main f57ec97b6274ff5ca86dbfc7a50e6aefd8e01dad. Work sequentially in the existing linked worktree. Group validation at the end; all own changes are authorized for integration.

- [x] Execute native byte-mask view and RGB boundary propagation with independently padded strides, holes, competing seeds, zero-valued channels and nonbinary masks.
- [x] Trace and execute 0x323310 clipping/allocation/mapper handoff. Identify the concrete factory vtable and retain the distinction between a controlled mapping callback and actual camera mapping.
- [x] Establish signed source origins and chroma dimensions at 0x32114c; compare full source-worker output against composed Rust helpers where the observed domain is supported.
- [x] Implement only confirmed patch preparation and source-builder contracts, with direct fixture comparisons and bounded failure checks.
- [x] Run grouped Rust checks, review the complete diff and record results/limits. Publish and merge app and decompile changes.

**Review focus:** inclusive world bounds versus local strided views; FIFO neighbor ordering and the all-three-nonzero RGB seed predicate; immutable masks/padding; signed-even origins and native chroma phase extents; explicit controlled callback and unsupported-domain limits.

**Final outcome:** app PR16 merged at 15a976558d359ee62ab584b11191540ecf0da319; tested source d93a5033b8b38ac624ae97109700c98d7cf822fd; final Rust 335/17, no failures; 126 product blobs match. The enclosing research PR retains all findings/probes/limits.

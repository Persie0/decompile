# Checkpoint 212: production provider unit-mask materialization

**Goal:** prove and port the provider callback that turns seam run-length masks into binary per-image unit masks, including optional aligned bounding crops.

**Architecture:** execute original dense-mask ingestion, provider +0x28, RunLengthImage fill/crop and output bounds in the checkpoint211 VM. Independently materialize the same binary mask directly from a borrowed dense byte plane, avoiding an unnecessary host RLE encode/decode round trip. Retain actual producer/callback selection limits.

**Baseline:** app main 15a976558d359ee62ab584b11191540ecf0da319; research main 5198a71a979a01c880869913541376f1cc442d85. Work sequentially; group relevant validation at the end and merge all own changes.

- [x] Execute GlobalVoronoi 0x33262c and FullProjection 0x334f20 from valid indexed provider state, including original dense ingestion and RLE fill/crop.
- [x] Establish zero/nonzero semantics, output fill byte, bounding-box padding, even leading coordinates, empty-image behavior and immutable padded source input.
- [x] Port confirmed dense-input equivalent mask materialization with checked geometry/allocation and independently captured original fixtures.
- [x] Connect this producer to the complete controlled source-worker fixture where supported, without selecting an unproven live camera path.
- [x] Review the full diff, run one grouped final Rust batch, retain all results/corrections/limits and merge app/research changes.

**Review focus:** graphcut byte100 versus unit-mask byte1; independent strides; even local crop alignment with signed world origins; padding/endpoint arithmetic; native empty-mask 4x4 result versus caller reachability.

**Final outcome:** app PR17 merged at b60b879a7d6403aec2213a65084f4fb0c520b1f5; tested source 467b34fbfa9ffbb4b70264845587caabc927d998; final Rust 338/17 with no failures; 128 product blobs match. All research integration/provenance is retained by the enclosing PR.

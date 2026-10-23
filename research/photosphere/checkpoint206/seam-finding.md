# Checkpoint 206: seam residual-partition parity candidate

## Finding

`engine/src/seam.rs::graph_cut_pair` currently assigns every overlap node outside the source-reachable residual set to the new image (`choose_new = !reachable[node]`). The pinned native path does not define its output as that complement. After IBFS, raw ELF `0x33dc58` seeds label `1` at the sink ID and writes label `1` only for nodes reached by the positive-residual sink flood; all remaining nodes keep label `0`. The wrapper at raw `0x33b910..0x33b93c` clears one of the two prefilled masks according to label `0` versus `1` (the detailed existing register trace is checkpoint 65 in `google-camera-photosphere-progress.md`). Thus residual nodes connected to neither terminal have a defined native default, while current Rust assigns them to the new side.

A concrete trigger is two identical, fully overlapping source images. At every overlap pixel, native unary terms are equal (signed difference zero), and there are no old-only/new-only coverage-boundary terminals. The image pairwise term may still contribute the recovered positive 0.01 floor, connecting overlap nodes to each other; it creates no terminal route. The overlap graph therefore has no positive-capacity route from either terminal. Native sink flood leaves every node at label `0`, preserving the first mask (the Rust parity impact is old-owner if the caller supplies the accumulated mosaic first); current Rust's `!source_reachable` selects the new image throughout. The minimal residual-graph probe records this discrepancy and checks that the proposed classification retains both existing hard-terminal outcomes.

## Proposed patch shape

Use reverse residual reachability from the sink (`can_reach(sink)`), and select the new image only for overlap nodes in that set. With the current paired-edge representation, reverse BFS from vertex `v` follows a stored adjacency entry only when its paired arc `edge.rev` has positive capacity. This is the direct Rust analogue of the native final sink-side flood. The proposed patch is saved in `seam-native-partition.patch`; the isolated executable model is `seam-tie-partition-probe.py`.

Probe output:

- Identical full overlap with two connected overlap nodes: source-reachable `[false,false]`, can-reach-sink `[false,false]`, current chooses new (`mismatch=true`), proposed chooses old.
- Old-only terminal: source-reachable `true`, can-reach-sink `false`; both current and proposed choose old.
- New-only terminal: source-reachable `false`, can-reach-sink `true`; both current and proposed choose new.

## Evidence and boundaries

The original binary is `decompile189/research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (manifest `decompile189/research/native/manifest.json`). Useful raw addresses:

- `0x33dc58`: post-solve sink label initialization and residual flood; checkpoint 64 documents exact threshold `capacity >= 1`.
- `0x33b910..0x33b93c`: graph label to mask clearing; checkpoint 65 documents `label 0` clears the second mask and `label 1` clears the first mask.
- `0x33bcd8..0x33be60`: signed unary reduction and conversion; negative values create source-terminal edges, nonnegative values sink-terminal edges, capacities truncate after scaling by `1,000,000`.
- `0x339600`: recovered exposure unary cost kernel, with luma thresholds.
- `0x3390a8`: recovered pairwise image cost path.

This was verified by executing original ARM64 instructions from the SHA-pinned ELF under Unicorn, rather than only by a model. `seam-native-finalizer-unicorn.py` constructs native-layout solver objects and enters raw `0x33dc58`; only allocator/free/memmove entry points are intercepted. The fixture and expected results are recorded in `seam-native-finalizer-probe.json`. A two-node connected neutral graph with positive residual pairwise arcs produces labels `[0, 0]`; adding a positive second-pixel-to-sink residual produces `[1, 1]`. The one-node source-only and sink-only cases independently confirm the terminal orientation. The pair primitive contract for this port is first argument = accumulated/old image and second argument = incoming/new image, as currently used by the parent patch. The wrapper at `0x33b910..0x33b93c` preserves the first mask for label 0 and the second for label 1; this establishes the old-owner default for the pair primitive without claiming outer JPEG chronology. Remaining output differences from IBFS versus Dinic choices on non-unique minimum cuts, exact native graph-node order, or different final residual graphs are not resolved.

The in-module fixture shape is also saved as `seam-tie-test-draft.rs`: two valid 128-gray pixels, identical in both sources, yield equal zero exposure unary and zero pairwise difference, with no exclusive-coverage neighbor. It expects `[false,false]` after the proposed partition fix. A second test block checks that source and sink hard terminals continue selecting old and new respectively.

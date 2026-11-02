# Checkpoint 277 — original ARM64 component construction, largest-component eligibility, and cache invalidation

## Reproduction source

Original **Google Camera 8.8.225 ARM64**, exact APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Public [Playground native disassembly #41463590896](https://github.com/Persie0/Playground/actions/runs/41463590896) **passed**, decoding original ELF bytes (not Rust approximations) for `0x1252d4..0x1255a0`, `0x11ef24..0x11f070`, and `0x11e3e4..0x11e4b4`.

## Original graph component builder — 0x1252d4

- `x0` owns a node-pointer vector with begin/end at offsets `+8/+16` (the original estimator stores this at `+0x90`, so it aliases its actual graph-node owner vector at estimator `+0x98`).
- `x1` is the growable native component output. The estimator passes `estimator+0xb0`.
- The original first pass clears each graph node's visited byte **`node+0x28`**. Proven instructions: `0x125338/0x12533c` clear pairs of nodes; `0x12535c` clears a scalar tail.
- The next pass skips already visited nodes at `0x125388..0x125390` and calls the native recursive/iterative collection helper **`0x125514`** at `0x1253a4` on each unvisited node, with a temporary node-pointer vector on stack.
- The output is a vector of **24-byte (0x18)** component entries. The original builder checks/reserves capacity at `0x1253a8..0x1253f0`, writes tree nodes with **32-byte (0x20)** original allocations at `0x1254a4..0x1254bc`, and writes component size at **tree node `+0x1c`** via `0x1254b8`; it later increments the corresponding record at `0x125428..0x125430`.
- This is an *instruction-level* reconstruction. The exact semantic identity of the temporary list and final component record is supported by prior checkpoint41 but should still be checked on a running native two-image component query.

## Original largest-component eligibility — 0x11ef24

This is an **eligibility query for a requested image index**, not a command that unconditionally removes other images.

1. Negative requested indices are diverted to the invalid-input path by `0x11ef34 tbnz w1,#31`. The owner count is `(end-begin)/8` from `estimator+0x98`, checked by `0x11ef38..0x11ef50`.
2. The component cache vector at **`estimator+0xb0`** is inspected. When empty, the original calls **`0x1252d4`** with `x0=estimator+0x90`, `x1=estimator+0xb0` at `0x11ef64..0x11ef68`, thereby lazily constructing the component cache.
3. Cache entry size is **0x18** bytes. The loop `0x11efb4..0x11efc0` reads a 32-bit component member count at each entry **`+0x10`** and accumulates the maximum `w9` with `csel w9,w14,w9,lt`.
4. The query searches component membership in a native tree rooted by the entry's **`+8`** pointer (`0x11efd0`) and traverses 32-byte tree nodes through links `[node]` and `[node+8]`, comparing a node integer key at **`+0x1c`** with the requested image index (`0x11efe4..0x11eff8`).
5. When a matching component is found, `w13` is set to its count; the function ends with **`0x11f010 cmp w13,w9; 0x11f018 cset w0,eq`**, returning true for every image in any component tied for **maximum** size. This **includes ties**, not only a single arbitrarily chosen component.

## Component cache invalidation — 0x11e3e4

The original removal path checks the image count against several original rosette/provider virtual-count methods, then calls **`0x122eb0`** at `0x11e484..0x11e488` to clear the graph-node adjacency helper state. At `0x11e48c..0x11e4b0` it starts destroying cached component-tree entries held at **`estimator+0xb0`**. This is source evidence that a persistent component cache must not survive arbitrary image removals.

## Production parity implications

- The current Rust `alignment.rs::build_pair_edge` stores one **undirected** edge for accepted pairs, while original GCam stores two reciprocal native node-pointer adjacency entries. These are equivalent for a successful two-node undirected connectivity query; **native pointers must never be hardcoded in Rust**.
- Rust `solve_alignment_from_edges` currently operates on its accepted edge list and has no direct copy of this original *per-image largest-component eligibility query*. Do **not** blindly drop nonlargest components during pose optimization: original `0x11ef24` is a separate eligibility API, potentially used at a different stage.
- Future checkpoint278: call the original `0x11ef24` on a correctly constructed **two-image reciprocal native graph**, verify both image indices return 1 and out-of-range returns the original error path. Then compare the exact eligibility result to a Rust helper before integrating it at the corresponding app API boundary.

## Limits

These results are **original-binary disassembly**, not executed original GetValidImages/component query. Checkpoint276 original AddImage tree traversal is independently under active validation; do not claim full AddImage return, component cache materialization, real Android Bionic RNG, calibrated camera correction, panorama seam provenance, or device pixel parity on the basis of this report.

Only public `Persie0/Playground` Actions were used. No private-repository Actions.

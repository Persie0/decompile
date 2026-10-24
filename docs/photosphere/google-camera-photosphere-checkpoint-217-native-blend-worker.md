# Checkpoint217: narrow pyramids and complete serial Blend composition

The port now covers the original worker's thin-patch behavior and the complete serial Blend scheduling-to-accumulation join in the measured unsplit domain. It reuses existing warp, masks, color pyramids, occupancy, accumulation and finish helpers. Actual source cameras and upstream seam labels remain caller inputs, so the live renderer is not switched.

## What the original thin cases actually do

Checkpoint216 retained completed two/three-pixel experiments but did not establish that the two-pixel cases contributed. Instructions at `0x3211b8` and `0x3211c4` check warped width/height against three and return before color conversion when either is smaller. Two-pixel axes therefore run the mapper and mask crop, then skip accumulation; disjoint and one-pixel intersections skip earlier.

Three-pixel RGB continues. Reduced chroma and higher pyramid slots can have two-sample axes. Original byte predictor `0x3a3d48` and signed reducer `0x3a4740` explicitly copy these short axes instead of applying the five-tap filter. Ten original byte/signed fixtures cover 2x2, 2x3, 3x2, 2x17 and 17x2, nonconstant signed input, independent strides and unchanged input/output padding. Their 96 active outputs match the port. Six complete narrow workers additionally establish the builder, source-mask, occupancy, accumulation and final RGB joins, including a three-pixel square with nonzero source phase.

The app now admits two-sample owned planes, three-pixel RGB construction and two-pixel post-warp no-op behavior. The copy branch leaves the other axis's filtering/rounding intact. A checked 32-slot owner limit bounds allocation and work now that two-sample recurrences may persist. This is a host resource cap, not a recovered restriction of the original factory. Single-sample axes and odd source origins remain outside the port's supported domain.

## Complete original driver and composed port

The new original-entry probe runs actual `0x320058` with one mapping thread, through all actual `0x32114c` workers. Eleven cases make twelve source submissions and 36 worker dispatches. They include interior/edge/corner crossings, thin three-pixel strips/squares, mixed/invalid mapping and two overlapping sources. The actual driver submits original, minus-width and plus-width rectangles; input image/mask storage and padding remain unchanged. Measured normalization, fill, no-wrap collapse and RGB export follow the complete accumulation.

The new private `blend_mapped_source` connects the retained planner to the recovered worker. It borrows ordinary unit-mask crops and owns a checked copy only for clearing planned overlap columns. Region eligibility and point projection remain explicit caller inputs. Canvas/occupancy are consumed together, so an error cannot expose partially accumulated state. Zero-origin canvases with even width define this checked driver domain.

Tests compare all recorded callback sequences, planned rectangles, occupancy, 180 cumulative source-level plane hashes and metadata and every one of 13,056 new final RGB bytes. The raw full-driver corpus retains an additional 360 worker-level plane snapshots; app composition checks compare 120 at source-submission boundaries, while six narrow workers compare 60. This distinction avoids claiming all intermediate snapshots were asserted.

The new complete driver corpus is unsplit, no-wrap finish, N=4 and contrast=2. Split scheduling has prior original fixtures, but complete split-driver output is not newly proved. The host five-million-pixel patch/mask cap can reject native regions or overlap-expanded strips. Complete large-canvas memory behavior, actual source-camera/session identity, upstream seam outputs, live native-YUV selection and physical image/UI/exposure/timing/encoding equality remain open.

## Validation and persistence

The grouped full Rust suite passes 362 checks / 17 targets. A final library recheck after formatting passes 326, without adding them again to the distinct count. All 145 product blobs match tested source `54e9bce6d14234665fc73dd14fae9c82dec4b1e6`. [App PR26](https://github.com/Persie0/PhotosphereCleanroom/pull/26) contains the port; final Android/merge pins are retained with [all evidence](../../research/photosphere/checkpoint217/README.md) after validation. Findings, rejected scope and corrections are preserved in the checkpoint and all three research indexes.

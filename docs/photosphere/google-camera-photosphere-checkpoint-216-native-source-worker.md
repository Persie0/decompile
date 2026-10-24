# Checkpoint216: serial mapper to native color worker

The original source worker now runs with its actual FastMapper and RGB sampler, from a controlled point-coordinate callback through final normalized/collapsed RGB. The clean-room adapter composes those same recovered contracts with bounded patch allocation. This closes the previously isolated warp-to-worker join within the measured domain; it does not select a production source camera or replace the app's live renderer.

## Corrected thread-runtime diagnosis

Original factory `0x31f140` takes `(thread_count, levels, wrap, contrast)`. Instructions at `0x31f154`, `0x31f19c` and `0x31f250` preserve the first argument into parent+0x200 while storing levels and contrast at +0xc/+0x10. The source helper `0x323310` loads that count into w6 and independently passes literal step ten in w1. FastMapper `0x33ea50` compares the count against one at `0x33ec4c`: counts greater than one enter the parallel implementation.

Checkpoint215's driver passed `(10,4,wrap,0)`. Its pthread/futex failure therefore followed an explicitly requested ten-thread configuration; it did not establish a blocker for serial execution. Two fresh original constructor calls retain the observed fields for `(1,4,0,2)` and `(10,4,0,0)`. The composed worker uses one mapping thread and completes without pthread/futex replacements.

## Original combined oracle and port

`native_source_worker_probe.py` calls original `0x32114c` and controls only the point callback consumed by the actual FastMapper. Clipping, zeroed patch allocation, the ten-pixel ROI grid, mixed-cell exact mapping, clamped RGB sampling, RGB extension, color conversion, chroma phase/resize, all source pyramids, masks, shared occupancy, channel accumulation, normalization, coarse fill, collapse and final RGB export execute from the pinned ELF. Existing storage services, preallocated hash capacity and two declared nonfatal logger skips remain harness limits.

Nine cases retain ten source submissions, eight active contributions, 552 point callbacks and 1,383 RGB sampler calls. Cases cover a full map, mixed clipped geometry, phase-shifted source, two overlapping sources, negative canvas origin, phase-shifted crop, wholly invalid mapping, disjoint source and one-column contact. The app test compares all callback coordinates/order, all 100 cumulative Y/Cb/Cr plane hashes and dimension/origin/phase metadata, every sorted occupancy record after every submission and every one of 13,890 final RGB bytes.

The private `accumulate_mapped_source` borrows strided source RGB and binary mask, clips and borrows the mask view, allocates a zeroed patch, calls the shared warp and consumes canvas/occupancy through the existing color worker. The warp's checked dimension helper is reused before RGB allocation; five million pixels bounds this patch's RGB to 15,000,000 bytes. This does not bound the already allocated whole canvas or establish phone performance. Invalid layout/depth/contrast/active-mask values are rejected before the point callback. Checked color-pyramid geometry requires at least 4x4 and even clipped origins; two/three-pixel patches and odd origins remain unsupported, while disjoint and one-pixel-axis contact follow native no-op behavior.

The first reconstructed observer recorded scratch x3/x4 alongside sample coordinates. Those fields were corrected before publication: output patch coordinates are derived from sampler x1 relative to the mapped plane's data/stride. All final RGB hashes remain identical to the retained pre-cleanup notes. The checkpoint216 working copy was rebuilt after workspace pruning; baseline equality was checked against all 141 checkpoint215 product blobs before implementation.

## Validation and remaining scope

The final grouped local suite passes 359 Rust checks across 17 targets. All 143 product blobs match tested source `c36220efb3bb6f522442b0cdab43df3910670d56`. [App PR24](https://github.com/Persie0/PhotosphereCleanroom/pull/24) contains the port; [Playground run40095281009](https://github.com/Persie0/Playground/actions/runs/40095281009) runs the exact-source Android group. Final Android and merge pins are recorded with the checkpoint evidence after that run finishes.

Actual source-camera subtype/calibration, constructor-to-session pointer identity, upstream seam labels/bounds, complete bounded-memory native canvas integration and live native-YUV selection remain open. Wrapped/parallel worker execution, real-device exposure and skipped-area attribution, complete UI/lifecycle and exact encoding equality are not established by this controlled no-wrap, four-level, contrast-two corpus. This is a measured composition advance, not full 1:1 equality. See [all retained evidence](../../research/photosphere/checkpoint216/README.md).

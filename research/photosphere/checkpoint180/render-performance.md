# Renderer performance evidence, checkpoint180

Same locked Rust1.99.1 release profile, baselinec3453089 versus implementation9a6c86e1, six1024×768 sources,4096 output width,10 bands,two workers. The binaries use the unchanged stitch_speed example. Each process performs five full stitches and unchanged alignment/recovery fixtures. ABBA order gives two process measurements and ten stitch trials per version; the CPU measurement is user+system child-process time, including preparation and alignment fixtures. It is not a stage-only CPU counter.

The first ABBA wall-only run was noisy: overall trial medians7786.5ms before and8037.2ms after, so that run alone did not support a speedup. All20 decoded RGB FNV digests matched. The follow-up explicitly captured process CPU time:

| Version | CPU seconds, two runs | Mean CPU seconds | Wall seconds, two runs |
|---|---|---|---|
| Before |88.246,96.625 |92.436 |52.844,61.766 |
| After |56.884,74.851 |65.867 |38.531,46.120 |

This follow-up measured28.7% less mean process CPU and26.1% less mean process wall time. All20 decoded digests matched, as did all20 in the earlier ABBA run. Run-to-run variation remains material; these are host synthetic-fixture measurements, not phone/device/stock GCam timing or a universal29% speedup promise. Exact samples, executable hashes and process timing fields are in render-controlled-cpu.json and render-performance-summary.json. Scripts and exact source pins permit reconstruction; binaries are not duplicated into this repository.

The separate component harness runs200000 query pixels through10 levels for1/2/3 source IDs. Its before/after pairs were93.9/48.8,91.3/46.8ms (one source),176.2/59.0,180.7/62.6ms (two),260.3/82.8,283.1/78.2ms (three). It deliberately black-boxes coordinates/source/level, suppressing optimizer simplifications available in an integrated renderer, and must not be substituted for full stitch timing. Query sums match exactly. Eager base-coordinate lookup remains a reviewed tradeoff; no additional heap memory is allocated in the pixel loop.

Reproduce with tools/photosphere/checkpoint180/render_mask_bench.py and mask_weight_bench.py. Source, native-oracle, Android and original-device parity claims remain distinct.

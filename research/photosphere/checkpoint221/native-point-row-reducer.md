# Native point-row reducer: static contract

Date: 2026-10-27. This is static inspection of the original ARM64 ELF and retained disassembly, with supporting camera lineage from checkpoint 218 and matcher findings from checkpoint 220. Addresses are raw ELF virtual addresses. No reducer original-entry execution fixture was found in the searched retained research, tools or app tests; no reducer execution, device capture or fresh test was performed here. The findings are suitable for a bounded source port, but tied output identity has not been checked against native execution.

| Input | Identity |
| --- | --- |
| APK | `com.google.android.GoogleCamera_8.8.225.510547499.09-66251366_minAPI33.arm64-v8a.nodpi._apkmirror.com.apk` |
| APK SHA-256 | `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` |
| `liblightcycle.so` SHA-256 | `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` |
| Research baseline | `6f4875861` |
| App source considered | [`4360015`](https://github.com/Persie0/PhotosphereCleanroom/tree/4360015), an app branch commit, with its [reducer document](https://github.com/Persie0/PhotosphereCleanroom/blob/4360015/docs/NATIVE_POINT_ROW_REDUCER.md); merge status is not asserted here. |

## Caller and records

The matcher collects robust inliers in input order as 20-byte records at `0x120cf8–0x120de4`: two binary32 coordinate pairs at `+0` and `+8`, followed by descriptor SSD at `+0x10`. The reducer compares that SSD. This record differs from the later 28-byte optimizer point row, which contains the coordinate pairs, image identifiers, and residual scalar at `+0x18`. The latter is `sqrt(original_inlier_count / point_cap)` in binary32 (`0x120e94–0x120eb0`); it is not the heap score.

At `0x120e24–0x120e84`, the caller compares the inlier count to the configured cap, fetches the source frame camera using collection virtual `+0x28` and frame index, calls camera virtual `+0x30`, doubles each returned float, chooses the lesser and divides by binary32 5. It passes the filtered vector as input and output. Concrete LinearCamera vtable slot `+0x30` resolves to `0x330ebc`, reading current `cx, cy` at camera offsets `+0x1c, +0x20`. For this type cell size is `min(f32(cx + cx), f32(cy + cy)) / f32(5)`. Runtime camera type and current calibration or correction state are not established by the static call site; dimensions alone do not establish the callback values.

## Reducer algorithm

Entry `0x1215b4` rejects null output and negative quota through assertion paths. Zero quota clears output (`0x121754–0x121764`). For input count at most quota, it leaves aliased input unchanged or copies to a distinct output (`0x1215e8–0x12160c`, `0x121768`). For positive quota below input count it builds the buckets before clearing output, so aliasing is safe.

For ordinary finite scores and coordinates, a finite nonzero cell, and quotients representable as signed 32-bit integers, `0x121648–0x12165c` computes each key by binary32 division followed by `fcvtzs` truncation toward zero. `0x121668–0x12169c` orders signed x first, then y. A `BTreeMap<(i32, i32), Vec<Row>>` is a suitable source representation. Insert complete rows in original input order into their bucket heaps using the precise operations below.

```text
if quota == 0: return []
if rows.len <= quota: return rows
for row in input order:
    key = (trunc_f32(row.ax / cell), trunc_f32(row.ay / cell))
    heap_push(buckets[key], row)
out = []
remaining = quota
while buckets.len < remaining:
    for key in ascending order:
        out.push(heap_pop(buckets[key]))
        remaining -= 1
        if buckets[key] empty: erase key
    if buckets.len == 1:
        heap = copy of the remaining bucket heap
        repeat min(remaining, heap.len) times:
            out.push(heap_pop(heap))
        remaining = quota - out.len
        break
heap = empty
for key in ascending order:
    heap_push(heap, buckets[key][0])
repeat remaining times: out.push(heap_pop(heap))
return out
```

The single-bucket branch at `0x121c20–0x121f0c` occurs after a complete round, copies the surviving heap, and consumes up to the remaining quota directly; the control then recomputes the remainder. Its copied heap does not refill the final heap. In this ordinary domain the input count exceeds quota, so it supplies the remainder. The normal rounds and empty-node removal are at `0x121824–0x121bec`; the final heap at `0x121f10–0x121f40` contains exactly one current minimum per surviving bucket, and `0x121ff8–0x1221d8` pops without refilling. The output length is asserted equal to quota at `0x1221d8–0x1221f8`.

## Heap mechanics and ties

Insertion `0x1229fc–0x122ba4` appends the row and bubbles it up only while parent score is greater than its score (`0x122b30–0x122b38`). An equal inserted row stays below its parent.

Removal at `0x1219b4–0x121ac4`, `0x121e1c–0x121ed8` and `0x1220d4–0x1221d0` saves the root, replaces it with the final element, excludes the old final slot, then sifts the replacement down. Choose the smaller child; when child scores are equal choose the left. Promote that child while its score is less than or equal to the moved score, so equal children move upward. Place the moved row in the final hole. This applies to bucket heaps, the single-bucket copy and the final heap. Generic heap tie behavior or sorting by score alone does not specify the same row identity or ordering.

Nonfinite comparisons, zero cell, exceptional division/conversion, allocation failures and invalid quotas are outside the bounded port description. The exact finite tie algorithm is statically inferred but has no retained original reducer fixture. Independent host RANSAC, source row ordering, projection and actual callback state remain separate parity limitations.

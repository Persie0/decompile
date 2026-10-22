# Cropped coverage investigation 186

## Result

The public renderer investigation did **not** reproduce a false 100% coverage report. It did confirm that a cropped panorama can contain many black pixels while retaining nonblack source pixels, but every tested public-pipeline case reported less than 100% coverage. In the simple uniform-source fixture, the reported uncovered count matched the cropped JPEG's black-pixel count exactly. The hypothesized overcount needs valid pixels outside the crop to compensate for holes inside it; the explored automatic seam crops did not produce that condition.

The static root cause remains clear in the pinned renderer: tile finalization accumulates coverage over the full virtual output, then report construction applies `min(covered_pixels, crop_width * crop_height)`. That bounds the count but does not count covered coordinates within the crop. The prior source review correctly described the condition under which this can overreport, but I could not construct that condition through the public automatic-crop pipeline.

## Public-renderer coverage

`engine186/tests/cropped_coverage.rs` uses 320×240 solid RGB sources (`[180, 150, 120]`) with fixed poses. Uniform nonblack inputs make black decoded JPEG pixels a direct indicator of output pixels that received no geometrically valid source. Quality 100 is used, and black is classified conservatively as all channels below 12. The test covers an ordinary crop and a crop crossing the longitude seam, checks crop metadata, and compares reported coverage against the nonblack fraction of the actual cropped JPEG with a 0.002 tolerance.

The focused test passes on the pinned baseline. It is a useful public-path check that the cropped image and report agree for these fixtures, but it is not a RED regression for the suspected false-100 path.

## Search and qualifications

Deterministic exploration on the baseline produced no case where `report.coverage == 1.0` and the cropped JPEG contained black pixels:

- 125 ordinary/pitched scenes at 512-pixel virtual width, including regular azimuth rings, separated horizontal groups, and several different FOVs.
- 44 scenes at 2048-pixel virtual width, including 36 deterministic random layouts, a longitude-seam-centered crop, and extreme polar orientations/FOVs.

The exploratory scenes also used solid nonblack sources. The first five 512-pixel fixtures included ordinary and seam-crossing crop shapes. For example, the three-view nonwrapping case produced a 328×128 crop with 8,600 exact-black pixels and reported 79.5% coverage; the report was not saturated at 100%. The exact-black count and reported uncovered count agreed on the observed simple fixtures.

These results do not establish that the public API can never produce the false-100 condition. They only show that the tested normal and extreme pose layouts did not make final-resolution geometry escape the automatically padded low-resolution crop enough to compensate for its in-crop holes. An explicitly supplied crop isolates the renderer's report contract from this automatic-crop estimate and is better suited to a RED unit-level regression.

## Validation

Ran only the dedicated integration test with Rust 1.99.1 and isolated target directory `engine186/target186-crop`:

```text
cargo +1.99.1 test --test cropped_coverage -- --nocapture
test result: ok. 1 passed
```

No production code was changed in this investigation. The broad sweep was removed from the product tree after collecting these negative results; its fixed public test remains in `engine186/tests/cropped_coverage.rs`.

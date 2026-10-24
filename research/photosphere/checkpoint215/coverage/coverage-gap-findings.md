# Capture coverage follow-up (after 214)

## Source inspected

Fetched current `src/capture_coverage.rs` and `src/targets.rs` at commit `a8293331434263fc12ce80cb34a62ea6bfc28b54` from `Persie0/PhotosphereCleanroom` (GitHub paths do not include the local `engine215/` prefix). The capture module uses a 180×90 2° lat/lon grid, exact per-source pose/FOV footprint checks, area cutoff `>1 sr`, minimum size 4 cells, longitude wrap, plus a special antipodal edge for the polar rows. Each uncovered connected component's area-weighted spherical vector sum is normalized; if `try_normalize(1e-9)` fails, the component is silently dropped. Otherwise it returns the component cell whose center is nearest that mean. It emits at most 24 cells and the candidate ID is `1_000_000 + cell_index`.

## Reproducible omission

A symmetric 4-row equatorial uncovered belt (rows 43–46, all 180 columns) is one wrap-connected component of 720 cells and area `0.87663 sr`, so it passes the existing eligibility guards. Its area-weighted spherical resultant has norm about `5.0e-14`, below `1e-9`; current code therefore returns no repair target. This is a deterministic actionable component omitted solely because its vector centroid is undefined. It can represent a narrow annular coverage gap around a partial scan. A Python probe and computed outputs are in `geometric_probe.txt`.

## Candidate improvement

Choose the cell with maximum distance from covered cells within each eligible uncovered component. The implementation computes this as a multi-source shortest-path field on the existing spherical grid graph. Seed only uncovered cells neighboring covered cells, then propagate through uncovered cells. Horizontal edge costs use latitude-aware great-circle spacing; vertical and existing pole-crossing edges use the 2° latitude step. Equal clearances within `1e-12` radians choose the lowest stable flat cell ID. This always returns an uncovered cell and addresses both a zero-resultant component and a valid centroid that falls in covered space. The cost is one O(grid log grid) transform per suggestion pass and avoids processing covered cells in the heap.

The portable Python reproduction selects flat index 7920 in the equatorial belt with 4° clearance. Its annulus probe selects an interior point at 12° in a 10–14° gap. See `reproduce_coverage_probe.py` and its recorded output in `geometric_probe.txt`.

## Geometry and topology notes

- Dateline crossing is correctly represented by cyclic x-neighbors; the existing regression verifies stable IDs across columns 178,179,0,1.
- The polar special neighbor currently connects each polar-row cell to the opposite longitude cell (`x + WIDTH/2`). This is not a generally sufficient representation of the single shared pole vertex; however, same-row cyclic neighbors already connect a fully uncovered polar row. The extra antipodal edge can connect isolated polar-bin gaps that the regular grid would otherwise separate. Whether point-touching all top-row wedges should define one component is a topology/product choice; add a focused polar-island regression before changing it. Current direction/center calculation is well-defined at cell centers, including at ±89°.
- There is no nearest-pending-target deduplication in this source module; uniqueness is by connected component plus deterministic cell ID. Any persistence/session-level “nearest pending” merge needs a separate source review. Candidate cell IDs are stable only for the fixed 180×90 layout.

## Suggested tests

1. Uncovered rows `43..47` (Rust exclusive range) across every longitude, with every other cell covered: one repair, deterministic across repeated calls, ID inside the belt. This failed under the old vector-mean selector because the mean is degenerate.
2. Preserve the existing enclosed rectangular hole test: chosen cell remains in the component and, under clearance scoring, lies on a maximum-clearance interior plateau.
3. Preserve seam test, verify the output cell remains one of the seam cells.
4. Add polar tests that encode the intended shared-pole connectivity (an isolated uncovered pair on the top row separated in longitude, and one near the antimeridian); don't alter connectivity until the expected topology is agreed from actual product semantics.

## Engine 215 patch

`engine215/src/capture_coverage.rs` now computes a multi-source Dijkstra distance field from all covered cells once per suggestion pass. Graph edges use the existing seam/pole adjacency and their actual great-circle center-to-center lengths; selection takes the maximum distance inside each eligible component, with a 1e-12-radian tie tolerance and lowest flat cell ID tie-break. This is O(grid log grid), avoids a component×covered scan, and removes the centroid-degeneracy drop. The selector also moves annular-gap suggestions away from the covered center and toward the annulus interior. Stable target ID allocation is unchanged.

Added focused Rust regressions for: a symmetric equatorial belt (degenerate mean), an uncovered annulus around a covered center (centroid outside the component), and antipodal polar bins (existing pole connection). The previous enclosed-hole and seam tests remain.

A portable Python reproduction is saved as `reproduce_coverage_probe.py`; its recorded measurements are in `geometric_probe.txt`. Focused Rust tests passed: 7 passed, 0 failed, including the symmetric belt, annulus interior, and polar-bin regressions.

### Performance refinement

The initial O(component×covered) fallback discussion above was superseded by the implemented graph transform. After review, the transform was tightened further: only uncovered boundary cells adjacent to covered cells seed the heap, Dijkstra propagates through uncovered cells only, vertical and pole-crossing costs are the 2° latitude step, and one latitude-aware horizontal edge cost is precomputed for each of the 90 rows. This removes per-cell direction vectors and avoids visiting the covered majority of a normal partial scan. Targeted Rust capture-coverage tests passed after this optimization (7 passed, 0 failed).

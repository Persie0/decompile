# Checkpoint 180 — capture modes, projections, traversal, and coverage gaps

Scope: extend the Photo Sphere work into other LightCycle capture modes without changing `engine/`. This note records what can be supported from the material present in this checkout, and separates native facts from port proposals. It does not claim complete or 1:1 capture-mode parity.

## Evidence available in this checkout

The decompile notes identify six native capture IDs in `research/implementation-map.md:1204–1215`: `0` Photo Sphere, `1` horizontal panorama, `2` vertical panorama, `3` wide angle, `4` fisheye, and `5` calibration. All modes pass through shared reset/setup; that path uses an internal processing width of 1600, with a special boolean for modes 0 and 5. Treat these IDs as JNI/native capture IDs; they are distinct from both the `PhotosphereTargetGenerator` selector (0 full-ring, 1 symmetric half-ring) and generic `InitTargets` config mode at `config+0x14` (`FUN_002159fc`, raw ELF `0x1159fc`; see `implementation-map.md:2117–2123`).

The output-camera mapping is explicit in `implementation-map.md:1698–1718`:

| Native capture ID | Output projection/camera | Recovered shape or parameter |
|---:|---|---|
| 0 Photo Sphere | Equirectangular | cached height = width / 2 |
| 1 Horizontal | Equirectangular | cached height = width / 2 |
| 2 Vertical | Rotated vertical equirectangular | height = 2 × width |
| 3 Wide angle | Linear/perspective | mode/config selects roughly 120° or 160° |
| 4 Fisheye | Fisheye | square, 180° FOV |
| 5 Calibration | Equirectangular | same projection family, distinct capture builder |

The fresh mode-switch probe below closes the JNI ID → builder/config route, but exposes a mismatch with checkpoint 4's count rounding. The checkpoint says horizontal/vertical use `SingleAxisTargetGenerator` and reports `floor(2π / ((1-overlap) * fov_step))`; the restored ELF's ID2 route enters the generic `InitTargets` config mode 1 branch, whose raw instructions use `FCVTPS` for a positive count (round toward +∞). Treat the exact mode-2 native count as the ELF-observed ceil until the older floor claim is reconciled against the actual call path. Both routes use angular step `2π/count`; exact initial angle offset remains open. The generic config mode0 route enters the ring helper, not the mode1 single-axis count branch.

Wide angle has a dedicated generator with a config/session mode; its helper is a fixed 3×3 four-neighbor grid with offsets `[-1,0,+1] * (1-overlap) * HFOV/VFOV`; `desired_fov = configured_fov + 20°`, and `overlap = ((camera_fov*3)-desired_fov)*0.5/camera_fov`, clamped to a minimum of 0.4. It rotates targets by a starting pose only under a mode flag (checkpoint 4). That grid is finite and not toroidally connected. Fisheye uses the symmetric half-ring Photosphere generator selector 1 and overlap triplet `0.40/0.325/0.40`; calibration has a dedicated generator.

### Restored ELF mode-factory probe (checkpoint 180)

The binary is `research/native/liblightcycle.so`, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. At raw ELF `0x10f0fc`, the reset/session manager switches on JNI capture ID, creates a mode-specific target builder, then calls `0x10f310` with mode/config/width/generator. The factory arguments are:

| JNI capture ID | Builder path (raw ELF) | Generic target config | Proven detail |
|---:|---|---|---|
| 0 Photo Sphere | `0x1109d8` | Photosphere path | overlap `.40/.325/.40`; separate from generic config modes |
| 1 Horizontal | `0x110b60` → `0x1135c4` | `+0x14 = 0`, `+0x10 = .65` | enters generic target mode0/ring helper |
| 2 Vertical | `0x110c24` → `0x113624` | `+0x14 = 1`, `+0x10 = .65` | enters generic target mode1/single-axis count branch |
| 3 Wide angle | `0x110ce8` → `0x113688` | wide-specific | configured/session mode passed to dedicated generator |
| 4 Fisheye | `0x110dac` → `0x1136e4` | Photosphere selector 1 | overlap `.40/.325/.40`; constructor mode flag 1 |
| 5 Calibration | `0x110ab4` → `0x113598` | calibration-specific | `.35` stored in calibration config |

The separate output-camera factory at raw `0x1189d8` maps IDs `0/1/5` to ordinary equirectangular; `2` to rotated vertical equirectangular; `3` to linear/perspective, with mode flag selecting `(120°, 682)` or `(160°, 384)`; and `4` to square `(512,512)` fisheye at `180°`. This is output projection construction and does not establish target camera geometry. Java `exm.java:388–434` supplies the same `m8003a()` scalar to resets for IDs 1–5; the UI mapping is in `foc.java:441–501`. `exm.m8003a()` at lines 200–210 chooses configured/device FOV or camera horizontal view angle, clamping values above 75° to 55°; `m8009g()` at line 385 caches `getHorizontalViewAngle()`.

At raw `0x1158fc`, the target base derives two FOV values from the camera model and orders them using `abs(R[1,0]) > abs(R[1,1])`. For an upright pose the first value is the vertical/height-derived FOV. In generic config mode1 (`0x1159fc`, branch beginning `0x115aa4`), the ELF calculates `count_divisor=(1-overlap)*firstFov`, `N=FCVTPS(2π/count_divisor)` (positive round-up), then `angle_step=2π/N`; the loop emits one target at each scalar angle spaced by `angle_step`. This proves an actionable mode-2 count fixture when camera FOV is supplied: for upright first-FOV 55° and overlap .65, `N=ceil(360/(.35*55))=19`, with angular step `360/19=18.947368421°` ideal or `18.947368229°` after the native float32 conversion. The starting scalar is recovered from the input matrix at `+0x14` via `asinf` as detailed below. In generic config mode0, raw `0x1147c4` builds one ring per call. It checks near-pole thresholds against first FOV, computes count from horizontal FOV and overlap, then uses `FCVTPS` for the final positive count. Do not reuse checkpoint 4's floor claim without reconciling its specific binary/function path with these instructions.

The angle origins are also closed for these generic branches. `0x1159fc` reads the pose matrix value at `+0x14`, calls imported `asinf` through PLT `0x3fbc20`, and uses that result as the starting scalar. ID2/config1 emits angles `start + i*angle_step`, `i=0..N−1`. ID1/config0 emits azimuth offsets `i*angle_step` from zero, with start latitude supplied separately to the ring helper; for the ordinary (non-pole) case its loop index starts at zero. These are the generated scalar coordinates, not a claim that all modes share a world-frame convention or graph. The horizontal mode0 helper computes `N = ceil(ceil(2π / (HFOV * (1−overlap))) * cos(latitude))` from explicit `FRINTP` then `FCVTPS` instructions. At an upright input this simplifies to the outer ceiling of the inner ceiling.

`research/photosphere/checkpoint180/capture_modes_arithmetic_probe.py` executes the ELF blocks with Unicorn and prints these float32 results:

| Capture mode | Upright input (overlap .65) | Count | Native float32 angle step |
|---|---|---:|---:|
| 1 Horizontal | HFOV 70°; latitude 0° | 15 | 24.000000668° |
| 1 Horizontal | HFOV 80°; latitude 0° | 13 | 27.692307018° |
| 2 Vertical | first FOV/VFOV 55° | 19 | 18.947368229° |
| 2 Vertical | first FOV/VFOV 60° | 18 | 19.999999418° |

For mode 2 around the ideal 19-target boundary, native float32 radian inputs `0.9448397756`, `0.9448398352`, and `0.9448398948` (about 54.135331456°, 54.135334871°, and 54.135338286°) yielded counts `20,20,19` and steps `18.000000501°, 18.000000501°, 18.947368229°`. This demonstrates the count transition and is useful as a rounding regression fixture; it is not a full generated-quaternion fixture.

## Traversal and capture completion

The generic target manager is a graph, not a nearest-target queue. The recovered Photo Sphere strategy stack is `StartAtIdentity + InitFirst + ActivateAsYouGo`; only the first generated target begins active, capture activates graph neighbors, and undo reverses activation (`implementation-map.md:1878–1918`). The manager computes the nearest target over all target states, reports range when dot > cos(15°), and reports a capture hit only when that nearest target is active and dot > cos(dynamic hit angle) (`implementation-map.md:1920–1963`). Java's completion check is captured count == total count; user stop can finalize a partial result (`implementation-map.md:663–671`).

This constrains future modes: sharing the Photo Sphere manager without mode-specific graph evidence would invent traversal semantics. Current host `engine/src/targets.rs` has a clean-room latitude-ring graph and should be viewed as Photo Sphere policy; its ring grouping and nearest-wrapped-azimuth inter-ring edges are implementation choices, not proof of the horizontal, vertical, wide-angle, fisheye or calibration native graph.

## Coverage and output budget are separate

Native Photo Sphere target generation uses camera-model-derived horizontal/vertical FOV and overlap geometry. It attempts an equator row followed by up to five positive and five negative latitude bands; selector 0 has full rings, selector 1 has symmetric odd-count half rings, and near-pole bands collapse to one target. The production Photo Sphere constructor's overlap fields are `0.40/0.325/0.40`, while selector 0 applies the two truncations separately before cosine multiplication (see `implementation-map.md:1230–1269`, `1322–1358`, and `2117–2123`). These recovered lattice rules are not evidence of a global optimizer that fills every geometric coverage gap.

Two budget notions must not be mixed:

* **Capture-target budget:** no universal target-count cap or gap-repair loop is established by the source notes. Photo Sphere completes by captured/total equality; partial stop is allowed. Whether all target layouts are guaranteed to cover the entire sphere for extreme FOV/aspect ratios remains unproven.
* **Rendered pixel budget:** setters map small/medium/large to 8/26/70 MP; Photo Sphere asks for large. A second cap `min(preset, ((x-30)/6.5)*1,000,000)` exists, but the identity/units of `x` are unresolved (`implementation-map.md:1573–1607`). This governs output sizing, not target traversal or capture completion.

The host's `coverage_photosphere_targets` adds a 7° total FOV inset, forces explicit pole targets, and enforces a 4096-target limit (`engine/src/targets.rs:596+`). Those are host safety/coverage policies, not recovered native behavior. Do not present its closure fixtures as proof that native GCam uses the same gap policy.

## Formula fixtures and open horizontal/vertical distinction

For the checkpoint-4 floor formula at `overlap=.65`, `fov_step=60°` gives 17, `180°` gives 5, and `360°` gives 2. The fresh ELF generic mode1 path gives 18, 5, and 2 respectively by positive ceil. Those fixture inputs make the rounding discrepancy visible at 60°; they are algebraic fixtures, not observed device-camera outputs. For the restored ELF route, vertical mode uses the height-derived first FOV on upright poses; a supplied 55° fixture yields `N=19` and `360°/19=18.947368229°` as native float32. This closes count and scalar target-angle generation for IDs 1 and 2 at the generic helper level. Initial/graph strategy state still requires caller tracing. Native target-count guard behavior is not restated from the old checkpoint until rounding and branch ownership are reconciled.

## New, bounded follow-up probes

The source archive and exact ELF have now been restored into the workspace and hash-verified; checkpoints 4, 46, 50, 171 and 178 were also retrieved from the specified decompile repository at commit `680addbb817508a0a6a4870a7e91df22914fa8af`. The fresh factory and count-block probes closed several earlier unknowns. Remaining bounded probes are:

1. **Rounding contradiction and graph edges:** reconcile checkpoint 4's `floor` formula with raw `0x1159fc` `FCVTPS`, identify the exact older function/caller used by that note, and recover emitted record graph links. Keep the confirmed `ID2 → generic config mode1` chain separate from target selector numbers.
2. **Horizontal ring callers:** trace mode ID1/config mode0's caller to establish whether `0x1147c4` is invoked once or across multiple latitudes, and recover the exact target graph. The helper body proves one ring per call, not total coverage or traversal semantics.
3. **Wide-angle grid:** trace its mode parameter to the 120°/160° output camera choice and establish whether 3×3 connectivity wraps both row and column or only one edge. Add one exact target-coordinate fixture before porting.
4. **Fisheye and calibration:** determine whether fisheye selector 1 is actually wired to capture ID 4 with the noted overlap triple, and identify calibration's target geometry and special reset/finish flags. The existing 180° output model alone does not establish calibration equivalence.
5. **Coverage-gap semantics:** inspect native target generation for cap/termination and evaluate the emitted rays against each mode's input frusta. A meaningful independent fixture should report worst uncovered angular distance over a sphere/grid, with FOV, overlap, target order and mode fixed. This measures the present gap; it should not introduce a “repair” strategy absent native evidence.
6. **Output-size cap input `x`:** follow the caller of `photosphere_parameters.cc`'s second cap until `x` is named and its units are known. Keep this separate from generated target count and source-camera FOV.

## Port decision

There are now two defensible independent port slices: (a) the explicit six-ID projection selection model, with the known wide-angle config branch kept explicit, and (b) generic ID1/ID2 count plus scalar-angle helpers, covered by the float32 fixtures above. Neither requires inventing a coverage-repair policy. A native-faithful port of complete other-mode traversal is still not justified: full graph edges, state strategy wiring, mode-3/4/5 target records, and mode-specific finish policy remain unknown.

Current scope remains bounded at Photo Sphere for engine behavior. Existing tests for Photo Sphere coverage are valuable host guarantees but are not original-native differential fixtures. The arithmetic script `research/photosphere/checkpoint180/capture_modes_arithmetic_probe.py` runs the verified ELF's isolated count blocks in Unicorn; it is not a full JNI/session runtime or physical-camera/native-output differential fixture. The actionable independent port slice is now the six-ID projection dispatch plus mode-1/2 count and scalar-angle helpers with the listed fixtures. Graph traversal, wide/fisheye/calibration target records, and native gap semantics remain unproven.

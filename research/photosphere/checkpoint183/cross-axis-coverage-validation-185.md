# Cross-axis coverage validation for the high-pitch roll exception

## Conclusion

The earlier 624 count at +50° was a **3.5° edge-clearance** failure, not a nominal geometric hole. A 1° full-sphere sample found zero nominal uncovered rays for every tested arrangement, including the frozen landscape plan with all portrait-rolled sources. So the first-source axis switch does not by itself prove a nominal coverage gap for these FOVs and pitches.

An immutable-axis first-photo guard also does not preserve the intended conservative clearance margin by itself. The native gate exempts all rolls when `abs(pitch) > 40°`; with the guard holding the landscape axis, lower-pitch targets can be captured at roll 0 while high-pitch targets are captured at roll 90. For this mixed source set, the sample found 20–42 rays with less than 2.75° clearance and 52–126 rays with less than 3.5° clearance, depending on start pitch. If the product guarantee is “coverage survives any accepted pointing offset,” a per-frame orientation/coverage check or a planner that covers the allowed mixed orientations is needed. If nominal target coverage alone is the requirement, these results do not establish that a per-frame roll gate is necessary.

## Probe results

The table reports uncovered ray centers on the 1° grid (64,800 rays). “0° clearance” is nominal source-frustum coverage. The other columns require each covered ray to be at least that many degrees inside all four frustum edges for at least one source. A 2.75° bound represents the slow-motion end of the native adaptive hit-angle range; 3.5° is its maximum. A ray counted as lacking that clearance could be pushed outside every frustum by independent accepted camera-pointing offsets below the bound, though the grid count does not imply that one fixed offset pattern would create all those holes simultaneously.

| Target plan and source orientation | Start pitch | Targets | Nominal misses | <2.75° clearance | <3.5° clearance |
|---|---:|---:|---:|---:|---:|
| Landscape plan, sources roll 0° (matching baseline) | 0° | 35 | 0 | 0 | 0 |
| Landscape plan, sources roll 0° (matching baseline) | +30° | 33 | 0 | 0 | 0 |
| Landscape plan, sources roll 0° (matching baseline) | +50° | 31 | 0 | 0 | 0 |
| Landscape plan, all sources roll 90° after first-source axis switch | 0° | 35 | 0 | 0 | 0 |
| Landscape plan, all sources roll 90° after first-source axis switch | +30° | 33 | 0 | 426 | 852 |
| Landscape plan, all sources roll 90° after first-source axis switch | +50° | 31 | 0 | 316 | 624 |
| Matching portrait plan, all sources roll 90° | 0° | 34 | 0 | 0 | 0 |
| Matching portrait plan, all sources roll 90° | +30° | 34 | 0 | 0 | 0 |
| Matching portrait plan, all sources roll 90° | +50° | 33 | 0 | 0 | 0 |
| Landscape plan, roll 90° only for target centers `abs(pitch)>40°`, else 0° | 0° | 35 | 0 | 20 | 108 |
| Landscape plan, same mixed rule | +30° | 33 | 0 | 42 | 126 |
| Landscape plan, same mixed rule | +50° | 31 | 0 | 2 | 52 |

The all-roll-90 landscape-plan case models a wrong portrait first-source axis winning the orientation gate: at low pitch, that gate allows the 90° class, and the high-pitch exemption permits it at all remaining targets. The mixed case models the first-photo guard keeping the planned landscape axis, while the native pitch exception still permits 90° roll at high-pitch target centers. Matching portrait/roll-90 results are included to confirm the issue is the plan/source axis pairing, not roll 90 itself.

## Recommendation

Do not describe the former 624 count as nominal uncovered area. The first-photo guard still prevents an early, low-pitch plan/source axis switch. If preserving the 3.5° accepted-offset coverage margin remains a product requirement, extend the check beyond the first photo: require each saved source axis to be compatible with the target plan, or validate/replan coverage against the allowed per-target source rolls. A guard limited to the first source cannot constrain later captures above the native 40° pitch exemption. The current sampled nominal coverage is complete for all tested cases, so a per-frame restriction should be justified by the desired robustness guarantee rather than the nominal samples.

## Method and limits

`cross-axis-coverage-validation-185.py` and its JSON output are archived alongside this report. The script reuses the 0.6 target-lattice formula and spherical-frustum tests from `accepted-pose-coverage-probe.py`; it changes only whether source roll is fixed at 0°, fixed at 90°, or selected per target latitude using the native `abs(pitch)>40°` exemption. It samples 1° latitude/longitude ray centers and tests 0°, 2.75°, and 3.5° signed angular clearance from the four source-frustum edges. This is a bounded geometry check, not a formal continuous cover proof, not an Android test, and not a claim about the uploaded panorama. No app code or test suite was changed or run.

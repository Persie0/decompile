"""Bounded, deterministic coverage probe for the checkpoint186 host policy.

Imports the checkpoint186 target-lattice/traversal and frame helpers, then
samples poses that pass both the native 2.75-degree/roll gate and the host
immutable-plan +/-20-degree nonpolar roll policy. Source-frustum union is
checked at every center of a 1-degree sky raster. This is sampling evidence,
not a continuous-coverage proof.
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "checkpoint186" / "accepted-pose-coverage.py"
spec = importlib.util.spec_from_file_location("checkpoint186_probe", BASE)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

SEED = 1872026
HIT_LIMIT_DEG = 2.75
SAMPLES_PER_CASE = 16
MAX_PROPOSALS_PER_CASE = 512
FOVS = [(60.0, 45.0), (70.0, 55.0), (80.0, 60.0), (90.0, 70.0)]
START_PITCHES = [-70.0, -50.0, -30.0, 0.0, 30.0, 50.0, 70.0]
RAYS, RAY_LAT, RAY_LON = probe.ray_grid(1.0)


def covers_grid(matrices, raw_h, raw_v):
    covered = np.zeros(len(RAYS), dtype=bool)
    tan_h = math.tan(math.radians(raw_h) / 2)
    tan_v = math.tan(math.radians(raw_v) / 2)
    for matrix in matrices:
        for begin in range(0, len(RAYS), 2048):
            rays = RAYS[begin:begin + 2048]
            x, y, z = matrix.T @ rays.T
            covered[begin:begin + len(rays)] |= (
                (z > 0) &
                (np.abs(x / np.maximum(z, 1e-15)) <= tan_h + 1e-12) &
                (np.abs(y / np.maximum(z, 1e-15)) <= tan_v + 1e-12))
    return covered


def pose_proposal(rng, trial, target_id, lat, lon, plan_roll, is_pole):
    mode = trial % 6
    if is_pole:
        # The host exemption is keyed to this explicit pole target ID, so allow
        # arbitrary roll at only these hits. Exercise the full circle evenly.
        roll_delta = (137.0 * trial + 71.0 * target_id) % 360.0 - 180.0
    elif mode == 0:
        roll_delta = 20.0
    elif mode == 1:
        roll_delta = -20.0
    elif mode == 2:
        roll_delta = 20.0 if target_id % 2 else -20.0
    elif mode == 3:
        roll_delta = float(rng.uniform(-8.0, 8.0))
    elif mode == 4:
        roll_delta = float(rng.choice([-8.0, -6.0, -3.0, 0.0, 3.0, 6.0, 8.0]))
    else:
        roll_delta = float(rng.uniform(-8.0, 8.0))

    if mode < 3:
        offset = 0.0
    elif mode == 3:
        offset = 2.74
    elif mode == 4:
        offset = float(rng.choice([0.0, 1.37, 2.74]))
    else:
        offset = float(rng.uniform(0.0, 2.74))
    if not offset:
        return probe.frame(lat, lon, plan_roll + roll_delta)

    # Select the new pointing vector first, then construct a valid camera
    # attitude in the requested world-roll class. A minimum quaternion swing
    # alone can change Euler roll dramatically beside a pole; that would model
    # a particular handheld movement path rather than every allowed pose.
    forward = probe.frame(lat, lon, plan_roll)[:, 2]
    azimuth = float(rng.uniform(0.0, 2 * math.pi))
    tangent = np.array([math.cos(azimuth), math.sin(azimuth), 0.0])
    tangent = probe.normalize(tangent - np.dot(tangent, forward) * forward)
    moved = math.cos(math.radians(offset)) * forward + math.sin(math.radians(offset)) * tangent
    moved = probe.normalize(moved)
    moved_lat = math.asin(float(np.clip(moved[1], -1.0, 1.0)))
    moved_lon = math.atan2(float(moved[0]), float(moved[2]))
    return probe.frame(moved_lat, moved_lon, plan_roll + roll_delta)


def accepted_pose(matrix, target_id, targets, directions, plan_shift_90, is_pole):
    forward = matrix[:, 2]
    target_directions = directions[target_id]
    hit_angle = probe.angular(forward, target_directions)
    nearest = int(np.argmax(directions @ forward))
    pitch, roll, native_status = probe.axes_status(matrix, first_source_shift=plan_shift_90)
    # Mirror CoverageOrientationPolicy's recovered axis classes. The native
    # gate's neutral status is checked separately above.
    adjusted = (roll + (90.0 if plan_shift_90 else 0.0)) % 360.0
    relative = adjusted % 180.0
    relative = min(relative, 180.0 - relative)
    host_allowed = is_pole or relative <= 20.0 + 1e-7
    return (hit_angle < HIT_LIMIT_DEG and nearest == target_id and
            native_status == 0 and host_allowed), hit_angle, pitch, roll, native_status, relative


def run_case(rng, raw_h, raw_v, portrait, start_pitch):
    # Portrait plan swaps world axes for target generation, while source image
    # frusta always retain the raw sensor horizontal/vertical FOV.
    world_h, world_v = (raw_v, raw_h) if portrait else (raw_h, raw_v)
    plan_roll = 90.0 if portrait else 0.0
    plan_shift = portrait
    targets = probe.targets(world_h, world_v, start_pitch)
    directions = probe.target_directions(targets)
    # Catch a layout/frame convention mismatch explicitly: every declared
    # target center must point nearest to itself under native dot-product
    # selection, including rings immediately beside a pole.
    for target_id, direction in enumerate(directions):
        assert int(np.argmax(directions @ direction)) == target_id
    order = probe.traversal(targets)
    pole_ids = {i for i, (lat, _) in enumerate(targets)
                if abs(abs(lat) - math.pi / 2) < 1e-9}
    accepted_sets = 0
    accepted_modes = [0] * 6
    proposals = 0
    rejected_proposals = 0
    minimum_clearance = math.inf
    maximum_offset = 0.0
    worst = None

    while accepted_sets < SAMPLES_PER_CASE and proposals < MAX_PROPOSALS_PER_CASE:
        trial = proposals
        proposals += 1
        poses = [None] * len(targets)
        metadata = [None] * len(targets)
        accepted = True
        for target_id, (lat, lon) in enumerate(targets):
            pose = pose_proposal(rng, trial, target_id, lat, lon,
                                 plan_roll, target_id in pole_ids)
            valid, hit_angle, pitch, roll, native_status, relative = accepted_pose(
                pose, target_id, targets, directions, plan_shift,
                target_id in pole_ids)
            if not valid:
                accepted = False
                break
            poses[target_id] = pose
            metadata[target_id] = {
                "target_id": target_id,
                "hit_angle_deg": hit_angle,
                "pitch_deg": pitch,
                "roll_deg": roll,
                "native_orientation_status": native_status,
                "planned_axis_relative_roll_deg": relative,
                "explicit_pole": target_id in pole_ids,
            }
        if not accepted:
            rejected_proposals += 1
            continue

        # The traversal is the native connected-ring order. Require each shot
        # to hit its own nearest target, which is active in this order.
        assert len(order) == len(targets)
        assert all(accepted_pose(poses[i], i, targets, directions,
                                plan_shift, i in pole_ids)[0] for i in order)
        coverage = covers_grid(poses, raw_h, raw_v)
        uncovered = np.flatnonzero(~coverage)
        accepted_sets += 1
        accepted_modes[trial % 6] += 1
        all_angles = [item["hit_angle_deg"] for item in metadata]
        all_rolls = [item["planned_axis_relative_roll_deg"] for item in metadata
                     if not item["explicit_pole"]]
        maximum_offset = max(maximum_offset, max(all_angles))
        if all_rolls:
            minimum_clearance = min(minimum_clearance,
                                    min(20.0 - value for value in all_rolls))
        if len(uncovered):
            ray_index = int(uncovered[0])
            worst = {
                "status": "counterexample",
                "trial_index": trial,
                "uncovered_grid_rays": int(len(uncovered)),
                "first_uncovered_ray": {
                    "latitude_deg": math.degrees(RAY_LAT[ray_index]),
                    "longitude_deg": math.degrees(RAY_LON[ray_index]),
                },
                "poses": metadata,
            }
            break

    return {
        "raw_fov_deg": [raw_h, raw_v],
        "planned_axis": "portrait" if portrait else "landscape",
        "world_planner_fov_deg": [world_h, world_v],
        "start_pitch_deg": start_pitch,
        "target_count": len(targets),
        "explicit_pole_target_ids": sorted(pole_ids),
        "reachable_capture_order_count": len(order),
        "accepted_pose_sets_tested": accepted_sets,
        "accepted_pose_modes_0_to_5": accepted_modes,
        "proposals_rejected_by_native_or_host_gate": rejected_proposals,
        "maximum_pointing_offset_deg": maximum_offset,
        "minimum_nonpolar_roll_headroom_deg": None if not math.isfinite(minimum_clearance) else minimum_clearance,
        "ray_grid_step_deg": 1.0,
        "uncovered_ray_counts": "all zero" if worst is None else worst["uncovered_grid_rays"],
        "counterexample": worst,
    }


def main():
    rng = np.random.default_rng(SEED)
    cases = []
    for raw_h, raw_v in FOVS:
        for portrait in (False, True):
            for start_pitch in START_PITCHES:
                result = run_case(rng, raw_h, raw_v, portrait, start_pitch)
                cases.append(result)
                print(json.dumps({key: result[key] for key in (
                    "raw_fov_deg", "planned_axis", "start_pitch_deg",
                    "target_count", "accepted_pose_sets_tested",
                    "uncovered_ray_counts")}, sort_keys=True), flush=True)
                if result["counterexample"]:
                    break
            if cases[-1]["counterexample"]:
                break
        if cases[-1]["counterexample"]:
            break

    summary = {
        "status": "counterexample_found" if any(c["counterexample"] for c in cases)
                  else "no_counterexample_in_bounded_sampling",
        "seed": SEED,
        "accepted_pose_sets_per_case_target": SAMPLES_PER_CASE,
        "native_slow_capture_hit_limit_deg_strict": HIT_LIMIT_DEG,
        "configuration_count_tested": len(cases),
        "accepted_pose_sets_tested": sum(c["accepted_pose_sets_tested"] for c in cases),
        "source_raster": "1-degree sky-ray centers",
        "acceptance_model": [
            "native nearest-target identity and strict hit angle < 2.75 degrees",
            "native device orientation status equals zero",
            "host v2 planned-axis roll classes within +/-20 degrees for all nonpolar hits",
            "host roll exemption only for the actually hit explicit +/-90 degree target IDs",
            "connected native target traversal; zero modeled angular speed",
        ],
        "sampled_pose_modes": [
            "all nonpolar sources at +20 degrees roll; zero pointing offset",
            "all nonpolar sources at -20 degrees roll; zero pointing offset",
            "alternating +/-20 degree per-target roll; zero pointing offset",
            "seeded random roll and 2.74 degree offsets",
            "seeded discrete roll and 0/1.37/2.74 degree offsets",
            "seeded random permitted roll and hit offset up to 2.74 degrees",
            "explicit pole IDs additionally rotate through arbitrary roll",
        ],
        "cases": cases,
        "limits": [
            "sampled poses only; not every allowed pose combination",
            "1-degree raster only; not a continuous-sphere proof",
            "nominal pinhole source frusta; no lens distortion, calibration error, or image-content assessment",
            "sampled raw FOVs and start pitches do not cover all supported layouts",
        ],
    }
    output = HERE / "host-policy-coverage.json"
    output.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {output}; status={summary['status']}; "
          f"cases={len(cases)}; accepted_sets={summary['accepted_pose_sets_tested']}", flush=True)


if __name__ == "__main__":
    main()

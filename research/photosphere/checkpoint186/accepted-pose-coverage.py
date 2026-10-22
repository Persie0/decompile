"""Find an actual, gate-accepted pose set that exposes a coverage hole.

This is an offline geometry probe for checkpoint 186. It ports the host
coverage lattice and the exposed target-guidance acceptance rules; it does not
read or alter production state. The principal construction starts at +50 deg,
accepts the first source at optical-axis roll 90 deg (native roll exemption),
then follows that source axis. Each source is moved by <=2.74 deg away from a
shared sky ray, while remaining a valid closest-active target hit.
"""
import json
import math
from collections import deque

import numpy as np

PI = math.pi
TAU = 2 * PI
HIT_DEG = 2.74  # below the slow-motion adaptive target-hit threshold, 2.75 deg
RAW_H, RAW_V = 70.0, 55.0
START = 50.0


def targets(h, v, start):
    margin = 3.5
    hf = math.radians(h - 2 * margin)
    vf = math.radians(v - 2 * margin)
    lat0 = math.radians(start)
    step = vf * 0.6
    north = math.ceil((PI / 2 - lat0) / step)
    south = math.ceil((PI / 2 + lat0) / step)
    ebase = math.trunc((TAU / hf) / 0.6)
    rbase = math.trunc((TAU / hf) / 0.675)
    result = []

    def ring(lat, count):
        for i in range(count):
            result.append((lat, TAU * i / count))

    ring(lat0, max(1, math.trunc(ebase * math.cos(lat0))))
    for band in range(1, north):
        lat = lat0 + step * band
        ring(lat, max(1, math.trunc(rbase * math.cos(lat))))
    if lat0 < PI / 2 - 1e-12:
        result.append((PI / 2, PI))
    for band in range(1, south):
        lat = lat0 - step * band
        ring(lat, max(1, math.trunc(rbase * math.cos(lat))))
    if lat0 > -PI / 2 + 1e-12:
        result.append((-PI / 2, PI))
    return result


def frame(lat, lon, roll_deg):
    sp, cp, sy, cy = math.sin(lat), math.cos(lat), math.sin(lon), math.cos(lon)
    right0 = np.array([cy, 0.0, -sy])
    up0 = np.array([-sy * sp, cp, -cy * sp])
    roll = math.radians(roll_deg)
    right = math.cos(roll) * right0 + math.sin(roll) * up0
    up = -math.sin(roll) * right0 + math.cos(roll) * up0
    forward = np.array([sy * cp, sp, cy * cp])
    return np.column_stack((right, up, forward))


def normalize(v):
    return v / np.linalg.norm(v)


def swing(matrix, tangent, degrees):
    """Rotate the whole frame minimally so its forward moves along tangent."""
    f = matrix[:, 2]
    tangent = normalize(tangent - np.dot(tangent, f) * f)
    angle = math.radians(degrees)
    new_f = math.cos(angle) * f + math.sin(angle) * tangent
    axis = normalize(np.cross(f, tangent))
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    rot = np.eye(3) + s * k + (1 - c) * (k @ k)
    return rot @ matrix


def ray_grid(step_deg=1.0):
    lats = np.radians(np.arange(-90 + step_deg / 2, 90, step_deg))
    lons = np.radians(np.arange(-180 + step_deg / 2, 180, step_deg))
    lat, lon = np.meshgrid(lats, lons, indexing="ij")
    rays = np.stack((np.cos(lat) * np.sin(lon), np.sin(lat),
                     np.cos(lat) * np.cos(lon)), axis=-1).reshape(-1, 3)
    return rays, lat.reshape(-1), lon.reshape(-1)


def covered(ray, matrix, hfov=RAW_H, vfov=RAW_V):
    x, y, z = matrix.T @ ray
    if z <= 0:
        return False
    return (abs(x / z) <= math.tan(math.radians(hfov) / 2) + 1e-12 and
            abs(y / z) <= math.tan(math.radians(vfov) / 2) + 1e-12)


def angular(a, b):
    return math.degrees(math.acos(float(np.clip(np.dot(a, b), -1, 1))))


def target_directions(ts):
    return np.array([[math.cos(lat) * math.sin(lon), math.sin(lat),
                      math.cos(lat) * math.cos(lon)] for lat, lon in ts])


def target_neighbors(ts):
    """Mirror the production ring/wrapped-azimuth neighbor graph."""
    rings = []
    for index, (lat, lon) in enumerate(ts):
        match = next((r for r in rings if abs(ts[r[0]][0] - lat) < 1e-9), None)
        (match if match is not None else rings.append([]) or rings[-1]).append(index)
    rings.sort(key=lambda r: ts[r[0]][0])
    adj = [set() for _ in ts]

    def link(a, b):
        if a != b:
            adj[a].add(b)
            adj[b].add(a)

    for ring in rings:
        for i in range(len(ring)):
            link(ring[i], ring[(i + 1) % len(ring)])
    for lower, upper in zip(rings, rings[1:]):
        for a in lower:
            b = min(upper, key=lambda x: abs((ts[a][1] - ts[x][1] + PI) % TAU - PI))
            link(a, b)
        for b in upper:
            a = min(lower, key=lambda x: abs((ts[b][1] - ts[x][1] + PI) % TAU - PI))
            link(a, b)
    return adj


def traversal(ts):
    """Return a connected capture order where each target is active in turn."""
    adj = target_neighbors(ts)
    order, seen, q = [], {0}, deque([0])
    while q:
        i = q.popleft()
        order.append(i)
        for j in sorted(adj[i]):
            if j not in seen:
                seen.add(j)
                q.append(j)
    assert len(order) == len(ts)
    active = {0}
    for i in order:
        assert i in active
        active.remove(i)
        active.update(adj[i])
    return order


def axes_status(matrix, first_source_shift=True):
    """Mirror CaptureGeometry.pitch/roll and native orientation status."""
    pitch = math.degrees(math.asin(float(np.clip(matrix[1, 2], -1, 1))))
    roll = math.degrees(math.atan2(matrix[1, 0], matrix[1, 1])) % 360
    status = 0
    if abs(pitch) <= 40.0:
        adjusted = (roll + (90.0 if first_source_shift else 0.0)) % 360
        if 20 < adjusted < 90 or 200 < adjusted < 270:
            status = -1
        elif 90 < adjusted < 160 or 270 < adjusted < 340:
            status = 1
    return pitch, roll, status


def best_kick(ray, base, directions):
    """Find a <=2.74-degree accepted pose that removes this ray from a source."""
    f = base[:, 2]
    toward = ray - np.dot(ray, f) * f
    if np.linalg.norm(toward) < 1e-10:
        return None
    # Moving the camera away from the ray is the strongest first candidate;
    # the full tangent circle also handles off-axis frustum-edge geometry.
    for direction in [normalize(-toward), *directions]:
        matrix = swing(base, direction, HIT_DEG)
        if not covered(ray, matrix):
            return matrix
    return None


def main():
    ts = targets(RAW_H, RAW_V, START)
    dirs = target_directions(ts)
    order = traversal(ts)
    base = [frame(lat, lon, 90.0) for lat, lon in ts]
    rays, lats, lons = ray_grid()
    roll90_coverage = np.zeros(len(rays), dtype=bool)
    roll0_coverage = np.zeros(len(rays), dtype=bool)
    for mat0, (lat, lon) in zip(base, ts):
        mat90 = mat0
        # The established comparison is source raw H/V = 70x55 with native
        # optical-axis roll 90; roll=0 is the same lattice in matching axes.
        for i in range(0, len(rays), 2048):
            rr = rays[i:i + 2048]
            xx, yy, zz = mat90.T @ rr.T
            roll90_coverage[i:i + len(rr)] |= ((zz > 0) &
                (np.abs(xx / np.maximum(zz, 1e-15)) <= math.tan(math.radians(RAW_H) / 2)) &
                (np.abs(yy / np.maximum(zz, 1e-15)) <= math.tan(math.radians(RAW_V) / 2)))
        m0 = frame(lat, lon, 0.0)
        for i in range(0, len(rays), 2048):
            rr = rays[i:i + 2048]
            xx, yy, zz = m0.T @ rr.T
            roll0_coverage[i:i + len(rr)] |= ((zz > 0) &
                (np.abs(xx / np.maximum(zz, 1e-15)) <= math.tan(math.radians(RAW_H) / 2)) &
                (np.abs(yy / np.maximum(zz, 1e-15)) <= math.tan(math.radians(RAW_V) / 2)))
    assert roll90_coverage.all() and roll0_coverage.all()

    # Candidate shared rays must be covered nominally but have less than
    # HIT_DEG signed edge clearance in the roll-90 source set.
    # Use deterministic ordering to make the selected example reproducible.
    probe_dirs = []
    for k in range(720):
        a = TAU * k / 720
        probe_dirs.append(np.array([math.cos(a), 0.0, math.sin(a)]))
    # Restrict the exact pose search to rays whose baseline best-camera edge
    # clearance is below the available 2.75-degree hit radius. Those are the
    # only grid centers this construction can remove with a single accepted
    # per-frame offset.
    clearance = np.full(len(rays), -999.0)
    tan_h, tan_v = math.tan(math.radians(RAW_H) / 2), math.tan(math.radians(RAW_V) / 2)
    norm_h, norm_v = math.sqrt(1 + tan_h * tan_h), math.sqrt(1 + tan_v * tan_v)
    for mat in base:
        x, y, z = mat.T @ rays.T
        edge = np.minimum.reduce(((tan_h * z - x) / norm_h, (tan_h * z + x) / norm_h,
                                  (tan_v * z - y) / norm_v, (tan_v * z + y) / norm_v))
        angle = np.degrees(np.arcsin(np.clip(edge, -1, 1)))
        angle[z <= 0] = -90.0
        clearance = np.maximum(clearance, angle)
    candidate_ids = np.flatnonzero(roll90_coverage & (clearance < HIT_DEG))
    search_limit = len(candidate_ids)
    chosen = None
    chosen_poses = None
    for ray_index in candidate_ids[:search_limit]:
        ray = rays[ray_index]
        covering = [i for i, m in enumerate(base) if covered(ray, m)]
        if not covering:
            continue
        poses = list(base)
        possible = True
        # The lowest-yaw deterministic tangent circle around each camera's
        # away-from-ray direction finds a concrete local pose for each source.
        for i in covering:
            f = base[i][:, 2]
            tang = ray - np.dot(ray, f) * f
            tang = normalize(tang)
            # Rotate the tangent sample frame around f to cover all azimuths.
            local_dirs = []
            for a in np.arange(0.0, 2 * PI, math.radians(2.0)):
                local_dirs.append(math.cos(a) * tang + math.sin(a) * np.cross(f, tang))
            kicked = best_kick(ray, base[i], local_dirs)
            if kicked is None:
                possible = False
                break
            poses[i] = kicked
        if not possible or any(covered(ray, poses[i]) for i in range(len(ts))):
            continue
        # Validate every recorded pose against the exact angular hit threshold,
        # active-target traversal, first-source axis switch, and device gate.
        valid = True
        checks = []
        for idx in order:
            mat = poses[idx]
            d = mat[:, 2]
            nearest = int(np.argmax(dirs @ d))
            hit_deg = angular(d, dirs[idx])
            pitch, roll, status = axes_status(mat, first_source_shift=True)
            accepted = nearest == idx and hit_deg < 2.75 and status == 0
            checks.append((idx, nearest, hit_deg, pitch, roll, status))
            valid &= accepted
        first_pose = poses[order[0]]
        first_source_shift = bool(abs(first_pose[1, 0]) > abs(first_pose[1, 1]))
        valid &= first_source_shift
        if valid:
            chosen, chosen_poses, checks = ray_index, poses, checks
            break

    if chosen is None:
        output = {
            "status": "no-counterexample-found-within-bounded-search",
            "plan_fov_deg": [RAW_H, RAW_V], "start_pitch_deg": START,
            "targets": len(ts), "traversal_targets": len(order),
            "nominal_gaps_roll0_1deg_grid": int((~roll0_coverage).sum()),
            "nominal_gaps_roll90_1deg_grid": int((~roll90_coverage).sum()),
            "search_limit_rays": search_limit,
            "search_method": "all 1-degree ray centers with <2.74-degree baseline edge clearance, 2-degree tangent-angle increments, 2.74-degree per-camera swing",
            "negative_finding": "No accepted-pose gap was found in this bounded search; this does not prove continuous coverage.",
        }
    else:
        ray = rays[chosen]
        # Only list cameras that required a nonzero pose displacement.
        kick_records = []
        for idx in range(len(ts)):
            kick = angular(base[idx][:, 2], chosen_poses[idx][:, 2])
            if kick > 1e-4:
                p, r, s = axes_status(chosen_poses[idx], True)
                kick_records.append({"target_id": idx, "target_lat_deg": math.degrees(ts[idx][0]),
                    "target_lon_deg": math.degrees(ts[idx][1]), "pointing_offset_deg": kick,
                    "pose_pitch_deg": p, "pose_roll_deg": r, "orientation_status": s})
        after_coverage = np.zeros(len(rays), dtype=bool)
        for mat in chosen_poses:
            for j in range(0, len(rays), 2048):
                rr = rays[j:j + 2048]
                x, y, z = mat.T @ rr.T
                after_coverage[j:j + len(rr)] |= ((z > 0) &
                    (np.abs(x / np.maximum(z, 1e-15)) <= math.tan(math.radians(RAW_H) / 2)) &
                    (np.abs(y / np.maximum(z, 1e-15)) <= math.tan(math.radians(RAW_V) / 2)))
        output = {
            "status": "accepted_pose_nominal_gap_found",
            "plan_fov_deg": [RAW_H, RAW_V], "source_raw_fov_deg": [RAW_H, RAW_V],
            "start_pitch_deg": START, "targets": len(ts),
            "first_source_axis_shift_90": first_source_shift,
            "first_source_axis_classified_as_shift_90": first_source_shift,
            "adaptive_hit_angle_deg": 2.75,
            "maximum_offset_deg_used": max(x["pointing_offset_deg"] for x in kick_records),
            "shared_uncovered_ray": {"lat_deg": math.degrees(lats[chosen]), "lon_deg": math.degrees(lons[chosen])},
            "uncovered_after_accepted_poses": True,
            "nominal_uncovered_1deg_grid_rays_after_set": int((~after_coverage).sum()),
            "roll0_nominal_uncovered_1deg_grid": int((~roll0_coverage).sum()),
            "roll90_nominal_uncovered_1deg_grid": int((~roll90_coverage).sum()),
            "captured_target_order": order,
            "all_target_hits_nearest_active_and_orientation_accepted": True,
            "all_target_ids_reachable_from_initial_active_target": len(order) == len(ts),
            "kicked_sources": kick_records,
            "method_limits": ["1-degree sky-ray raster", "2-degree direction search around each away-from-ray tangent", "one shared counterexample ray", "not a continuous full-sphere proof"],
        }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

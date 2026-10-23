"""Bounded target/source axis validation for checkpoint 185.

Uses the same lightweight Python reproduction of the native coverage-target
lattice as accepted-pose-coverage-probe.py. No application code is imported or
modified. The 1-degree grid evaluates nominal frustum coverage (0-degree
clearance) and robust coverage after any independent <=3.5-degree pose error
(3.5-degree boundary clearance).
"""
import math
import json
import numpy as np

PI = math.pi
TAU = 2 * PI

def targets(H, V, start):
    margin = 3.5
    h = math.radians(H - 2 * margin)
    v = math.radians(V - 2 * margin)
    lat0 = math.radians(start)
    step = v * 0.6
    n_north = math.ceil((PI / 2 - lat0) / step)
    n_south = math.ceil((PI / 2 + lat0) / step)
    ebase = math.trunc((TAU / h) * (1 / 0.6))
    rbase = math.trunc((TAU / h) * (1 / 0.675))
    count = max(1, math.trunc(ebase * math.cos(lat0)))
    out = []

    def ring(lat, n):
        for i in range(n):
            out.append((lat, TAU * i / n))

    ring(lat0, count)
    for band in range(1, n_north):
        lat = lat0 + step * band
        ring(lat, max(1, math.trunc(rbase * math.cos(lat))))
    if lat0 < PI / 2 - 1e-12:
        out.append((PI / 2, PI))
    for band in range(1, n_south):
        lat = lat0 - step * band
        ring(lat, max(1, math.trunc(rbase * math.cos(lat))))
    if lat0 > -PI / 2 + 1e-12:
        out.append((-PI / 2, PI))
    return out

def sampled_gaps(plan_h, plan_v, source_h, source_v, start, roll_for_lat, clearance, step_deg=1):
    ts = targets(plan_h, plan_v, start)
    lats = np.radians(np.arange(-90 + step_deg / 2, 90, step_deg))
    lons = np.radians(np.arange(-180 + step_deg / 2, 180, step_deg))
    lat, lon = np.meshgrid(lats, lons, indexing="ij")
    rays = np.stack((np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)), axis=-1).reshape(-1, 3)
    tan_h = math.tan(math.radians(source_h) / 2)
    tan_v = math.tan(math.radians(source_v) / 2)
    hnorm, vnorm = math.sqrt(1 + tan_h * tan_h), math.sqrt(1 + tan_v * tan_v)
    margin = math.sin(math.radians(clearance))
    rights, ups, forwards = [], [], []
    for pitch, yaw in ts:
        sr, cr = math.sin(math.radians(roll_for_lat(math.degrees(pitch)))), math.cos(math.radians(roll_for_lat(math.degrees(pitch))))
        sy, cy = math.sin(yaw), math.cos(yaw)
        sp, cp = math.sin(pitch), math.cos(pitch)
        right0, up0 = np.array([cy, 0., -sy]), np.array([-sy * sp, cp, -cy * sp])
        rights.append(cr * right0 + sr * up0)
        ups.append(-sr * right0 + cr * up0)
        forwards.append([sy * cp, sp, cy * cp])
    rights, ups, forwards = np.array(rights), np.array(ups), np.array(forwards)
    uncovered = 0
    for j in range(0, len(rays), 2048):
        ray = rays[j:j + 2048]
        x, y, z = ray @ rights.T, ray @ ups.T, ray @ forwards.T
        covered = ((z > 0)
            & ((tan_h * z - x) / hnorm >= margin)
            & ((tan_h * z + x) / hnorm >= margin)
            & ((tan_v * z - y) / vnorm >= margin)
            & ((tan_v * z + y) / vnorm >= margin))
        uncovered += int((~covered.any(axis=1)).sum())
    return uncovered, len(ts)

def summarize(name, ph, pv, sh, sv, start, roll_for_lat):
    nominal, n = sampled_gaps(ph, pv, sh, sv, start, roll_for_lat, 0.0)
    moderate, _ = sampled_gaps(ph, pv, sh, sv, start, roll_for_lat, 2.75)
    robust, _ = sampled_gaps(ph, pv, sh, sv, start, roll_for_lat, 3.5)
    return {"scenario": name, "plan_fov_deg": [ph, pv], "source_raw_fov_deg": [sh, sv],
        "start_pitch_deg": start, "targets": n, "nominal_uncovered_1deg_grid": nominal,
        "uncovered_with_2_75deg_clearance": moderate,
        "uncovered_with_3_5deg_clearance": robust}

def main():
    rows = []
    # A landscape plan with a portrait-axis first source changes the immutable
    # gate axis; roll=90 is then accepted at low pitch and remains allowed at
    # high pitch, so every saved source may use the portrait-axis frustum.
    for start in (0, 30, 50):
        rows.append(summarize("matching_landscape_plan_sources_roll0",
            70, 55, 70, 55, start, lambda _lat: 0))
        rows.append(summarize("landscape_plan_all_sources_roll90_after_axis_switch",
            70, 55, 70, 55, start, lambda _lat: 90))
        rows.append(summarize("matching_portrait_plan_all_sources_roll90",
            55, 70, 70, 55, start, lambda _lat: 90))
    # With an immutable landscape gate, roll=90 can still pass whenever
    # |device pitch|>40 (native exemption); lower-pitch targets use roll=0.
    for start in (0, 30, 50):
        rows.append(summarize("landscape_plan_roll90_only_above_native_pitch_exemption",
            70, 55, 70, 55, start,
            lambda lat: 90 if abs(lat) > 40 else 0))
    print(json.dumps(rows, indent=2))

if __name__ == "__main__":
    main()

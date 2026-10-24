#!/usr/bin/env python3
"""Reproduce the 180x90 spherical coverage examples using only Python stdlib."""
import heapq
import math

W, H = 180, 90
PI, TAU = math.pi, 2 * math.pi

def direction(i):
    y, x = divmod(i, W)
    lat = PI / 2 - (y + 0.5) * PI / H
    lon = x * TAU / W + PI / W - PI
    return (math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon))

def neighbors(i):
    x, y = i % W, i // W
    return (y * W + (x - 1) % W, y * W + (x + 1) % W,
            *((i - W,) if y > 0 else ()),
            *((i + W,) if y + 1 < H else ()),
            *((y * W + (x + W // 2) % W,) if y in (0, H - 1) else ()))

def edge_cost(a, b, horizontal):
    ya, yb = a // W, b // W
    if ya != yb:
        return PI / H
    dx = abs(a % W - b % W)
    if dx == W // 2 and ya in (0, H - 1):
        return PI / H
    return horizontal[ya]

def coverage_area(cells):
    return sum(math.cos(PI / 2 - (i // W + 0.5) * PI / H) * TAU / W * PI / H
               for i in cells)

def components(covered):
    visited = covered[:]
    found = []
    for seed, hit in enumerate(visited):
        if hit:
            continue
        visited[seed] = True
        component = [seed]
        for i in component:
            for j in neighbors(i):
                if not visited[j]:
                    visited[j] = True
                    component.append(j)
        found.append(component)
    return found

def clearances(covered):
    horizontal = []
    for y in range(H):
        lat = PI / 2 - (y + 0.5) * PI / H
        horizontal.append(math.acos(max(-1, min(1,
            math.sin(lat) ** 2 + math.cos(lat) ** 2 * math.cos(TAU / W)))))
    dist = [math.inf] * len(covered)
    heap = []
    # Match the Rust implementation: seed uncovered frontier cells only.
    for i, hit in enumerate(covered):
        if hit:
            continue
        for j in neighbors(i):
            if covered[j]:
                dist[i] = min(dist[i], edge_cost(i, j, horizontal))
        if math.isfinite(dist[i]):
            heapq.heappush(heap, (dist[i], i))
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j in neighbors(i):
            if covered[j]:
                continue
            candidate = d + edge_cost(i, j, horizontal)
            if candidate < dist[j]:
                dist[j] = candidate
                heapq.heappush(heap, (candidate, j))
    return dist

def select(covered):
    eligible = [c for c in components(covered)
                if len(c) >= 4 and coverage_area(c) <= 1.0]
    dist = clearances(covered)
    results = []
    for c in eligible[:24]:
        best = max(dist[i] for i in c)
        chosen = min(i for i in c if best - dist[i] <= 1e-12)
        results.append((c, chosen, best))
    return results

def mean_norm(cells):
    total = [0.0, 0.0, 0.0]
    for i in cells:
        v = direction(i)
        weight = math.cos(PI / 2 - (i // W + 0.5) * PI / H)
        for k in range(3):
            total[k] += v[k] * weight
    return math.sqrt(sum(x * x for x in total))

# Symmetric 4-row equatorial belt, rows 43..46.
belt = [not (43 <= i // W < 47) for i in range(W * H)]
belt_component, belt_target, belt_clearance = select(belt)[0]
print(f"equatorial belt: cells={len(belt_component)} area_sr={coverage_area(belt_component):.12f}")
print(f"  weighted_resultant_norm={mean_norm(belt_component):.3g} (legacy 1e-9 normalization skipped it)")
print(f"  selected_index={belt_target} row={belt_target // W} x={belt_target % W} clearance_deg={math.degrees(belt_clearance):.12f}")

# Uncovered annulus around a covered center; centroid falls in the covered island.
center = direction(44 * W + 90)
annulus = [True] * (W * H)
for i in range(W * H):
    dot = max(-1, min(1, sum(a * b for a, b in zip(center, direction(i)))))
    if math.radians(10) <= math.acos(dot) < math.radians(14):
        annulus[i] = False
ann_component, ann_target, ann_clearance = select(annulus)[0]
ann_radius = math.degrees(math.acos(max(-1, min(1,
    sum(a * b for a, b in zip(center, direction(ann_target)))))))
print(f"annulus: cells={len(ann_component)} area_sr={coverage_area(ann_component):.12f}")
print(f"  selected_index={ann_target} radius_deg={ann_radius:.12f} clearance_deg={math.degrees(ann_clearance):.12f}")

# Four bins around antipodal positions on the north polar row are one component.
polar = [True] * (W * H)
for x in (0, 1, W // 2, W // 2 + 1):
    polar[x] = False
polar_result = select(polar)
print(f"polar opposite bins: eligible_components={len(polar_result)} selected_index={polar_result[0][1]}")

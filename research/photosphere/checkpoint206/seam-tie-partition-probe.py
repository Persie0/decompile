#!/usr/bin/env python3
"""Minimal integer residual-graph model for checkpoint206 seam ownership.

This is a focused probe of the already recovered native label rule, not an
emulator of IBFS or of image-cost generation.  Capacities are positive integer
micro-costs, as in the native graph wrapper.
"""
from collections import deque


def add_directed(g, u, v, cap):
    # [to, residual_capacity, reverse_arc_index]
    ui, vi = len(g[u]), len(g[v])
    g[u].append([v, cap, vi])
    g[v].append([u, 0, ui])


def add_undirected(g, u, v, cap):
    add_directed(g, u, v, cap)
    add_directed(g, v, u, cap)


def max_flow(g, source, sink):
    total = 0
    while True:
        parent = [None] * len(g)
        parent[source] = (-1, -1)
        q = deque([source])
        while q and parent[sink] is None:
            u = q.popleft()
            for i, edge in enumerate(g[u]):
                v, cap, _ = edge
                if cap > 0 and parent[v] is None:
                    parent[v] = (u, i)
                    q.append(v)
        if parent[sink] is None:
            return total
        pushed = 1 << 60
        v = sink
        while v != source:
            u, i = parent[v]
            pushed = min(pushed, g[u][i][1])
            v = u
        v = sink
        while v != source:
            u, i = parent[v]
            rev = g[u][i][2]
            g[u][i][1] -= pushed
            g[v][rev][1] += pushed
            v = u
        total += pushed


def source_reachable(g, start):
    seen = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v, cap, _ in g[u]:
            if cap > 0 and v not in seen:
                seen.add(v)
                q.append(v)
    return seen


def can_reach_sink(g, sink):
    # Reverse BFS: from v, each stored reverse arc tells whether predecessor
    # `to` has positive residual capacity on its edge into v.
    seen = {sink}
    q = deque([sink])
    while q:
        v = q.popleft()
        for to, _cap_v_to_to, reverse_index in g[v]:
            if g[to][reverse_index][1] > 0 and to not in seen:
                seen.add(to)
                q.append(to)
    return seen


def run_case(name, terminal=None):
    # One or more native overlap nodes, source terminal n, sink terminal n+1.
    node_count = 2 if terminal is None else 1
    source, sink = node_count, node_count + 1
    g = [[] for _ in range(node_count + 2)]
    if terminal is None:
        # The native pairwise kernel may contribute its positive 0.01 floor;
        # this connects identical overlap pixels without selecting either side.
        add_undirected(g, 0, 1, 10_000)
    elif terminal == "old":
        add_directed(g, source, 0, 10_000_000_000_000)
    elif terminal == "new":
        add_directed(g, 0, sink, 10_000_000_000_000)
    max_flow(g, source, sink)
    src = source_reachable(g, source)
    to_sink = can_reach_sink(g, sink)
    # Current seam.rs decision and proposed native finalizer decision.
    current_choose_new = any(i not in src for i in range(node_count))
    proposed_choose_new = any(i in to_sink for i in range(node_count))
    expected = terminal == "new"
    assert proposed_choose_new == expected, (name, proposed_choose_new, expected)
    return {
        "case": name,
        "source_reachable": [i in src for i in range(node_count)],
        "can_reach_sink": [i in to_sink for i in range(node_count)],
        "current_choose_new": current_choose_new,
        "proposed_choose_new": proposed_choose_new,
        "expected_choose_new": expected,
        "current_mismatch": current_choose_new != expected,
    }


if __name__ == "__main__":
    rows = [
        run_case("identical_full_overlap_no_terminals"),
        run_case("old_only_boundary_terminal", "old"),
        run_case("new_only_boundary_terminal", "new"),
    ]
    for row in rows:
        print(row)

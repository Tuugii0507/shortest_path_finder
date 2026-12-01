"""A* search — Dijkstra guided by a heuristic.

A* keeps a priority on  f(n) = g(n) + h(n)  where
    g(n) = cost from the start to n   (exactly like Dijkstra)
    h(n) = estimated remaining cost from n to the goal

We use the Haversine (straight-line) distance to the goal as h. A road path is
always at least as long as the straight line, so h never overestimates — making
it **admissible** (and consistent). That is what guarantees A* still returns the
shortest path while usually visiting far fewer nodes than Dijkstra.

Complexity: O(E log V) in the worst case, often far less than Dijkstra.
"""

import heapq

from .geo import haversine_meters
from ._util import INF, make_result


def astar(graph, start, goal, speed_mps=13.9):
    g_lat, g_lon = graph.node_coords(goal)

    g = {n: INF for n in graph.nodes}      # cost from start
    f = {}                                  # g + h, the priority
    prev = {n: None for n in graph.nodes}

    g[start] = 0.0
    f[start] = haversine_meters(*graph.node_coords(start), g_lat, g_lon)

    visited = set()
    trace = []
    pq = [(f[start], start)]                # (f = g + h, node)

    while pq:
        _f, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        trace.append(u)
        if u == goal:
            break

        for v, w in graph.neighbors(u):
            tentative = g[u] + w
            if tentative < g[v]:
                prev[v] = u
                g[v] = tentative
                h = haversine_meters(*graph.node_coords(v), g_lat, g_lon)
                f[v] = tentative + h
                heapq.heappush(pq, (f[v], v))

    expanded = len(trace)
    return make_result(graph, start, goal, g, prev, trace, expanded, "astar", speed_mps)

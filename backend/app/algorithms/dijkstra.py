"""Dijkstra's single-source shortest path.

We run Dijkstra with a **binary min-heap** (a priority queue). Each node is
popped exactly once with its final distance, and then we *relax* every edge of
that node. Because all edge weights (road lengths) are positive, the first time
the goal is popped we already know its shortest distance and can stop early.

Complexity: O((V + E) log V) with a binary heap.
"""

import heapq

from ._util import INF, make_result


def dijkstra(graph, start, goal, speed_mps=13.9):
    dist = {n: INF for n in graph.nodes}
    prev = {n: None for n in graph.nodes}
    dist[start] = 0.0

    visited = set()
    trace = []              # nodes finalized, in order (for animation / study)
    pq = [(0.0, start)]     # (best distance so far, node)

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue        # stale heap entry, already finalized
        visited.add(u)
        trace.append(u)
        if u == goal:
            break           # shortest distance to goal is final now

        for v, w in graph.neighbors(u):
            nd = d + w      # candidate distance to v, going through u
            if nd < dist[v]:  # relaxation
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    expanded = len(trace)
    return make_result(graph, start, goal, dist, prev, trace, expanded, "dijkstra", speed_mps)

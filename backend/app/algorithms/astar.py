import heapq

from .geo import haversine_meters
from ._util import INF, make_result


def astar(graph, start, goal, speed_mps=13.9):
    g_lat, g_lon = graph.node_coords(goal)

    g = {n: INF for n in graph.nodes}     
    f = {}                                
    prev = {n: None for n in graph.nodes}

    g[start] = 0.0
    f[start] = haversine_meters(*graph.node_coords(start), g_lat, g_lon)

    visited = set()
    trace = []
    pq = [(f[start], start)]         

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

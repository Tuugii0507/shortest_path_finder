import heapq

from ._util import INF, make_result


def dijkstra(graph, start, goal, speed_mps=13.9):
    dist = {n: INF for n in graph.nodes}
    prev = {n: None for n in graph.nodes}
    dist[start] = 0.0

    visited = set()
    trace = []            
    pq = [(0.0, start)]   

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue      
        visited.add(u)
        trace.append(u)
        if u == goal:
            break         

        for v, w in graph.neighbors(u):
            nd = d + w    
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    expanded = len(trace)
    return make_result(graph, start, goal, dist, prev, trace, expanded, "dijkstra", speed_mps)

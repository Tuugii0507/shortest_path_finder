"""Shared helpers for the search algorithms (kept tiny and side-effect free)."""

from .result import RouteResult

INF = float("inf")


def reconstruct(prev, start, goal):
    """Walk the parent pointers back from goal to start, then reverse.

    Returns the list of node ids [start, ..., goal].
    """
    path = [goal]
    cur = goal
    while prev.get(cur) is not None:
        cur = prev[cur]
        path.append(cur)
    path.reverse()
    return path


def make_result(graph, start, goal, dist, prev, trace, expanded, algorithm, speed_mps):
    """Turn the raw search state (distances, parents, trace) into a RouteResult."""
    found = dist.get(goal, INF) < INF
    if found:
        path = reconstruct(prev, start, goal)
        coords = [list(graph.node_coords(n)) for n in path]
        total = dist[goal]
    else:
        path, coords, total = [], [], 0.0

    duration = (total / speed_mps) if total > 0 else 0.0
    return RouteResult(
        algorithm=algorithm,
        found=found,
        path=path,
        coords=coords,
        total_meters=total,
        duration_seconds=duration,
        expanded=expanded,
        trace=trace,
    )

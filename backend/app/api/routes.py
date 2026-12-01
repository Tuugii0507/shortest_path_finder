"""HTTP routes for the routing service.

Flow for a route request:
    1. parse the start/end points ("lat,lon")
    2. snap each point to the nearest road node (the user's GPS position is
       usually not exactly on a road)
    3. run the requested algorithm (Dijkstra or A*)
    4. return the path as a list of [lat, lon] coordinates plus stats
"""

import json

from fastapi import APIRouter, HTTPException, Query

from ..algorithms import astar, dijkstra
from ..algorithms.geo import haversine_meters
from ..algorithms.graph import RoadGraph
from ..config import settings
from . import geocode

router = APIRouter()

_cached_graph = None


def get_graph() -> RoadGraph:
    """Lazily load and cache the road graph (sample by default, real if configured)."""
    global _cached_graph
    if _cached_graph is None:
        if settings.graph_file:
            _cached_graph = _load_real_graph(settings.graph_file)
        else:
            from ..data import build_sample_graph
            _cached_graph = build_sample_graph()
    return _cached_graph


def _load_real_graph(path: str) -> RoadGraph:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    g = RoadGraph.from_dict(data)
    print(f"Loaded graph from {path}: {len(g.nodes)} nodes, "
          f"{sum(len(a) for a in g.adj.values()) // 2} roads")
    return g


def nearest_node(graph: RoadGraph, lat, lon):
    """Return (node_id, distance_m) of the closest road node to (lat, lon).

    Brute force over all nodes — fine for city-sized graphs. For a national
    graph you would add a spatial index (e.g. an R-tree / grid).
    """
    best, best_d = None, None
    for nid, (nlat, nlon) in graph.nodes.items():
        d = haversine_meters(lat, lon, nlat, nlon)
        if best_d is None or d < best_d:
            best, best_d = nid, d
    return best, (best_d or 0.0)


def _parse_point(s: str):
    parts = s.split(",")
    if len(parts) != 2:
        raise ValueError("point must be 'lat,lon'")
    try:
        lat, lon = float(parts[0]), float(parts[1])
    except ValueError:
        raise ValueError("point must be numeric 'lat,lon'")
    return lat, lon


@router.get("/route")
def route(
    frm: str = Query(..., alias="from"),
    to: str = Query(...),
    algorithm: str = "dijkstra",
    speed_mps: float = None,
):
    """Shortest path between two 'lat,lon' points using the chosen algorithm."""
    try:
        start_lat, start_lon = _parse_point(frm)
        end_lat, end_lon = _parse_point(to)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    speed = speed_mps or settings.speed_mps
    graph = get_graph()

    s_node, s_dist = nearest_node(graph, start_lat, start_lon)
    t_node, t_dist = nearest_node(graph, end_lat, end_lon)
    if s_node is None or t_node is None:
        raise HTTPException(status_code=404, detail="No road node near the given points.")

    algo = (algorithm or "dijkstra").lower()
    if algo == "astar":
        res = astar(graph, s_node, t_node, speed_mps=speed)
    else:
        res = dijkstra(graph, s_node, t_node, speed_mps=speed)

    return res.to_dict(
        from_node=s_node, to_node=t_node,
        from_snap_m=s_dist, to_snap_m=t_dist,
    )


@router.get("/geocode")
def geocode_route(q: str = Query(...)):
    """Turn a place name into coordinates (forward geocode via Nominatim)."""
    result = geocode.forward(q)
    if result is None:
        raise HTTPException(status_code=404, detail=f"No place found for: {q}")
    return result


@router.get("/reverse")
def reverse_route(lat: float, lon: float):
    """Turn coordinates into a place name (reverse geocode via Nominatim)."""
    return geocode.reverse(lat, lon)

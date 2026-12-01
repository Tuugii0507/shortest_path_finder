"""Unit tests for the routing algorithms.

Run from the backend/ directory:

    python -m pytest            # or:  pytest -v
    pytest tests/test_algorithms.py -v

These exercise the *pure* algorithm layer — no HTTP, no FastAPI — which is the
part the Algorithms & Lab course grades on.
"""

from app.algorithms import astar, dijkstra, haversine_meters, RoadGraph


# ---------------------------------------------------------------------------
# Test graphs
# ---------------------------------------------------------------------------

def build_tiny():
    """A tiny abstract graph with one unambiguous shortest path.

            A --4-- B --4-- D
            |             ^
            1             1
            +-- C --------+           A --10-- D

    A -> D:  A-C-D = 1 + 1 = 2   (shortest)
             A-B-D = 4 + 4 = 8
             A-D   = 10
    Dijkstra never reads coordinates, so the coords below are just placeholders.
    """
    g = RoadGraph()
    g.add_node("A", 0.0, 0.0)
    g.add_node("B", 0.0, 1.0)
    g.add_node("C", 0.0, 0.5)
    g.add_node("D", 0.0, 2.0)
    g.add_edge("A", "B", 4.0)
    g.add_edge("A", "C", 1.0)
    g.add_edge("B", "D", 4.0)
    g.add_edge("C", "D", 1.0)
    g.add_edge("A", "D", 10.0)
    return g


def build_geo():
    """A small *geographic* graph with a unique shortest path.

    Real lat/lon coords mean A*'s Haversine heuristic is a true lower bound (a
    road path is always at least as long as the straight line), so A* and
    Dijkstra must both return the identical optimal route. Node E sits far to the
    east, which makes the straight A-B-C-D run the only short one.
    """
    g = RoadGraph()
    base_lat, base_lon = 47.9097, 106.9107
    g.add_node("A", base_lat, base_lon)
    g.add_node("B", base_lat, base_lon + 0.001)
    g.add_node("C", base_lat, base_lon + 0.002)
    g.add_node("D", base_lat, base_lon + 0.003)
    g.add_node("E", base_lat + 0.5, base_lon + 0.001)   # far to the east
    g.add_road("A", "B")
    g.add_road("B", "C")
    g.add_road("C", "D")
    g.add_road("B", "E")
    g.add_road("C", "E")
    return g


# ---------------------------------------------------------------------------
# Dijkstra
# ---------------------------------------------------------------------------

def test_dijkstra_finds_shortest_path():
    res = dijkstra(build_tiny(), "A", "D")
    assert res.found
    assert res.path == ["A", "C", "D"]
    assert res.total_meters == 2.0
    assert res.algorithm == "dijkstra"
    # path/coords stay in sync and span source -> goal
    assert res.path[0] == "A" and res.path[-1] == "D"
    assert len(res.coords) == len(res.path)
    assert res.trace[0] == "A"          # the search always starts at the source
    assert "D" in res.trace             # ...and ends by finalising the goal


def test_dijkstra_no_path():
    g = build_tiny()
    g.add_node("X", 0.0, 0.0)          # isolated -> unreachable
    res = dijkstra(g, "A", "X")
    assert not res.found
    assert res.path == []
    assert res.coords == []
    assert res.total_meters == 0.0


# ---------------------------------------------------------------------------
# A*
# ---------------------------------------------------------------------------

def test_astar_finds_shortest_path():
    res = astar(build_geo(), "A", "D")
    assert res.found
    assert res.path == ["A", "B", "C", "D"]
    assert res.algorithm == "astar"


def test_astar_and_dijkstra_agree():
    g = build_geo()
    d = dijkstra(g, "A", "D")
    a = astar(g, "A", "D")
    # both are optimal on the same graph with an admissible heuristic
    assert d.found and a.found
    assert a.path == d.path
    assert a.total_meters == d.total_meters
    # the whole point of A*: it never expands more nodes than Dijkstra
    assert a.expanded <= d.expanded


def test_astar_no_path():
    g = build_geo()
    g.add_node("X", 0.0, 0.0)          # isolated
    res = astar(g, "A", "X")
    assert not res.found
    assert res.path == []


# ---------------------------------------------------------------------------
# Geometry + result shape
# ---------------------------------------------------------------------------

def test_haversine_known_distance():
    # one degree of latitude is ~111.2 km
    d = haversine_meters(0.0, 0.0, 1.0, 0.0)
    assert 111_000 < d < 111_500
    # a point is distance 0 from itself
    assert haversine_meters(47.9, 106.9, 47.9, 106.9) == 0.0


def test_result_to_dict_shape():
    res = dijkstra(build_tiny(), "A", "D").to_dict(from_node="A", to_node="D")
    for key in ("algorithm", "found", "distance_m", "duration_s",
                "nodes_expanded", "segments", "path", "coords", "trace",
                "from", "to"):
        assert key in res
    assert res["segments"] == len(res["path"]) - 1
    assert res["from"] == {"node": "A", "snap_m": 0.0}

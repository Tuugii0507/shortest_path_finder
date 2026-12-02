from app.algorithms import astar, dijkstra, haversine_meters, RoadGraph

def build_tiny():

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


def test_dijkstra_finds_shortest_path():
    res = dijkstra(build_tiny(), "A", "D")
    assert res.found
    assert res.path == ["A", "C", "D"]
    assert res.total_meters == 2.0
    assert res.algorithm == "dijkstra"
    assert res.path[0] == "A" and res.path[-1] == "D"
    assert len(res.coords) == len(res.path)
    assert res.trace[0] == "A"          
    assert "D" in res.trace             


def test_dijkstra_no_path():
    g = build_tiny()
    g.add_node("X", 0.0, 0.0)      
    res = dijkstra(g, "A", "X")
    assert not res.found
    assert res.path == []
    assert res.coords == []
    assert res.total_meters == 0.0


def test_astar_finds_shortest_path():
    res = astar(build_geo(), "A", "D")
    assert res.found
    assert res.path == ["A", "B", "C", "D"]
    assert res.algorithm == "astar"


def test_astar_and_dijkstra_agree():
    g = build_geo()
    d = dijkstra(g, "A", "D")
    a = astar(g, "A", "D")
    assert d.found and a.found
    assert a.path == d.path
    assert a.total_meters == d.total_meters
    assert a.expanded <= d.expanded


def test_astar_no_path():
    g = build_geo()
    g.add_node("X", 0.0, 0.0)         
    res = astar(g, "A", "X")
    assert not res.found
    assert res.path == []


def test_haversine_known_distance():
    d = haversine_meters(0.0, 0.0, 1.0, 0.0)
    assert 111_000 < d < 111_500
    assert haversine_meters(47.9, 106.9, 47.9, 106.9) == 0.0


def test_result_to_dict_shape():
    res = dijkstra(build_tiny(), "A", "D").to_dict(from_node="A", to_node="D")
    for key in ("algorithm", "found", "distance_m", "duration_s",
                "nodes_expanded", "segments", "path", "coords", "trace",
                "from", "to"):
        assert key in res
    assert res["segments"] == len(res["path"]) - 1
    assert res["from"] == {"node": "A", "snap_m": 0.0}

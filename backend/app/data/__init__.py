"""Built-in sample road graph so the backend runs with no external data.

This is a small 3x3 grid of "streets" centred on Ulaanbaatar, plus one
diagonal "cut" so the shortest path is not always the obvious one. Use it to
develop and demo the algorithm; for real streets, run scripts/build_graph.py to
download a city from OpenStreetMap and point the backend at it with
GRAPH_FILE=data/graph.json.
"""

from ..algorithms.graph import RoadGraph


def build_sample_graph() -> RoadGraph:
    g = RoadGraph()
    lat0, lon0 = 47.9097, 106.9107   # Ulaanbaatar
    step = 0.0030                    # ~0.33 km between grid points

    pts = {}
    for r in range(3):
        for c in range(3):
            nid = f"{r}{c}"
            lat = lat0 + r * step
            lon = lon0 + c * step
            g.add_node(nid, lat, lon)
            pts[(r, c)] = nid

    def link(a, b):
        na = pts[a]
        nb = pts[b]
        g.add_road(na, nb)

    # horizontal + vertical grid roads
    for r in range(3):
        for c in range(2):
            link((r, c), (r, c + 1))
    for r in range(2):
        for c in range(3):
            link((r, c), (r + 1, c))

    # a diagonal "cut" that can make a shorter path
    link((0, 0), (1, 1))
    link((1, 1), (2, 2))

    return g

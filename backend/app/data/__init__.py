from ..algorithms.graph import RoadGraph


def build_sample_graph() -> RoadGraph:
    g = RoadGraph()
    lat0, lon0 = 47.9097, 106.9107   
    step = 0.0030                   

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

    for r in range(3):
        for c in range(2):
            link((r, c), (r, c + 1))
    for r in range(2):
        for c in range(3):
            link((r, c), (r + 1, c))

    link((0, 0), (1, 1))
    link((1, 1), (2, 2))

    return g

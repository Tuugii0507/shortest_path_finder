"""Road-network graph model.

A road network is modelled as an *undirected, weighted* graph:

    nodes -> intersections, each with a string id and a (lat, lon)
    edges -> road segments between two nodes, each with a length in metres

Internally we store an **adjacency list**, so looking up a node's neighbours is
O(degree). Each undirected road is stored once but expanded into two directed
arcs (u->v and v->u) when added, because the street network is bidirectional.
That is the standard way to run Dijkstra / A* on a two-way network.
"""

from .geo import haversine_meters  # noqa: F401  (re-exported for convenience)


class RoadGraph:
    def __init__(self):
        self.nodes = {}  # id -> (lat, lon)
        self.adj = {}    # id -> list of [neighbour_id, weight_meters]

    # ---- construction ----------------------------------------------------
    def add_node(self, node_id, lat, lon):
        self.nodes[node_id] = (float(lat), float(lon))
        self.adj.setdefault(node_id, [])
        return self

    def add_edge(self, u, v, weight_meters):
        """Add one undirected road between u and v.

        Stored as two arcs (u->v and v->u) since the network is bidirectional.
        If you already have the two endpoints' coordinates you can let this
        compute the Haversine length for you via add_road().
        """
        w = float(weight_meters)
        self.adj.setdefault(u, []).append([v, w])
        self.adj.setdefault(v, []).append([u, w])
        return self

    def add_road(self, u, v):
        """Add an undirected road and compute its length (metres) from coords."""
        u_lat, u_lon = self.node_coords(u)
        v_lat, v_lon = self.node_coords(v)
        return self.add_edge(u, v, haversine_meters(u_lat, u_lon, v_lat, v_lon))

    # ---- queries ---------------------------------------------------------
    def neighbors(self, node_id):
        return self.adj.get(node_id, [])

    def node_coords(self, node_id):
        return self.nodes[node_id]

    def has_node(self, node_id):
        return node_id in self.nodes

    # ---- serialization ---------------------------------------------------
    @classmethod
    def from_dict(cls, data):
        """Build a graph from a plain dict (e.g. loaded from JSON).

        nodes: { id: [lat, lon] }
        edges: [ [u, v, weight_meters], ... ]   (each undirected road once)
        """
        g = cls()
        for nid, coords in data.get("nodes", {}).items():
            g.add_node(nid, coords[0], coords[1])
        for edge in data.get("edges", []):
            u, v, w = edge[0], edge[1], edge[2]
            g.add_edge(u, v, w)
        return g

    def to_dict(self):
        edges = set()
        for u, arcs in self.adj.items():
            for v, w in arcs:
                # keep a single representative per undirected road
                edges.add((min(u, v), max(u, v), round(w, 3)))
        return {
            "nodes": self.nodes,
            "edges": [list(e) for e in sorted(edges)],
        }

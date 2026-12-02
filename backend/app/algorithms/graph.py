from .geo import haversine_meters  


class RoadGraph:
    def __init__(self):
        self.nodes = {}  
        self.adj = {}    

    def add_node(self, node_id, lat, lon):
        self.nodes[node_id] = (float(lat), float(lon))
        self.adj.setdefault(node_id, [])
        return self

    def add_edge(self, u, v, weight_meters):
        w = float(weight_meters)
        self.adj.setdefault(u, []).append([v, w])
        self.adj.setdefault(v, []).append([u, w])
        return self

    def add_road(self, u, v):
        u_lat, u_lon = self.node_coords(u)
        v_lat, v_lon = self.node_coords(v)
        return self.add_edge(u, v, haversine_meters(u_lat, u_lon, v_lat, v_lon))

    
    def neighbors(self, node_id):
        return self.adj.get(node_id, [])

    def node_coords(self, node_id):
        return self.nodes[node_id]

    def has_node(self, node_id):
        return node_id in self.nodes

    
    @classmethod
    def from_dict(cls, data):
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
                edges.add((min(u, v), max(u, v), round(w, 3)))
        return {
            "nodes": self.nodes,
            "edges": [list(e) for e in sorted(edges)],
        }

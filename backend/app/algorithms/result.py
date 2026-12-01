"""Result object returned by the routing algorithms.

It is intentionally independent of FastAPI / Pydantic so the algorithm code
stays pure and trivially testable — this is the part the Algorithms & Lab
course grades on.
"""

from dataclasses import dataclass, field


@dataclass
class RouteResult:
    algorithm: str                       # "dijkstra" or "astar"
    found: bool                          # whether a path exists
    path: list = field(default_factory=list)        # node ids, start -> goal
    coords: list = field(default_factory=list)       # [lat, lon] per node in path
    total_meters: float = 0.0
    duration_seconds: float = 0.0
    expanded: int = 0                   # how many nodes the search "popped"
    trace: list = field(default_factory=list)        # nodes finalized, in order

    def to_dict(self, from_node=None, to_node=None, from_snap_m=0.0, to_snap_m=0.0):
        """Serialise to the JSON shape the API returns to the frontend."""
        return {
            "algorithm": self.algorithm,
            "found": self.found,
            "distance_m": round(self.total_meters, 1),
            "duration_s": round(self.duration_seconds, 1),
            "nodes_expanded": self.expanded,
            "segments": max(0, len(self.path) - 1),
            "path": self.path,
            "coords": self.coords,
            "trace": self.trace,
            "from": {"node": from_node, "snap_m": round(from_snap_m, 1)},
            "to": {"node": to_node, "snap_m": round(to_snap_m, 1)},
        }

from dataclasses import dataclass, field


@dataclass
class RouteResult:
    algorithm: str                       
    found: bool                          
    path: list = field(default_factory=list)
    coords: list = field(default_factory=list) 
    total_meters: float = 0.0
    duration_seconds: float = 0.0
    expanded: int = 0                   
    trace: list = field(default_factory=list)        

    def to_dict(self, from_node=None, to_node=None, from_snap_m=0.0, to_snap_m=0.0):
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

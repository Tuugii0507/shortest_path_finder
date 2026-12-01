"""Geometric helpers used by the routing algorithms.

The road graph lives in latitude/longitude space. To turn the length of a road
segment between two nodes into real-world metres we use the Haversine formula,
which gives the great-circle distance between two points on a sphere.

The same formula is reused as the A* heuristic (h). A real road path between two
points is always *at least* as long as the straight line between them, so the
Haversine distance is a lower bound on the remaining cost. That makes the
heuristic **admissible** (and consistent), which is what guarantees A* still
returns the shortest path.
"""

from math import sin, cos, sqrt, asin, radians

# Mean radius of the Earth in metres (≈ 6371 km).
EARTH_RADIUS_M = 6_371_000.0


def haversine_meters(lat1, lon1, lat2, lon2):
    """Great-circle distance in metres between two (lat, lon) points.

    Inputs are decimal degrees; they are converted to radians inside.
    """
    phi1 = radians(lat1)
    phi2 = radians(lat2)
    d_phi = radians(lat2 - lat1)
    d_lambda = radians(lon2 - lon1)

    # Haversine formula.
    a = (
        sin(d_phi / 2.0) ** 2
        + cos(phi1) * cos(phi2) * sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * asin(min(1.0, sqrt(a)))  # clamp guards against tiny float errors

    return EARTH_RADIUS_M * c

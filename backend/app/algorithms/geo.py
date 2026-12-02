from math import sin, cos, sqrt, asin, radians

EARTH_RADIUS_M = 6_371_000.0


def haversine_meters(lat1, lon1, lat2, lon2):
    phi1 = radians(lat1)
    phi2 = radians(lat2)
    d_phi = radians(lat2 - lat1)
    d_lambda = radians(lon2 - lon1)

    a = (
        sin(d_phi / 2.0) ** 2
        + cos(phi1) * cos(phi2) * sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * asin(min(1.0, sqrt(a))) 

    return EARTH_RADIUS_M * c

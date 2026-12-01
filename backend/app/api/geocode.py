"""Geocoding via OpenStreetMap Nominatim (free, no API key).

Nominatim is a courtesy service, so we keep well under its 1 request/second
limit and send a descriptive User-Agent (their usage policy requires one).
"""

import time

import requests

NOMINATIM = "https://nominatim.openstreetmap.org"
_HEADERS = {"User-Agent": "shortest-path-finder-class/1.0 (Algorithms & Lab)"}
_last_request = [0.0]


def _throttle(min_gap=1.0):
    gap = time.time() - _last_request[0]
    if gap < min_gap:
        time.sleep(min_gap - gap)
    _last_request[0] = time.time()


def forward(query):
    """'city, country' -> {lat, lon, display_name} or None if not found."""
    _throttle()
    r = requests.get(
        f"{NOMINATIM}/search",
        params={"q": query, "format": "json", "limit": 1, "addressdetails": 0},
        headers=_HEADERS,
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    if not data:
        return None
    best = data[0]
    return {
        "lat": float(best["lat"]),
        "lon": float(best["lon"]),
        "display_name": best.get("display_name", query),
    }


def reverse(lat, lon):
    """(lat, lon) -> {lat, lon, display_name}."""
    _throttle()
    r = requests.get(
        f"{NOMINATIM}/reverse",
        params={"lat": lat, "lon": lon, "format": "json"},
        headers=_HEADERS,
        timeout=15,
    )
    r.raise_for_status()
    d = r.json()
    return {
        "lat": float(lat),
        "lon": float(lon),
        "display_name": d.get("display_name", f"{lat}, {lon}"),
    }

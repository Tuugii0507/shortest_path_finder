const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function getRoute({ from, to, algorithm = "dijkstra", speedMps }) {
  const params = new URLSearchParams({
    from: `${from[0]},${from[1]}`,
    to: `${to[0]},${to[1]}`,
    algorithm,
  });
  if (speedMps) params.set("speed_mps", String(speedMps));

  const res = await fetch(`${API}/route?${params.toString()}`);
  if (!res.ok) throw new Error(`Route error: ${res.status}`);
  return res.json();
}

export async function geocodePlace(q) {
  const res = await fetch(`${API}/geocode?q=${encodeURIComponent(q)}`);
  if (!res.ok) throw new Error(`Geocode error: ${res.status}`);
  return res.json();
}

export async function reverseGeocode(lat, lon) {
  const res = await fetch(`${API}/reverse?lat=${lat}&lon=${lon}`);
  if (!res.ok) throw new Error(`Reverse geocode error: ${res.status}`);
  return res.json();
}
"""Build a *real* road-network graph from OpenStreetMap and save it as JSON.

OSMnx downloads a city's road network for free (no API key) and we convert it
into the plain JSON shape our ``RoadGraph`` understands:

    {"nodes": { id: [lat, lon] }, "edges": [ [u, v, length_meters], ... ]}

The backend loads it when ``GRAPH_FILE`` points at the output, so routing then
runs on real streets instead of the built-in demo grid. Run from ``backend/``:

    pip install osmnx
    python -m scripts.build_graph --city "Ulaanbaatar, Mongolia" --out data/graph.json
    # or a radius around a point:  --point "47.9097,106.9107" --dist 1500
"""

import argparse
import json
import os

import osmnx as ox
import networkx as nx  # a transitive dependency of osmnx


def _to_roadgraph(G: nx.Graph) -> dict:
    """Convert an OSMnx NetworkX graph into our {nodes, edges} JSON shape.

    OSMnx stores latitude/longitude under the ``y``/``x`` node keys and the
    road length (metres) under the ``length`` edge key.
    """
    nodes = {str(u): [G.nodes[u]["y"], G.nodes[u]["x"]] for u in G.nodes()}
    edges = [
        [str(u), str(v), round(float(data["length"]), 3)]
        for u, v, data in G.edges(data=True)
    ]
    return {"nodes": nodes, "edges": edges}


def main():
    p = argparse.ArgumentParser(description="Download an OSM road graph as JSON.")
    p.add_argument("--city", help='place name, e.g. "Ulaanbaatar, Mongolia"')
    p.add_argument("--point", help="'lat,lon' center to download a radius around")
    p.add_argument("--dist", type=float, default=1500.0,
                   help="download radius in metres when --point is used (default 1500)")
    p.add_argument("--out", default="data/graph.json", help="output JSON path")
    args = p.parse_args()

    if not args.city and not args.point:
        p.error("provide --city or --point")

    if args.city:
        G = ox.graph_from_place(args.city, network_type="drive")
    else:
        lat, lon = (float(x) for x in args.point.split(","))
        G = ox.graph_from_point((lat, lon), dist=args.dist, network_type="drive")

    data = _to_roadgraph(G)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f)

    print(f"Wrote {args.out}: {len(data['nodes'])} nodes, "
          f"{len(data['edges'])} roads")


if __name__ == "__main__":
    main()

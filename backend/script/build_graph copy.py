import argparse
import json
import os

import osmnx as ox
import networkx as nx


def _to_roadgraph(G: nx.Graph) -> dict:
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

#!/usr/bin/env python3
"""Parity phase 1: OSM street-furniture/signage nodes in Michigan bbox
(traffic signals, stop signs, lamps, crossings, bus stops, rail
crossings). One Overpass query, ODbL. Writes parity-data/signage.json
(counts + nodes). Placement/rendering is phase 2; derived blades/
speeds follow PH street_furniture tiers (measured vs derived)."""
import json, os, urllib.parse, urllib.request
from collections import Counter

BBOX = (42.05, -85.78, 42.58, -85.12)  # s,w,n,e
Q = f"""[out:json][timeout:180];
(
 node["highway"="traffic_signals"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["highway"="stop"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["highway"="street_lamp"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["highway"="crossing"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["highway"="bus_stop"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["railway"="level_crossing"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["man_made"="water_tower"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
 node["amenity"="fountain"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
);
out body;"""
OUT = os.path.join(os.path.dirname(__file__), "..", "parity-data", "signage.json")

def kind(tags):
    for k in ("highway", "railway", "man_made", "amenity"):
        if k in tags:
            return f"{k}={tags[k]}"
    return "other"

def main():
    data = urllib.parse.urlencode({"data": Q}).encode()
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=data,
                                 headers={"User-Agent": "michigan-time-machine parity-prep"})
    doc_in = json.load(urllib.request.urlopen(req, timeout=240))
    nodes = [{"id": e["id"], "lat": e["lat"], "lon": e["lon"],
              "kind": kind(e.get("tags", {})),
              "name": e.get("tags", {}).get("name", "")}
             for e in doc_in.get("elements", []) if e["type"] == "node"]
    doc = {"source": "OpenStreetMap via Overpass (ODbL)", "bbox_swen": BBOX,
           "counts": {"nodes": len(nodes), "by_kind": dict(Counter(n["kind"] for n in nodes))},
           "nodes": nodes}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(doc, open(OUT, "w"), indent=1)
    print(json.dumps(doc["counts"], indent=1))

if __name__ == "__main__":
    main()

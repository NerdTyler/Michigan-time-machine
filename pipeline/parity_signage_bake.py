#!/usr/bin/env python3
"""Bake parity-data/signage.json (OSM nodes) -> site/data/signage.json
compact [x,z,kind_code] in Michigan frame. Measured nodes only;
era gates are estimated and applied in parity.js, labelled there."""
import json, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(ROOT / "parity-data/signage.json"))
KINDS = ["highway=traffic_signals", "highway=stop", "railway=level_crossing",
         "highway=crossing", "highway=bus_stop", "highway=street_lamp",
         "man_made=water_tower", "amenity=fountain"]
# frame constants from manifest bake (index toXZ)
OLAT, OLON, MLAT, MLON = 42.465, -85.46, 111082.29, 82244.91
nodes, counts = [], collections.Counter()
for n in src["nodes"]:
    k = KINDS.index(n["kind"])
    x = round((n["lon"] - OLON) * MLON, 1)
    z = round((OLAT - n["lat"]) * MLAT, 1)
    nodes.append([x, z, k])
    counts[n["kind"]] += 1
out = {"source": "OpenStreetMap via Overpass (ODbL), measured nodes; era gates estimated",
       "kinds": KINDS, "counts": dict(counts), "total": len(nodes), "nodes": nodes}
p = ROOT / "site/data/signage.json"
p.write_text(json.dumps(out, separators=(",", ":")))
print("signage", len(nodes), dict(counts), p.stat().st_size, "bytes")

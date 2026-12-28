#!/usr/bin/env python3
"""Split heavy vector layers into 4 km spatial tiles for lazy loading.

2026-12-28 expansion perf: 203,704 buildings / 75,216 roads made the
upfront vector payload balloon (buildings.json 58 MB raw). Records are
unchanged; they move into site/data/tiles/{layer}_{tx}_{tz}.json and
the renderer streams tiles near the camera (same pattern as aerial).
Buildings/trees assign by centroid/point; roads/water assign to every
tile their bbox intersects (renderer dedupes by src_id+first point).
site/data/tiles/index.json carries per-layer totals + per-tile counts.
--merge reconstructs the full layer files from tiles (lossless record
set; order by tile) for pipeline lanes that need whole layers, and
removes the tile tree. Tiling is the last bake step before manifest.
"""
import json, math, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RAW, SITE_DATA, write_json

TILE_M = 4000
LAYERS = ("buildings", "roads", "water", "trees", "trees_listing")
TILES_DIR = os.path.join(SITE_DATA, "tiles")

def tile_key(x, z):
    return f"{math.floor(x / TILE_M)}_{math.floor(z / TILE_M)}"

def cent(p):
    return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))

def split():
    os.makedirs(TILES_DIR, exist_ok=True)
    index = {"tile_m": TILE_M,
             "note": "records unchanged from full layers; buildings/trees "
                     "by centroid/point, roads/water by bbox intersection "
                     "(dedupe by src_id+first point on load)",
             "layers": {}}
    counts = {}
    for layer in LAYERS:
        path = os.path.join(SITE_DATA, f"{layer}.json")
        recs = json.load(open(path))
        tiles = defaultdict(list)
        for r in recs:
            if layer in ("trees", "trees_listing"):
                tiles[tile_key(r[0], r[1])].append(r)
            elif layer == "buildings":
                cx, cz = cent(r["p"])
                tiles[tile_key(cx, cz)].append(r)
            else:  # roads, water: every bbox-intersected tile
                xs = [q[0] for q in r["p"]]; zs = [q[1] for q in r["p"]]
                for tx in range(math.floor(min(xs) / TILE_M),
                                math.floor(max(xs) / TILE_M) + 1):
                    for tz in range(math.floor(min(zs) / TILE_M),
                                    math.floor(max(zs) / TILE_M) + 1):
                        tiles[f"{tx}_{tz}"].append(r)
        total_bytes = 0
        for key, trecs in tiles.items():
            total_bytes += write_json(
                os.path.join(TILES_DIR, f"{layer}_{key}.json"), trecs)
        index["layers"][layer] = {
            "count": len(recs), "tiles": {k: len(v) for k, v in
                                          sorted(tiles.items())},
            "tile_records": sum(len(v) for v in tiles.values()),
            "bytes": total_bytes}
        counts[layer] = {"records": len(recs), "tiles": len(tiles),
                         "tile_records": index["layers"][layer]["tile_records"],
                         "bytes": total_bytes}
        os.remove(path)
        print(layer, counts[layer], flush=True)
    # buildings_osm.json is a diffing subset (src=osm in tiles); the
    # full-fidelity sidecar retains source tags. Drop from shipment.
    bo = os.path.join(SITE_DATA, "buildings_osm.json")
    if os.path.exists(bo):
        counts["buildings_osm_dropped_from_site_bytes"] = os.path.getsize(bo)
        os.remove(bo)
    write_json(os.path.join(TILES_DIR, "index.json"), index)
    write_json(os.path.join(RAW, "tile_layers_counts.json"), counts,
               compact=False)
    print(json.dumps(counts, indent=1))

def merge():
    index = json.load(open(os.path.join(TILES_DIR, "index.json")))
    for layer in LAYERS:
        recs, seen = [], set()
        for key in index["layers"][layer]["tiles"]:
            trecs = json.load(open(os.path.join(
                TILES_DIR, f"{layer}_{key}.json")))
            for r in trecs:
                if layer in ("roads", "water"):
                    k = (r.get("src_id"), tuple(r["p"][0]), len(r["p"]))
                    if k in seen:
                        continue
                    seen.add(k)
                recs.append(r)
        assert len(recs) == index["layers"][layer]["count"], \
            (layer, len(recs), index["layers"][layer]["count"])
        write_json(os.path.join(SITE_DATA, f"{layer}.json"), recs)
        print(layer, len(recs), "reconstructed")
    for fn in os.listdir(TILES_DIR):
        os.remove(os.path.join(TILES_DIR, fn))
    os.rmdir(TILES_DIR)
    print("tiles removed; rerun tile_layers.py to re-split before shipping")

if __name__ == "__main__":
    if "--merge" in sys.argv:
        merge()
    else:
        split()

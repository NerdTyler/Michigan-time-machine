#!/usr/bin/env python3
"""Microsoft ML fill for the Kalamazoo + Battle Creek expansion area.

Append-only: existing buildings (OSM, Microsoft fill, Barry outlines,
facades) untouched. Candidates are MS footprints whose centroid lies in
the new bbox but outside the v0.1.4 bbox (inside was baked 2026-12-27),
deduped against every existing building by centroid-in-polygon either
way. Quadkeys unchanged (030222310/030222312 already cover the new
rectangle; cached tiles reused). Sidecar full_fidelity/ms_buildings.json
appended. License ODbL (Microsoft) - see REFERENCES.md.
"""
import gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, FULL, SITE_DATA, xz, write_json
from fetch_osm import area_m2, centroid
from fetch_ms import quadkeys

OLD = tuple(float(v) for v in os.environ["MITM_OLD_BBOX"].split(",")) if os.environ.get("MITM_OLD_BBOX") else (-85.72, 42.35, -85.20, 42.58)

def ring_centroid(p):
    return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))

def pip_m(x, z, p):
    inside = False
    for (x1, z1), (x2, z2) in zip(p, p[1:] + p[:1]):
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            inside = not inside
    return inside

def main():
    buildings = json.load(open(os.path.join(SITE_DATA, "buildings.json")))
    before = len(buildings)
    grid = {}
    for b in buildings:
        cx, cz = ring_centroid(b["p"]); b["_c"] = (cx, cz)
        grid.setdefault((int(cx // 100), int(cz // 100)), []).append(b)
    qks = quadkeys()
    print("quadkeys", qks, "buildings before", before, flush=True)
    fill, dup, sidecar_new, in_new = [], 0, [], 0
    next_idx = sum(1 for b in buildings if b.get("src") == "microsoft")
    for q in qks:
        cache = os.path.join(RAW, f"ms_{q}.csv.gz")
        assert os.path.exists(cache), f"missing cached MS tile {q}"
        with gzip.open(cache, "rt") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                feat = json.loads(line)
                geom = feat.get("geometry") or {}
                if geom.get("type") != "Polygon":
                    continue
                ring = geom["coordinates"][0]
                lon, lat = centroid(ring)
                if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                    continue
                if OLD[0] <= lon <= OLD[2] and OLD[1] <= lat <= OLD[3]:
                    continue  # baked in v0.1.4 slice
                in_new += 1
                props = feat.get("properties") or {}
                p = [xz(lon2, lat2) for lon2, lat2 in ring]
                cx, cz = ring_centroid(p)
                near = [b for dx in (-1, 0, 1) for dz in (-1, 0, 1)
                        for b in grid.get((int(cx // 100) + dx,
                                           int(cz // 100) + dz), [])]
                is_dup = any(pip_m(cx, cz, b["p"]) or
                             pip_m(b["_c"][0], b["_c"][1], p) for b in near)
                area = round(area_m2(ring))
                sidecar_new.append(
                    {"lon": round(lon, 6), "lat": round(lat, 6),
                     "height": props.get("height"),
                     "confidence": props.get("confidence"),
                     "quadkey": q, "area": area, "dup_of_existing": bool(is_dup),
                     "ring": [[round(a, 6), round(b, 6)] for a, b in ring]})
                if is_dup:
                    dup += 1; continue
                h = props.get("height")
                if h and 1.5 <= float(h) <= 60:
                    hh, h_src = round(float(h), 1), "ms_height"
                else:
                    hh, h_src = (5.0 if area < 400 else 7.0), "default"
                rec = {"p": p, "h": hh, "h_src": h_src, "year": None,
                       "name": "", "kind": "yes", "addr": "",
                       "src": "microsoft", "src_id": f"ms/{q}/{next_idx}",
                       "area": area, "confidence": props.get("confidence")}
                next_idx += 1
                fill.append(rec)
                rec["_c"] = (cx, cz)
                grid.setdefault((int(cx // 100), int(cz // 100)), []).append(rec)
        print(q, "candidates so far", in_new, "fill", len(fill), "dup", dup,
              flush=True)
    for b in buildings:
        b.pop("_c", None)
    for b in fill:
        b.pop("_c", None)
    buildings += fill
    write_json(os.path.join(SITE_DATA, "buildings.json"), buildings)
    sc_path = os.path.join(FULL, "ms_buildings.json")
    sc = json.load(open(sc_path))
    sc["records"] += sidecar_new
    sc["quadkeys"] = qks
    write_json(sc_path, sc)
    counts = {"buildings_before_ms_expand": before,
              "microsoft_candidates_new_area": in_new,
              "microsoft_fill_added": len(fill),
              "microsoft_dup_of_existing": dup,
              "microsoft_height_tagged_added":
                  sum(1 for b in fill if b["h_src"] == "ms_height"),
              "buildings_after": len(buildings)}
    write_json(os.path.join(RAW, "expand_ms_counts.json"), counts, compact=False)
    mc_path = os.path.join(RAW, "ms_counts.json")
    mc = json.load(open(mc_path)) if os.path.exists(mc_path) else {}
    mc.update({"buildings": len(buildings),
               "buildings_microsoft_fill":
                   sum(1 for b in buildings if b.get("src") == "microsoft"),
               "microsoft_height_tagged_fill":
                   sum(1 for b in buildings
                       if b.get("src") == "microsoft" and b.get("h_src") == "ms_height")})
    write_json(mc_path, mc, compact=False)
    print(json.dumps(counts, indent=1))

if __name__ == "__main__":
    main()

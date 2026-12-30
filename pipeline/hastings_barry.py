#!/usr/bin/env python3
"""Barry County BuildingOutlines append for Hastings north strip.
Licence: Barry County Open Data non-exclusive limited revocable
use/reproduce/distribute (REFERENCES.md). Only outlines centroid in
new strip (lat>42.58), no polygon overlap vs existing, area>=20.
Height estimated by area, h_src labelled. Raw cache separate file.
"""
import json, os, sys, urllib.parse, urllib.request
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RAW, SITE_DATA, UA, xz, xy, write_json

URL = "https://services.arcgis.com/i0SsdDzLI3mLGmPR/ArcGIS/rest/services/Building_Footprints/FeatureServer/1/query"
CACHE = os.path.join(RAW, "barry_buildings_hastings.geojson")
STRIP = (-85.78, 42.58, -85.12, 42.74)

def fetch():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    feats, off = [], 0
    while True:
        p = dict(where="1=1", geometry=",".join(str(v) for v in STRIP),
                 geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326,
                 spatialRel="esriSpatialRelIntersects", outFields="OBJECTID",
                 returnGeometry="true", resultOffset=off,
                 resultRecordCount=2000, f="geojson")
        req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(p), headers=UA)
        d = json.loads(urllib.request.urlopen(req, timeout=120).read())
        f = d.get("features", []); feats += f
        print("barry page", off, len(f), flush=True)
        if len(f) < 2000:
            break
        off += len(f)
    json.dump(feats, open(CACHE, "w"))
    return feats

def pip(x, z, poly):
    inside, n = False, len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            inside = not inside
    return inside

def main():
    feats = fetch()
    bpath = os.path.join(SITE_DATA, "buildings.json")
    buildings = json.load(open(bpath))
    before = len(buildings)
    grid = defaultdict(list)
    for bb in buildings:
        xs = [p[0] for p in bb["p"]]; zs = [p[1] for p in bb["p"]]
        grid[(int(sum(xs)/len(xs)//60), int(sum(zs)/len(zs)//60))].append(bb["p"])
    added = 0
    x0, z1 = xy(STRIP[0], STRIP[1]); x1, z0 = xy(STRIP[2], STRIP[3])
    for f in feats:
        geom = f.get("geometry") or {}
        coords = (geom.get("coordinates") or [[]])[0]
        if geom.get("type") == "MultiPolygon":
            coords = coords[0] if coords else []
        poly = [list(xz(p[0], p[1])) for p in coords]
        if len(poly) < 4:
            continue
        area = abs(sum(poly[i][0]*poly[(i+1) % len(poly)][1]
                       - poly[(i+1) % len(poly)][0]*poly[i][1]
                       for i in range(len(poly))))/2
        if area < 20:
            continue
        cx = sum(p[0] for p in poly)/len(poly); cz = sum(p[1] for p in poly)/len(poly)
        if not (x0 <= cx <= x1 and z0 <= cz <= z1):
            continue
        overlap = False
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for ep in grid.get((int(cx//60)+dx, int(cz//60)+dz), []):
                    ecx = sum(p[0] for p in ep)/len(ep); ecz = sum(p[1] for p in ep)/len(ep)
                    if pip(cx, cz, ep) or pip(ecx, ecz, poly) or \
                       any(pip(p[0], p[1], ep) for p in poly[::max(1, len(poly)//8)]):
                        overlap = True; break
                if overlap: break
            if overlap: break
        if overlap:
            continue
        h = 4.5 if area < 150 else 5.5 if area < 400 else 7.0
        rec = {"p": [[round(x, 1), round(z, 1)] for x, z in poly], "h": h,
               "h_src": "estimated-area", "year": None, "name": "", "kind": "yes",
               "addr": "", "src": "barry-county",
               "src_id": f"barry/{(f.get('properties') or {}).get('OBJECTID')}",
               "area": round(area)}
        buildings.append(rec)
        grid[(int(cx//60), int(cz//60))].append(rec["p"])
        added += 1
    write_json(bpath, buildings)
    counts = {"barry_strip_features": len(feats), "barry_added": added,
              "buildings_before": before, "buildings_after": len(buildings)}
    write_json(os.path.join(RAW, "hastings_barry_counts.json"), counts, compact=False)
    print(counts)

if __name__ == "__main__":
    main()

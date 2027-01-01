#!/usr/bin/env python3
"""Barry County BuildingOutlines gap-fill (the maintainer: expand search, 2026-12-27).
County outlines (Esri deep-learning on 2019 aerial, refined by county) via
public ArcGIS service discovered in OpenAddresses us/mi/barry.json.
Only outlines with no polygon overlap vs existing buildings and area>=20 m2
are added; height estimated by footprint area and labelled h_src.
Raw cache: raw/barry_buildings.geojson (fetched by this script if absent).
"""
import json, os, sys, urllib.parse, urllib.request
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, UA, xz, write_json

URL = "https://services.arcgis.com/i0SsdDzLI3mLGmPR/ArcGIS/rest/services/Building_Footprints/FeatureServer/1/query"
CACHE = os.path.join(RAW, "barry_buildings.geojson")

def fetch():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    feats, off = [], 0
    while True:
        p = dict(where="1=1", geometry=",".join(str(v) for v in BBOX),
                 geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326,
                 spatialRel="esriSpatialRelIntersects", outFields="OBJECTID",
                 returnGeometry="true", resultOffset=off,
                 resultRecordCount=2000, f="geojson")
        req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(p), headers=UA)
        d = json.loads(urllib.request.urlopen(req, timeout=120).read())
        f = d.get("features", []); feats += f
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
    if any(b.get("src") == "barry-county" for b in buildings):
        print("already merged"); return
    grid = defaultdict(list)
    for bb in buildings:
        xs = [p[0] for p in bb["p"]]; zs = [p[1] for p in bb["p"]]
        grid[(int(sum(xs) / len(xs) // 60), int(sum(zs) / len(zs) // 60))].append(bb["p"])
    added = 0
    for f in feats:
        coords = (f["geometry"]["coordinates"] or [[]])[0]
        poly = [list(xz(p[0], p[1])) for p in coords]
        if len(poly) < 4:
            continue
        area = abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                       - poly[(i + 1) % len(poly)][0] * poly[i][1]
                       for i in range(len(poly)))) / 2
        if area < 20:
            continue
        cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
        overlap = False
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for ep in grid.get((int(cx // 60) + dx, int(cz // 60) + dz), []):
                    ecx = sum(p[0] for p in ep) / len(ep); ecz = sum(p[1] for p in ep) / len(ep)
                    if pip(cx, cz, ep) or pip(ecx, ecz, poly) or \
                       any(pip(p[0], p[1], ep) for p in poly[::max(1, len(poly) // 8)]):
                        overlap = True; break
                if overlap: break
            if overlap: break
        from common import xy as _xy
        _x0,_z1=_xy(BBOX[0],BBOX[1]); _x1,_z0=_xy(BBOX[2],BBOX[3])
        if overlap or not (_x0<=cx<=_x1 and _z0<=cz<=_z1):
            continue
        buildings.append({"p": [[round(x, 1), round(z, 1)] for x, z in poly],
                          "h": 3.2 if area < 80 else 4.5, "year": None, "name": None,
                          "kind": None, "addr": None, "src": "barry-county",
                          "src_id": f["properties"].get("OBJECTID"),
                          "area": round(area, 1), "h_src": "estimated-area"})
        added += 1
    write_json(bpath, buildings)
    write_json(os.path.join(RAW, "barry_buildings_counts.json"),
               {"barry_outlines_in_bbox": len(feats), "added_no_overlap_area20": added,
                "buildings_total": len(buildings)}, compact=False)
    print(len(feats), added, len(buildings))

if __name__ == "__main__":
    main()

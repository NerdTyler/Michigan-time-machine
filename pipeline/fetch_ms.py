#!/usr/bin/env python3
"""Microsoft Global ML Building Footprints (quadkey tiles) -> merge with OSM.

WARNING (2026-12-28): a full rerun rebuilds buildings.json from
buildings_osm.json + MS fill only, wiping Barry outlines and facades.
Use pipeline/expand_ms.py for extent expansion; this script refuses
to run over a buildings.json containing those layers unless
--force-rebuild is passed.

OSM buildings are primary (name/kind/year/addr); Microsoft fills gaps where its
centroid is not inside an OSM footprint and no OSM centroid is inside it.
Output: site/data/buildings.json (engine format), full_fidelity/ms_buildings.json.
License: ODbL (Microsoft Building Footprints) - see REFERENCES.md.
"""
import csv, gzip, io, json, math, os, sys
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, FULL, SITE_DATA, UA, xz, xy, write_json
from fetch_osm import pip, area_m2, centroid

LINKS = "https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv"

def quadkeys(z=9):
    def tile(lon, lat):
        n = 2 ** z
        return (int((lon + 180) / 360 * n),
                int((1 - math.log(math.tan(math.radians(lat)) +
                    1 / math.cos(math.radians(lat))) / math.pi) / 2 * n))
    def qk(x, y):
        q = ""
        for i in range(z, 0, -1):
            d, m = 0, 1 << (i - 1)
            if x & m: d += 1
            if y & m: d += 2
            q += str(d)
        return q
    x0, y1 = tile(BBOX[0], BBOX[1]); x1, y0 = tile(BBOX[2], BBOX[3])
    return [qk(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

def main():
    bp = os.path.join(SITE_DATA, "buildings.json")
    if os.path.exists(bp) and "--force-rebuild" not in sys.argv:
        cur = json.load(open(bp))
        if any(b.get("src") == "barry-county" or b.get("facade") for b in cur):
            raise SystemExit("refusing full rebuild: buildings.json has Barry "
                             "outlines/facades (use expand_ms.py or --force-rebuild)")
    qks = quadkeys()
    print("quadkeys", qks)
    links_cache = os.path.join(RAW, "ms_dataset_links.csv")
    if not os.path.exists(links_cache):
        r = requests.get(LINKS, headers=UA, timeout=180); r.raise_for_status()
        open(links_cache, "wb").write(r.content)
    urls = {}
    with open(links_cache, newline="") as f:
        for row in csv.DictReader(f):
            q = (row.get("QuadKey") or row.get("quadkey") or "").strip()
            if q in qks:
                urls[q] = row.get("Url") or row.get("url")
    print("tile urls", urls)
    if len(urls) < len(qks):
        print("WARNING missing quadkeys", set(qks) - set(urls))

    ms = []
    for q, url in sorted(urls.items()):
        cache = os.path.join(RAW, f"ms_{q}.csv.gz")
        if not os.path.exists(cache):
            r = requests.get(url, headers=UA, timeout=600); r.raise_for_status()
            open(cache, "wb").write(r.content)
            print(q, len(r.content), "bytes")
        n_tile = 0
        with gzip.open(cache, "rt") as f:
            for line in f:
                line = line.strip()
                if not line: continue
                feat = json.loads(line)
                geom = feat.get("geometry") or {}
                if geom.get("type") != "Polygon": continue
                ring = geom["coordinates"][0]
                lon, lat = centroid(ring)
                if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]): continue
                props = feat.get("properties") or {}
                ms.append({"ring": ring, "lon": lon, "lat": lat,
                           "height": props.get("height"), "confidence": props.get("confidence"),
                           "quadkey": q})
                n_tile += 1
        print(q, n_tile, "in bbox")
    print("MS total in bbox", len(ms))

    osm = json.load(open(os.path.join(SITE_DATA, "buildings_osm.json")))
    # grid index of OSM buildings by centroid cell (100 m), rings in local metres
    def ring_centroid(p): return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    grid = {}
    for b in osm:
        cx, cz = ring_centroid(b["p"]); b["_c"] = (cx, cz)
        grid.setdefault((int(cx // 100), int(cz // 100)), []).append(b)
    def pip_m(x, z, p):
        inside = False
        for (x1, z1), (x2, z2) in zip(p, p[1:] + p[:1]):
            if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
                inside = not inside
        return inside

    fill, dup, sidecar = [], 0, []
    for m in ms:
        p = [xz(lon, lat) for lon, lat in m["ring"]]
        cx, cz = ring_centroid(p)
        near = [b for dx in (-1, 0, 1) for dz in (-1, 0, 1)
                for b in grid.get((int(cx // 100) + dx, int(cz // 100) + dz), [])]
        is_dup = any(pip_m(cx, cz, b["p"]) or pip_m(b["_c"][0], b["_c"][1], p) for b in near)
        area = round(area_m2(m["ring"]))
        sidecar.append({"lon": round(m["lon"], 6), "lat": round(m["lat"], 6),
                        "height": m["height"], "confidence": m["confidence"],
                        "quadkey": m["quadkey"], "area": area, "dup_of_osm": bool(is_dup),
                        "ring": [[round(a, 6), round(b, 6)] for a, b in m["ring"]]})
        if is_dup:
            dup += 1; continue
        h = m["height"]
        if h and 1.5 <= float(h) <= 60:
            hh, h_src = round(float(h), 1), "ms_height"
        else:
            hh, h_src = (5.0 if area < 400 else 7.0), "default"
        fill.append({"p": p, "h": hh, "h_src": h_src, "year": None, "name": "",
                     "kind": "yes", "addr": "", "src": "microsoft",
                     "src_id": f"ms/{m['quadkey']}/{len(fill)}", "area": area,
                     "confidence": m["confidence"]})
    for b in osm: b.pop("_c", None)
    buildings = osm + fill
    write_json(os.path.join(SITE_DATA, "buildings.json"), buildings)
    write_json(os.path.join(FULL, "ms_buildings.json"),
               {"note": "All Microsoft footprints in bbox incl. OSM duplicates; NOT shipped.",
                "quadkeys": qks, "records": sidecar})
    counts = {"buildings": len(buildings), "buildings_osm": len(osm),
              "buildings_microsoft_fill": len(fill), "microsoft_in_bbox": len(ms),
              "microsoft_dup_of_osm": dup,
              "microsoft_height_tagged_fill": sum(1 for b in fill if b["h_src"] == "ms_height")}
    write_json(os.path.join(RAW, "ms_counts.json"), counts, compact=False)
    print(json.dumps(counts, indent=1))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""OSM Overpass -> engine JSON (site/data) + full-tag sidecar (full_fidelity/).

Layers: buildings, roads (+rail), water, addresses, pois, places, trees/woods.
Bbox tiled 4x4, deduped by element id. Cache files keyed by tile coords. Personal keys stripped at bake everywhere.
"""
import gzip, hashlib, json, math, os, re, sys, time
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, FULL, SITE_DATA, UA, xz, xy, strip_personal, write_json

MIRRORS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.nchc.org.tw/api/interpreter"]
LAYERS = {
 "buildings": '(way["building"]({b});relation["building"]({b}););out geom;',
 "roads": '(way["highway"]({b});way["railway"~"^(rail|light_rail|tram|narrow_gauge|disused|abandoned)$"]({b}););out geom;',
 "water": ('(way["natural"="water"]({b});relation["natural"="water"]({b});'
           'way["waterway"~"^(riverbank|dock)$"]({b});relation["waterway"="riverbank"]({b});'
           'way["landuse"~"^(reservoir|basin)$"]({b});'
           'way["waterway"~"^(river|stream|canal|ditch|drain)$"]({b}););out geom;'),
 "addresses": '(node["addr:housenumber"]({b});way["addr:housenumber"]({b}););out geom;',
 "pois": ('(nwr["amenity"]({b});nwr["shop"]({b});nwr["tourism"]({b});nwr["office"]({b});'
          'nwr["healthcare"]({b});nwr["leisure"~"^(park|pitch|playground|golf_course|cemetery|nature_reserve|stadium|sports_centre|marina|swimming_pool)$"]({b});'
          'nwr["historic"]({b});nwr["man_made"~"^(water_tower|silo|storage_tank|tower|chimney|lighthouse)$"]({b});'
          'nwr["power"~"^(substation|plant|generator)$"]({b}););out geom;'),
 "places": '(node["place"]({b}););out body;',
 "trees": '(node["natural"="tree"]({b});way["natural"~"^(wood|scrub)$"]({b});'
           'relation["natural"~"^(wood|scrub)$"]({b});way["landuse"~"^(forest|orchard)$"]({b});'
           'relation["landuse"~"^(forest|orchard)$"]({b}););out geom;',
}

def tiles(n=4):
    w, s, e, nn = BBOX
    for i in range(n):
        for j in range(n):
            yield (s + (nn - s) * j / n, w + (e - w) * i / n,
                   s + (nn - s) * (j + 1) / n, w + (e - w) * (i + 1) / n)  # S,W,N,E

def fetch(layer, tmpl, force=False):
    els, seen = {}, set()
    for ti, t in enumerate(tiles()):
        cache = os.path.join(RAW, f"osm_{layer}_{ti}_" + "_".join(f"{v:.4f}" for v in t) + ".json.gz")
        if os.path.exists(cache) and not force:
            data = json.load(gzip.open(cache, "rt"))
        else:
            q = "[out:json][timeout:180];" + tmpl.format(b=",".join(f"{v:.6f}" for v in t))
            data = None
            for attempt in range(6):
                url = MIRRORS[attempt % len(MIRRORS)]
                try:
                    r = requests.post(url, data={"data": q}, headers=UA, timeout=240)
                    print(f"  {layer} tile{ti} {url.split('/')[2]} -> {r.status_code} {len(r.content)}B", flush=True)
                    if r.status_code == 200:
                        data = r.json(); break
                except Exception as ex:
                    print(f"  {layer} tile{ti} ERR {str(ex)[:120]}", flush=True)
                time.sleep(8 * (attempt + 1))
            if data is None:
                raise RuntimeError(f"Overpass failed: {layer} tile {ti}")
            os.makedirs(RAW, exist_ok=True)
            with gzip.open(cache, "wt") as f:
                json.dump(data, f)
            time.sleep(2)
        for el in data.get("elements", []):
            k = (el["type"], el["id"])
            if k not in seen:
                seen.add(k); els[k] = el
    print(f"{layer}: {len(els)} unique elements")
    return list(els.values())

def rings(el):
    """Outer rings as [[lon,lat],...] from way geometry or relation members (stitched)."""
    if el["type"] == "way" and el.get("geometry"):
        return [[[g["lon"], g["lat"]] for g in el["geometry"]]]
    if el["type"] == "relation":
        segs = [[[g["lon"], g["lat"]] for g in m["geometry"]]
                for m in el.get("members", [])
                if m.get("role") in ("outer", "") and m.get("geometry")]
        out = []
        while segs:
            ring = segs.pop()
            grew = True
            while grew and ring[0] != ring[-1]:
                grew = False
                for i, s in enumerate(segs):
                    if s[0] == ring[-1]: ring += s[1:]; segs.pop(i); grew = True; break
                    if s[-1] == ring[-1]: ring += s[-2::-1]; segs.pop(i); grew = True; break
                    if s[-1] == ring[0]: ring = s[:-1] + ring; segs.pop(i); grew = True; break
                    if s[0] == ring[0]: ring = s[:0:-1] + ring; segs.pop(i); grew = True; break
            out.append(ring)
        return out
    return []

def centroid(ring):
    return [sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)]

def polyline(ring):
    pts = []
    for lon, lat in ring:
        p = xz(lon, lat)
        if not pts or pts[-1] != p:
            pts.append(p)
    return pts

def area_m2(ring):
    a = 0.0
    pts = [xy(lon, lat) for lon, lat in ring]
    for (x1, z1), (x2, z2) in zip(pts, pts[1:] + pts[:1]):
        a += x1 * z2 - x2 * z1
    return abs(a) / 2

def compose_addr(t):
    a = " ".join(x for x in [t.get("addr:housenumber", ""), t.get("addr:street", "")] if x)
    rest = ", ".join(x for x in [t.get("addr:city", ""), t.get("addr:postcode", "")] if x)
    return ", ".join(x for x in [a, rest] if x)

HEIGHT_DEFAULT = {"house": 5.0, "detached": 5.0, "residential": 6.0, "apartments": 9.0,
                  "barn": 6.0, "farm_auxiliary": 5.0, "garage": 3.0, "shed": 2.6,
                  "church": 9.0, "school": 7.0, "industrial": 8.0, "warehouse": 8.0,
                  "retail": 5.0, "commercial": 6.0, "office": 9.0, "yes": 5.0}
def building_height(t):
    for k in ("height", "building:height"):
        if t.get(k):
            try: return round(float(re.sub(r"[^0-9.]", "", t[k])), 1), "tag"
            except ValueError: pass
    if t.get("building:levels"):
        try: return round(float(t["building:levels"]) * 3.2, 1), "levels"
        except ValueError: pass
    return HEIGHT_DEFAULT.get(t.get("building", "yes"), 5.0), "default"

def building_year(t):
    for k in ("start_date", "building:start_date", "year_built", "construction_date"):
        if t.get(k):
            m = re.search(r"(1[6-9]\d\d|20[0-2]\d)", t[k])
            if m: return int(m.group(1))
    return None

ROAD_WIDTH = {"motorway": 11, "trunk": 10, "primary": 9, "secondary": 8, "tertiary": 7.5,
              "unclassified": 6.5, "residential": 6.5, "living_street": 5.5, "service": 4.5,
              "track": 3.5, "path": 1.8, "footway": 1.8, "cycleway": 2.5, "pedestrian": 4,
              "motorway_link": 6, "trunk_link": 6, "primary_link": 6, "secondary_link": 6,
              "tertiary_link": 6, "construction": 6.5, "proposed": 6.5}
def road_width(t):
    if t.get("width"):
        try: return round(float(re.sub(r"[^0-9.]", "", t["width"])), 1), "tag"
        except ValueError: pass
    if t.get("lanes"):
        try: return round(float(t["lanes"]) * 3.5, 1), "lanes"
        except ValueError: pass
    if t.get("railway"): return 4.5, "default"
    return ROAD_WIDTH.get(t.get("highway", ""), 6.0), "default"

def pip(lon, lat, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside

def main():
    force = "--force" in sys.argv
    counts, dropped_keys = {}, {}
    sidecar = {}
    raw = {}
    for layer, tmpl in LAYERS.items():
        raw[layer] = fetch(layer, tmpl, force)
        recs = []
        for el in raw[layer]:
            tags, dropped = strip_personal(el.get("tags", {}))
            for d in dropped: dropped_keys[d] = dropped_keys.get(d, 0) + 1
            rec = {"type": el["type"], "id": el["id"], "tags": tags}
            if el["type"] == "node": rec["lat"], rec["lon"] = el.get("lat"), el.get("lon")
            else: rec["rings"] = rings(el)
            recs.append(rec)
        sidecar[layer] = recs
    write_json(os.path.join(FULL, "osm_full_tags.json"),
               {"note": "Full OSM tags retained; personal keys stripped at bake. NOT shipped (outside site/).",
                "dropped_personal_keys": dropped_keys, "layers": sidecar})

    # buildings (OSM part; Microsoft fill merged by fetch_ms.py into buildings.json)
    buildings = []
    for el in raw["buildings"]:
        t, _ = strip_personal(el.get("tags", {}))
        h, h_src = building_height(t)
        for ring in rings(el):
            if len(ring) < 4: continue
            buildings.append({"p": polyline(ring), "h": h, "h_src": h_src,
                              "year": building_year(t), "name": t.get("name", ""),
                              "kind": t.get("building", "yes"), "addr": compose_addr(t),
                              "src": "osm", "src_id": f"{el['type']}/{el['id']}",
                              "area": round(area_m2(ring))})
    write_json(os.path.join(SITE_DATA, "buildings_osm.json"), buildings)
    counts["buildings_osm"] = len(buildings)
    counts["buildings_osm_named"] = sum(1 for b in buildings if b["name"])
    counts["buildings_osm_year"] = sum(1 for b in buildings if b["year"])

    roads, rail = [], 0
    for el in raw["roads"]:
        t, _ = strip_personal(el.get("tags", {}))
        w, w_src = road_width(t)
        cls = t.get("highway") or ("railway:" + t.get("railway", ""))
        if t.get("railway"): rail += 1
        for ring in rings(el):
            if len(ring) < 2: continue
            roads.append({"p": polyline(ring), "name": t.get("name", ""), "cls": cls,
                          "width": w, "w_src": w_src, "surface": t.get("surface", ""),
                          "src_id": f"{el['type']}/{el['id']}"})
    write_json(os.path.join(SITE_DATA, "roads.json"), roads)
    counts["roads"] = len(roads); counts["roads_rail"] = rail
    counts["roads_named"] = sum(1 for r in roads if r["name"])

    water, water_lines = [], 0
    for el in raw["water"]:
        t, _ = strip_personal(el.get("tags", {}))
        kind = t.get("natural") or t.get("waterway") or t.get("landuse") or "water"
        is_line = t.get("waterway") in ("river", "stream", "canal", "ditch", "drain")
        for ring in rings(el):
            if len(ring) < (2 if is_line else 4): continue
            water.append({"p": polyline(ring), "name": t.get("name", ""), "kind": kind,
                          "line": bool(is_line), "src_id": f"{el['type']}/{el['id']}",
                          "area": round(area_m2(ring)) if not is_line else 0})
            water_lines += bool(is_line)
    write_json(os.path.join(SITE_DATA, "water.json"), water)
    counts["water"] = len(water); counts["water_lines"] = water_lines
    counts["water_polygons"] = len(water) - water_lines
    counts["water_named"] = sum(1 for w in water if w["name"])

    addresses, seen_a = [], set()
    for el in raw["addresses"]:
        t, _ = strip_personal(el.get("tags", {}))
        a = compose_addr(t)
        if el["type"] == "node": lon, lat = el["lon"], el["lat"]
        else:
            rr = rings(el)
            if not rr: continue
            lon, lat = centroid(rr[0])
        x, z = xz(lon, lat)
        key = (a.lower(), round(x / 5), round(z / 5))
        if not a or key in seen_a: continue
        seen_a.add(key); addresses.append({"a": a, "x": x, "z": z})
    write_json(os.path.join(SITE_DATA, "addresses.json"), addresses)
    counts["addresses"] = len(addresses)

    pois, seen_p = [], set()
    for el in raw["pois"]:
        t, _ = strip_personal(el.get("tags", {}))
        kind = next((f"{k}:{t[k]}" for k in
                     ("amenity", "shop", "tourism", "office", "healthcare", "leisure",
                      "historic", "man_made", "power") if t.get(k)), "")
        if not kind: continue
        if el["type"] == "node": lon, lat = el["lon"], el["lat"]
        else:
            rr = rings(el)
            if not rr: continue
            lon, lat = centroid(rr[0])
        if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
            continue  # huge relation (state game area) centroid outside extent
        x, z = xz(lon, lat)
        key = (el["type"], el["id"])
        if key in seen_p: continue
        seen_p.add(key)
        pois.append({"n": t.get("name", ""), "x": x, "z": z, "kind": kind,
                     "addr": compose_addr(t), "src_id": f"{el['type']}/{el['id']}"})
    write_json(os.path.join(SITE_DATA, "pois.json"), pois)
    counts["pois"] = len(pois); counts["pois_named"] = sum(1 for p in pois if p["n"])

    places = []
    for el in raw["places"]:
        t, _ = strip_personal(el.get("tags", {}))
        x, z = xz(el["lon"], el["lat"])
        places.append({"n": t.get("name", ""), "x": x, "z": z, "kind": t.get("place", ""),
                       "lat": el["lat"], "lon": el["lon"], "population": t.get("population", ""),
                       "src_id": f"node/{el['id']}"})
    write_json(os.path.join(SITE_DATA, "places.json"), places)
    counts["places"] = len(places)

    # trees: OSM tree nodes (measured) + deterministic scatter in wood/forest/scrub
    # polygons (estimated, labelled in manifest). Step ~40 m woods, ~60 m scrub.
    trees, tree_nodes, woods = [], 0, []
    for el in raw["trees"]:
        t, _ = strip_personal(el.get("tags", {}))
        if el["type"] == "node":
            x, z = xz(el["lon"], el["lat"])
            s = 6.0
            for k in ("diameter_crown", "circumference"):
                if t.get(k):
                    try: s = round(float(re.sub(r"[^0-9.]", "", t[k])), 1)
                    except ValueError: pass
            trees.append([x, z, s]); tree_nodes += 1
        else:
            kind = t.get("natural") or t.get("landuse")
            for ring in rings(el):
                if len(ring) >= 4: woods.append((kind, ring))
    scatter = 0
    for kind, ring in woods:
        if kind == "orchard": continue
        step_m = 60 if kind == "scrub" else 40
        lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
        dlat = step_m / 111000.0; dlon = step_m / 82000.0
        lat = min(lats)
        while lat <= max(lats):
            lon = min(lons)
            while lon <= max(lons):
                hsh = int(hashlib.md5(f"{lon:.5f},{lat:.5f}".encode()).hexdigest()[:8], 16)
                jlon = lon + ((hsh % 100) / 100 - 0.5) * dlon * 0.7
                jlat = lat + (((hsh // 100) % 100) / 100 - 0.5) * dlat * 0.7
                if pip(jlon, jlat, ring):
                    x, z = xz(jlon, jlat)
                    trees.append([x, z, round(5 + (hsh % 60) / 10, 1)]); scatter += 1
                lon += dlon
            lat += dlat
        if len(trees) > 400000: break
    write_json(os.path.join(SITE_DATA, "trees.json"), trees)
    counts["trees"] = len(trees); counts["trees_osm_nodes"] = tree_nodes
    counts["trees_wood_scatter_estimated"] = scatter
    counts["wood_polygons"] = len(woods)
    counts["dropped_personal_keys"] = dropped_keys

    write_json(os.path.join(RAW, "osm_counts.json"), counts, compact=False)
    print(json.dumps(counts, indent=1))

if __name__ == "__main__":
    main()

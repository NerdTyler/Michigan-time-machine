#!/usr/bin/env python3
"""Expand OSM layers into the Kalamazoo County + Battle Creek rectangle.

the maintainer 2026-12-28: "add kalamazoo county" / "i want kalamazoo and battle
creek added". Append-only merge: existing v0.1.4 records are never
rewritten (origin/frame unchanged, so existing coordinates stay
identical); new elements dedupe by src_id (+ first point/length for
multi-ring relations). Tiles fully inside the old bbox are skipped;
overlap tiles refetch and dedupe. Personal keys stripped at bake;
full tags merged into full_fidelity/osm_full_tags.json (never shipped).
"""
import gzip, hashlib, json, os, sys, time
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, FULL, SITE_DATA, UA, xz, strip_personal, write_json
from fetch_osm import (LAYERS, MIRRORS, tiles, rings, centroid, polyline,
                       area_m2, compose_addr, building_height, building_year,
                       road_width, pip)

OLD = tuple(float(v) for v in os.environ["MITM_OLD_BBOX"].split(",")) if os.environ.get("MITM_OLD_BBOX") else (-85.72, 42.35, -85.20, 42.58)

def load(n, default=None):
    p = os.path.join(SITE_DATA, n)
    return json.load(open(p)) if os.path.exists(p) else default

def expand_tiles():
    out = []
    for t in tiles(4):  # S,W,N,E
        s, w, n, e = t
        if w >= OLD[0] and e <= OLD[2] and s >= OLD[1] and n <= OLD[3]:
            continue  # fully inside v0.1.4 extent, already baked
        out.append(t)
    return out

def fetch(layer, tmpl, tile_list):
    els, seen = {}, set()
    for ti, t in enumerate(tile_list):
        cache = os.path.join(RAW, f"osm_expand_{layer}_" +
                             "_".join(f"{v:.4f}" for v in t) + ".json.gz")
        if os.path.exists(cache):
            data = json.load(gzip.open(cache, "rt"))
        else:
            q = "[out:json][timeout:180];" + tmpl.format(
                b=",".join(f"{v:.6f}" for v in t))
            data = None
            for attempt in range(6):
                url = MIRRORS[attempt % len(MIRRORS)]
                try:
                    r = requests.post(url, data={"data": q}, headers=UA, timeout=240)
                    print(f"  {layer} tile{ti} {t} {url.split('/')[2]} -> "
                          f"{r.status_code} {len(r.content)}B", flush=True)
                    if r.status_code == 200:
                        data = r.json(); break
                except Exception as ex:
                    print(f"  {layer} tile{ti} ERR {str(ex)[:120]}", flush=True)
                time.sleep(8 * (attempt + 1))
            if data is None:
                raise RuntimeError(f"Overpass failed: {layer} tile {t}")
            os.makedirs(RAW, exist_ok=True)
            with gzip.open(cache, "wt") as f:
                json.dump(data, f)
            time.sleep(2)
        for el in data.get("elements", []):
            k = (el["type"], el["id"])
            if k not in seen:
                seen.add(k); els[k] = el
    print(f"{layer}: {len(els)} unique elements in expansion tiles", flush=True)
    return list(els.values())

def key_of(rec):
    p = rec["p"]
    return (rec.get("src_id"), tuple(p[0]), len(p))

def main():
    tile_list = expand_tiles()
    print(f"{len(tile_list)} expansion tiles (of 16), new bbox {BBOX}", flush=True)
    baseline = json.load(open(os.environ.get("MITM_BASELINE") or os.path.join(RAW, "baseline_v014.json")))
    counts, dropped_keys = {}, {}
    raw = {}
    sidecar_path = os.path.join(FULL, "osm_full_tags.json")
    sidecar = json.load(open(sidecar_path))
    for layer, tmpl in LAYERS.items():
        raw[layer] = fetch(layer, tmpl, tile_list)
        have = {(r["type"], r["id"]) for r in sidecar["layers"].get(layer, [])}
        added = 0
        for el in raw[layer]:
            if (el["type"], el["id"]) in have:
                continue
            tags, dropped = strip_personal(el.get("tags", {}))
            for d in dropped:
                dropped_keys[d] = dropped_keys.get(d, 0) + 1
            rec = {"type": el["type"], "id": el["id"], "tags": tags}
            if el["type"] == "node":
                rec["lat"], rec["lon"] = el.get("lat"), el.get("lon")
            else:
                rec["rings"] = rings(el)
            sidecar["layers"].setdefault(layer, []).append(rec)
            added += 1
        counts[f"sidecar_{layer}_added"] = added
    dk = sidecar.get("dropped_personal_keys", {})
    for k, v in dropped_keys.items():
        dk[k] = dk.get(k, 0) + v
    sidecar["dropped_personal_keys"] = dk
    write_json(sidecar_path, sidecar)
    counts["dropped_personal_keys_new"] = dropped_keys

    # buildings: append unseen OSM to buildings_osm.json + buildings.json
    bosm = load("buildings_osm.json"); ball = load("buildings.json")
    have = {key_of(b) for b in bosm}
    new_b = []
    for el in raw["buildings"]:
        t, _ = strip_personal(el.get("tags", {}))
        h, h_src = building_height(t)
        for ring in rings(el):
            if len(ring) < 4:
                continue
            rec = {"p": polyline(ring), "h": h, "h_src": h_src,
                   "year": building_year(t), "name": t.get("name", ""),
                   "kind": t.get("building", "yes"), "addr": compose_addr(t),
                   "src": "osm", "src_id": f"{el['type']}/{el['id']}",
                   "area": round(area_m2(ring))}
            if key_of(rec) in have:
                continue
            have.add(key_of(rec)); new_b.append(rec)
    counts["buildings_osm_before"] = len(bosm)
    bosm += new_b; ball += new_b
    write_json(os.path.join(SITE_DATA, "buildings_osm.json"), bosm)
    write_json(os.path.join(SITE_DATA, "buildings.json"), ball)
    counts["buildings_osm_added"] = len(new_b)
    counts["buildings_osm_after"] = len(bosm)
    counts["buildings_total_after_osm"] = len(ball)
    counts["buildings_osm_named"] = sum(1 for b in bosm if b["name"])
    counts["buildings_osm_year"] = sum(1 for b in bosm if b["year"])

    # roads + water
    for layer in ("roads", "water"):
        recs = load(f"{layer}.json")
        have = {key_of(r) for r in recs}
        added = []
        for el in raw[layer]:
            t, _ = strip_personal(el.get("tags", {}))
            if layer == "roads":
                w, w_src = road_width(t)
                cls = t.get("highway") or ("railway:" + t.get("railway", ""))
                for ring in rings(el):
                    if len(ring) < 2:
                        continue
                    rec = {"p": polyline(ring), "name": t.get("name", ""),
                           "cls": cls, "width": w, "w_src": w_src,
                           "surface": t.get("surface", ""),
                           "src_id": f"{el['type']}/{el['id']}"}
                    if key_of(rec) not in have:
                        have.add(key_of(rec)); added.append(rec)
            else:
                kind = t.get("natural") or t.get("waterway") or t.get("landuse") or "water"
                is_line = t.get("waterway") in ("river", "stream", "canal", "ditch", "drain")
                for ring in rings(el):
                    if len(ring) < (2 if is_line else 4):
                        continue
                    rec = {"p": polyline(ring), "name": t.get("name", ""),
                           "kind": kind, "line": bool(is_line),
                           "src_id": f"{el['type']}/{el['id']}",
                           "area": round(area_m2(ring)) if not is_line else 0}
                    if key_of(rec) not in have:
                        have.add(key_of(rec)); added.append(rec)
        counts[f"{layer}_before"] = len(recs)
        recs += added
        write_json(os.path.join(SITE_DATA, f"{layer}.json"), recs)
        counts[f"{layer}_added"] = len(added)
        counts[f"{layer}_after"] = len(recs)
        counts[f"{layer}_named"] = sum(1 for r in recs if r["name"])
        if layer == "roads":
            counts["roads_rail"] = sum(1 for r in recs
                                       if str(r["cls"]).startswith("railway"))

    # addresses (OSM): dedupe vs existing merged file
    addrs = load("addresses.json")
    seen_a = {(r["a"].lower().replace(".", ""), round(r["x"] / 25), round(r["z"] / 25))
              for r in addrs}
    added = []
    for el in raw["addresses"]:
        t, _ = strip_personal(el.get("tags", {}))
        a = compose_addr(t)
        if not a:
            continue
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        else:
            rr = rings(el)
            if not rr:
                continue
            lon, lat = centroid(rr[0])
        if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
            continue
        x, z = xz(lon, lat)
        key = (a.lower().replace(".", ""), round(x / 25), round(z / 25))
        if key in seen_a:
            continue
        seen_a.add(key); added.append({"a": a, "x": x, "z": z, "src": "osm"})
    counts["addresses_before"] = len(addrs)
    addrs += added
    write_json(os.path.join(SITE_DATA, "addresses.json"), addrs)
    counts["addresses_osm_added"] = len(added)
    counts["addresses_after"] = len(addrs)

    # POIs + places
    pois = load("pois.json")
    have = {p["src_id"] for p in pois}
    added = []
    for el in raw["pois"]:
        t, _ = strip_personal(el.get("tags", {}))
        kind = next((f"{k}:{t[k]}" for k in
                     ("amenity", "shop", "tourism", "office", "healthcare",
                      "leisure", "historic", "man_made", "power") if t.get(k)), "")
        if not kind or f"{el['type']}/{el['id']}" in have:
            continue
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        else:
            rr = rings(el)
            if not rr:
                continue
            lon, lat = centroid(rr[0])
        if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
            continue
        x, z = xz(lon, lat)
        have.add(f"{el['type']}/{el['id']}")
        added.append({"n": t.get("name", ""), "x": x, "z": z, "kind": kind,
                      "addr": compose_addr(t),
                      "src_id": f"{el['type']}/{el['id']}"})
    counts["pois_before"] = len(pois)
    pois += added
    write_json(os.path.join(SITE_DATA, "pois.json"), pois)
    counts["pois_added"] = len(added); counts["pois_after"] = len(pois)
    counts["pois_named"] = sum(1 for p in pois if p["n"])

    places = load("places.json")
    have = {p["src_id"] for p in places}
    added = []
    for el in raw["places"]:
        if f"node/{el['id']}" in have:
            continue
        if not (BBOX[0] <= el["lon"] <= BBOX[2] and BBOX[1] <= el["lat"] <= BBOX[3]):
            continue
        t, _ = strip_personal(el.get("tags", {}))
        x, z = xz(el["lon"], el["lat"])
        added.append({"n": t.get("name", ""), "x": x, "z": z,
                      "kind": t.get("place", ""), "lat": el["lat"],
                      "lon": el["lon"], "population": t.get("population", ""),
                      "src_id": f"node/{el['id']}"})
    counts["places_before"] = len(places)
    places += added
    write_json(os.path.join(SITE_DATA, "places.json"), places)
    counts["places_added"] = len(added); counts["places_after"] = len(places)
    counts["place_names"] = sorted(p["n"] for p in places if p["n"])

    # trees: unseen OSM nodes + scatter in unseen wood/scrub polygons,
    # scatter restricted outside the old bbox (old polygons already done)
    trees = load("trees.json")
    have_xy = {(round(x, 1), round(z, 1)) for x, z, s in trees}
    # sidecar tree-layer ids BEFORE this run's additions are not separable;
    # use polygon geometry dedupe via scatter point dedupe + old-bbox cut.
    added_nodes = added_scatter = 0
    import re
    woods = []
    for el in raw["trees"]:
        t, _ = strip_personal(el.get("tags", {}))
        if el["type"] == "node":
            x, z = xz(el["lon"], el["lat"])
            if (round(x, 1), round(z, 1)) in have_xy:
                continue
            s = 6.0
            for k in ("diameter_crown", "circumference"):
                if t.get(k):
                    try:
                        s = round(float(re.sub(r"[^0-9.]", "", t[k])), 1)
                    except ValueError:
                        pass
            trees.append([x, z, s]); have_xy.add((round(x, 1), round(z, 1)))
            added_nodes += 1
        else:
            kind = t.get("natural") or t.get("landuse")
            for ring in rings(el):
                if len(ring) >= 4:
                    woods.append((kind, ring))
    for kind, ring in woods:
        if kind == "orchard":
            continue
        step_m = 60 if kind == "scrub" else 40
        lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
        dlat = step_m / 111000.0; dlon = step_m / 82000.0
        lat = min(lats)
        while lat <= max(lats):
            lon = min(lons)
            while lon <= max(lons):
                if not (OLD[0] <= lon <= OLD[2] and OLD[1] <= lat <= OLD[3]):
                    hsh = int(hashlib.md5(f"{lon:.5f},{lat:.5f}".encode())
                              .hexdigest()[:8], 16)
                    jlon = lon + ((hsh % 100) / 100 - 0.5) * dlon * 0.7
                    jlat = lat + (((hsh // 100) % 100) / 100 - 0.5) * dlat * 0.7
                    if pip(jlon, jlat, ring):
                        x, z = xz(jlon, jlat)
                        if (round(x, 1), round(z, 1)) not in have_xy:
                            trees.append([x, z, round(5 + (hsh % 60) / 10, 1)])
                            have_xy.add((round(x, 1), round(z, 1)))
                            added_scatter += 1
                lon += dlon
            lat += dlat
    counts["trees_before"] = len(trees) - added_nodes - added_scatter
    write_json(os.path.join(SITE_DATA, "trees.json"), trees)
    counts["trees_nodes_added"] = added_nodes
    counts["trees_scatter_added"] = added_scatter
    counts["trees_after"] = len(trees)
    counts["wood_polygons_expansion_tiles"] = len(woods)

    # unchanged-coordinate proof vs v0.1.4 baseline sample
    ball2 = load("buildings.json"); roads2 = load("roads.json")
    addrs2 = load("addresses.json")
    smp = baseline["sample"]
    counts["baseline_sample_unchanged"] = (
        ball2[0] == smp["building_0"] and
        smp["building_mid"] in ball2[:baseline["counts"]["buildings"]] and
        roads2[0] == smp["road_0"] and addrs2[0] == smp["address_0"])
    assert counts["baseline_sample_unchanged"], "existing records changed!"

    write_json(os.path.join(RAW, "expand_osm_counts.json"), counts, compact=False)
    # refresh osm_counts totals for build_manifest
    oc = {}
    ocp = os.path.join(RAW, "osm_counts.json")
    if os.path.exists(ocp):
        oc = json.load(open(ocp))
    oc.update({k: counts[k] for k in
               ("buildings_osm_after", "buildings_osm_named", "buildings_osm_year",
                "roads_after", "roads_rail", "roads_named", "water_after",
                "water_named", "pois_after", "pois_named", "places_after")
               if k in counts})
    oc["buildings_osm"] = counts["buildings_osm_after"]
    oc["roads"] = counts["roads_after"]; oc["water"] = counts["water_after"]
    oc["pois"] = counts["pois_after"]; oc["places"] = counts["places_after"]
    write_json(ocp, oc, compact=False)
    print(json.dumps({k: v for k, v in counts.items() if k != "place_names"},
                     indent=1))
    print("places:", counts["place_names"])

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Water accuracy audit, Michigan Time Machine (the maintainer 2026-12-28).

Measures, from shipped data + DEM, how wrong the current renderer is:
site/index.html buildWater() draws every water polygon/line as a flat
ShapeGeometry at constant scene y=1.2. Scene y = NAVD88 m - 260
(dem loader: h = datum_m + v/10 - 260), so ALL water renders at
261.2 m NAVD88 regardless of the lake/river. Boat/swim in parity.js
likewise pin y=1.0/1.55/2.6.

For each shipped water record we estimate the true surface elevation
from the 40 m DEM (USGS 3DEP, hydro-flattened over lakes):
- polygons: median DEM over interior grid samples (point-in-polygon,
  40 m grid, capped) + shoreline vertex DEM percentiles;
- lines: DEM along vertices (min/median/max, end-to-end drop).
Error = 261.2 - estimated surface. Positive = water floats above
terrain; negative = buried under terrain.

Optional --fetch: completeness counts in the current bbox from
USGS NHD (hydro.nationalmap.gov), Census TIGERweb Hydro, and
USFWS NWI (fwspublicservices.wim.usgs.gov) ArcGIS count queries.
Counts only; no bulk download. Public-domain federal sources.

Output: water-proof/results.json + printed summary.
"""
import glob, json, math, os, statistics, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "site", "data")
RENDER_Y = 1.2
SCENE_OFFSET = 260.0
RENDER_ELEV = RENDER_Y + SCENE_OFFSET  # 261.2 m NAVD88
BBOX = [-85.78, 42.05, -85.12, 42.74]  # manifest bbox (Hastings incl.)


def load_dem():
    meta = json.load(open(os.path.join(DATA, "dem_web.json")))
    raw = open(os.path.join(DATA, meta["file"]), "rb").read()
    import struct
    u = struct.unpack("<%dH" % (len(raw) // 2), raw)
    h = [None if v == meta["nodata"] else meta["datum_m"] + v / 10.0 for v in u]
    return meta, h


def dem_at(meta, h, x, z):
    gx = (x - meta["x0"]) / meta["dx"] - 0.5
    gz = (z - meta["z0"]) / meta["dz"] - 0.5
    ix, iz = int(math.floor(gx)), int(math.floor(gz))
    fx, fz = gx - ix, gz - iz
    vals = []
    for dz in (0, 1):
        for dx in (0, 1):
            cx = min(max(ix + dx, 0), meta["nx"] - 1)
            cz = min(max(iz + dz, 0), meta["nz"] - 1)
            v = h[cz * meta["nx"] + cx]
            if v is None:
                return None
            w = (fx if dx else 1 - fx) * (fz if dz else 1 - fz)
            vals.append(v * w)
    return sum(vals)


def pct(vals, q):
    if not vals:
        return None
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, int(q * len(s))))]


def point_in(poly, x, z):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi = poly[i]; xj, zj = poly[j]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def interior_samples(meta, h, poly, cap=400):
    xs = [p[0] for p in poly]; zs = [p[1] for p in poly]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    step = 40.0
    nx = max(1, int((x1 - x0) / step)); nz = max(1, int((z1 - z0) / step))
    while nx * nz > 20000:
        step *= 1.5
        nx = max(1, int((x1 - x0) / step)); nz = max(1, int((z1 - z0) / step))
    out = []
    for i in range(nx + 1):
        for j in range(nz + 1):
            x = x0 + (i + 0.5) * step; z = z0 + (j + 0.5) * step
            if point_in(poly, x, z):
                v = dem_at(meta, h, x, z)
                if v is not None:
                    out.append(v)
                    if len(out) >= cap * 4:
                        return out
    return out


def load_water():
    recs = {}
    for f in glob.glob(os.path.join(DATA, "tiles", "water_*.json")):
        for r in json.load(open(f)):
            recs[(r.get("src_id"), tuple(r["p"][0]), len(r["p"]))] = r
    return list(recs.values())


def arcgis_count(base, layer, where="1=1"):
    geom = {"xmin": BBOX[0], "ymin": BBOX[1], "xmax": BBOX[2], "ymax": BBOX[3],
            "spatialReference": {"wkid": 4326}}
    q = urllib.parse.urlencode({
        "where": where, "geometry": json.dumps(geom),
        "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects",
        "returnCountOnly": "true", "f": "json"})
    req = urllib.request.Request(f"{base}/{layer}/query?{q}",
                                 headers={"User-Agent": "MichiganTimeMachine-water-audit/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if "count" not in d:
        raise RuntimeError(str(d)[:300])
    return d["count"]


def fetch_completeness():
    out = {}
    jobs = [
        ("nhd_waterbody_large", "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer", 12),
        ("nhd_flowline_large", "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer", 6),
        ("nhd_area_large", "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer", 9),
        ("nhd_point", "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer", 0),
        ("tiger_areal_hydro", "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer", 1),
        ("tiger_linear_hydro", "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer", 0),
        ("nwi_wetlands", "https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer", 0),
    ]
    for name, base, layer in jobs:
        try:
            out[name] = arcgis_count(base, layer)
            print(f"  {name}: {out[name]}")
        except Exception as e:  # named failure, never invented count
            out[name] = {"error": str(e)[:200]}
            print(f"  {name}: ERROR {e}")
    return out


def main():
    meta, h = load_dem()
    water = load_water()
    polys = [w for w in water if not w.get("line")]
    lines = [w for w in water if w.get("line")]
    print(f"shipped water: {len(water)} ({len(polys)} polygons, {len(lines)} lines), "
          f"named {sum(1 for w in water if w.get('name'))}")
    print(f"render elevation for ALL water: {RENDER_ELEV:.1f} m NAVD88 (scene y={RENDER_Y})")

    per_poly = []
    for w in polys:
        shore = [dem_at(meta, h, p[0], p[1]) for p in w["p"]]
        shore = [v for v in shore if v is not None]
        interior = interior_samples(meta, h, w["p"])
        if not interior and not shore:
            continue
        surf = statistics.median(interior) if interior else pct(shore, 0.1)
        per_poly.append({
            "name": w.get("name", ""), "kind": w.get("kind"), "area_m2": w.get("area", 0),
            "surface_est_m": round(surf, 2),
            "interior_p10": round(pct(interior, 0.1), 2) if interior else None,
            "interior_p90": round(pct(interior, 0.9), 2) if interior else None,
            "shore_p10": round(pct(shore, 0.1), 2) if shore else None,
            "shore_p50": round(pct(shore, 0.5), 2) if shore else None,
            "shore_p90": round(pct(shore, 0.9), 2) if shore else None,
            "render_error_m": round(RENDER_ELEV - surf, 2),
            "n_interior": len(interior),
        })

    errs = [p["render_error_m"] for p in per_poly]
    big = [p for p in per_poly if p["area_m2"] >= 10000]
    big_errs = [p["render_error_m"] for p in big]
    def band(vals, lo, hi):
        return sum(1 for v in vals if lo <= v < hi)
    summary = {
        "render_elev_m": RENDER_ELEV,
        "polygons_audited": len(per_poly),
        "error_median_m": round(statistics.median(errs), 2),
        "error_p10_m": round(pct(errs, 0.1), 2), "error_p90_m": round(pct(errs, 0.9), 2),
        "error_min_m": round(min(errs), 2), "error_max_m": round(max(errs), 2),
        "within_0.5m": band(errs, -0.5, 0.5),
        "floating_over_2m": sum(1 for v in errs if v > 2),
        "buried_under_2m": sum(1 for v in errs if v < -2),
        "big_polys_ge_1ha": len(big),
        "big_within_0.5m": band(big_errs, -0.5, 0.5),
        "big_floating_over_2m": sum(1 for v in big_errs if v > 2),
        "big_buried_under_2m": sum(1 for v in big_errs if v < -2),
        "area_km2": round(sum(p["area_m2"] for p in per_poly) / 1e6, 2),
    }
    print(json.dumps(summary, indent=1))

    # named bodies: aggregate polygons+lines by name
    named = {}
    for p in per_poly:
        if p["name"]:
            named.setdefault(p["name"], []).append(p)
    focus = ["Crooked Lake", "Wall Lake", "Gun Lake", "Gull Lake", "Long Lake",
             "Austin Lake", "West Lake", "Morris Lake", "Fine Lake", "Baw Beese Lake"]
    named_out = {}
    for name in focus:
        if name in named:
            ps = named[name]
            named_out[name] = {
                "polys": len(ps), "area_km2": round(sum(p["area_m2"] for p in ps) / 1e6, 3),
                "surface_est_m": [p["surface_est_m"] for p in ps],
                "render_error_m": [p["render_error_m"] for p in ps]}
            print(name, named_out[name])

    # lines: river/stream elevation range + drop
    line_stats = {}
    for w in lines:
        vals = [dem_at(meta, h, p[0], p[1]) for p in w["p"]]
        vals = [v for v in vals if v is not None]
        if not vals or not w.get("name"):
            continue
        d = line_stats.setdefault(w["name"], {"segs": 0, "min": 1e9, "max": -1e9, "len_m": 0.0})
        d["segs"] += 1; d["min"] = min(d["min"], min(vals)); d["max"] = max(d["max"], max(vals))
        d["len_m"] += sum(math.hypot(w["p"][i+1][0]-w["p"][i][0], w["p"][i+1][1]-w["p"][i][1])
                           for i in range(len(w["p"]) - 1))
    rivers = {}
    for name in ["Kalamazoo River", "Battle Creek", "Thornapple River", "Gun River",
                 "Portage River", "Rabbit River", "Coldwater River", "Augusta Creek"]:
        if name in line_stats:
            d = line_stats[name]
            rivers[name] = {"segs": d["segs"], "elev_min_m": round(d["min"], 1),
                            "elev_max_m": round(d["max"], 1),
                            "drop_m": round(d["max"] - d["min"], 1),
                            "len_km": round(d["len_m"] / 1000, 1),
                            "render_error_at_mouth_m": round(RENDER_ELEV - d["min"], 1),
                            "render_error_at_head_m": round(RENDER_ELEV - d["max"], 1)}
            print(name, rivers[name])

    # largest polygons table
    largest = sorted(per_poly, key=lambda p: -p["area_m2"])[:15]
    for p in largest:
        print(f"  largest: {p['name'] or '(unnamed)'} {p['area_m2']/1e6:.2f} km2 "
              f"surface~{p['surface_est_m']} m error {p['render_error_m']:+.1f} m")

    result = {"bbox": BBOX, "summary": summary, "named_lakes": named_out,
              "rivers": rivers, "largest": largest,
              "kinds": {}, "method": "DEM interior-median surface estimate vs constant render elev"}
    from collections import Counter
    result["kinds"] = dict(Counter((w.get("kind"), bool(w.get("line"))) for w in water))
    result["kinds"] = {f"{k[0]}/{'line' if k[1] else 'poly'}": v for k, v in result["kinds"].items()}

    if "--fetch" in sys.argv:
        print("completeness counts (bbox, live federal services):")
        result["completeness_counts"] = fetch_completeness()

    os.makedirs(os.path.join(ROOT, "water-proof"), exist_ok=True)
    out = os.path.join(ROOT, "water-proof", "results.json")
    json.dump(result, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Statewide Michigan Time Machine phase-1 data proofs (2026-12-28).

Representative-point proofs only, sequential small requests, cached under
../statewide-proof/cache/ (rerun = offline for cached tiles). Cap: this
script's fresh downloads are a few MB total (asserted < 100 MB).

1. DEM: USGS 3DEP ImageServer exportImage, F32 TIFF, EPSG:3857, ~2 km local
   square, 50x50 px (~40 m local posting). Tiepoint/scale registration
   asserted vs requested mercator extent (4326 exports expand an axis; see
   fetch_dem.py). Drape proof: vertices at 50 m local spacing, Y = bilinear
   DEM + 0.18 m, two independent bilinear implementations compared;
   max adjacent-vertex slope and max midpoint faceting deviation reported.
2. Aerial: USGSImageryOnly MapServer export (NAIP-based), 512 px ~2 km
   chunk per point; Michigan_NAIP_2014 epoch service (imagery.michigan.gov,
   same service family as site AERIAL_EPOCHS) at 2 points. Service metadata
   copyright/description fetched for vintage evidence; nothing invented.
3. Vector counts: Overpass count-only (out count;) in 2 km bbox per point:
   buildings (way+relation), highway ways, waterway ways + natural=water
   (way+relation), place nodes. One combined query, 4 count statements.
   Census TIGERweb incorporated-places count per bbox (layer discovered
   from service metadata).
4. Microsoft Global ML Building Footprints: no bulk download. Michigan
   z9 quadkeys covering the state bbox matched against the cached
   dataset-links.csv index (raw/ms_dataset_links.csv, 2026-02-03 release);
   tile count + summed Size column = statewide download size. Michigan
   building count is NOT published in the index -> unknown, sample method
   documented in RESULTS.md.

Writes ../statewide-proof/results.json. RESULTS.md is hand-written from it.
"""
import csv, io, json, math, os, re, sys, time
import numpy as np
import requests
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "statewide-proof")
CACHE = os.path.join(OUT, "cache")
UA = {"User-Agent": "MichiganTimeMachine/0.1 statewide-proof (open-data replica; contact via argutus.party)"}
R = 6378137.0
POINTS = [("Marquette", 46.543, -87.395), ("Detroit", 42.331, -83.046),
          ("Grand Rapids", 42.963, -85.668), ("Traverse City", 44.763, -85.620),
          ("Port Huron", 42.977, -82.427), ("Delton", 42.508, -85.489)]
SIDE_LOCAL = 2000.0
DOWNLOADED = [0]

def merc(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

def bbox_merc(lat, lon):
    """~2 km local square centred on point, as EPSG:3857 bbox."""
    side = SIDE_LOCAL / math.cos(math.radians(lat))
    cx, cy = merc(lon, lat)
    return [cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2], side

def fetch_cached(name, url, params=None, timeout=120, expect=None):
    """Sequential cached GET. Returns (content, status, latency_s, from_cache)."""
    path = os.path.join(CACHE, name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read(), 200, 0.0, True
    t0 = time.time()
    r = requests.get(url, params=params, headers=UA, timeout=timeout)
    lat = time.time() - t0
    DOWNLOADED[0] += len(r.content)
    assert DOWNLOADED[0] < 100_000_000, "download cap"
    ok = r.status_code == 200 and (expect is None or expect(r.content))
    print(f"  {name}: HTTP {r.status_code} {len(r.content)}B {lat:.1f}s", flush=True)
    if ok:
        open(path, "wb").write(r.content)
    time.sleep(1.0)  # rate-limit courtesy between fresh requests
    return r.content, r.status_code, round(lat, 2), False

def bilinear_scalar(a, fx, fy):
    """a[row, col], fx/fy fractional pixel-centre coords. NaN if any corner NaN."""
    ny, nx = a.shape
    fx = min(max(fx, 0.0), nx - 1.001); fy = min(max(fy, 0.0), ny - 1.001)
    x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
    v = [a[y0, x0], a[y0, x0 + 1], a[y0 + 1, x0], a[y0 + 1, x0 + 1]]
    if not all(math.isfinite(float(x)) for x in v):
        return float("nan")
    return float((v[0] * (1 - tx) + v[1] * tx) * (1 - ty) +
                 (v[2] * (1 - tx) + v[3] * tx) * ty)

def dem_proof(name, lat, lon):
    bb, side = bbox_merc(lat, lon)
    px = 50  # 2000 m local / 50 = ~40 m local posting
    content, status, latency, cached = fetch_cached(
        f"dem_{name.replace(' ', '_')}.tif",
        "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage",
        dict(bbox=",".join(f"{v:.2f}" for v in bb), bboxSR=3857, imageSR=3857,
             size=f"{px},{px}", format="tiff", pixelType="F32", noData=-9999, f="image"),
        expect=lambda c: c[:2] in (b"II", b"MM"))
    res = {"status": status, "bytes": len(content), "latency_s": latency, "cached": cached,
           "px": px, "local_posting_m": SIDE_LOCAL / px, "merc_side_m": round(side, 1)}
    if status != 200:
        res["error"] = content[:200].decode("utf-8", "replace"); return res
    im = Image.open(io.BytesIO(content))
    tie, scale = im.tag_v2.get(33922), im.tag_v2.get(33550)
    exp_scale = side / px
    res["image_size"] = list(im.size)
    res["tiepoint"] = [round(float(tie[3]), 2), round(float(tie[4]), 2)]
    res["requested_nw"] = [round(bb[0], 2), round(bb[3], 2)]
    res["scale_merc_m_per_px"] = [round(float(scale[0]), 3), round(float(scale[1]), 3)]
    res["expected_scale"] = round(exp_scale, 3)
    # registration assert: tiepoint within 1 px of requested NW, scale within 1%
    assert abs(tie[3] - bb[0]) < scale[0] and abs(tie[4] - bb[3]) < scale[1], f"{name} tiepoint drift"
    assert abs(scale[0] - exp_scale) / exp_scale < 0.01, f"{name} scale drift"
    res["registration"] = "PASS tiepoint<1px, scale<1%"
    a = np.array(im, dtype=np.float64)
    a[(a < -100) | (a > 1000)] = np.nan
    valid = np.isfinite(a)
    res.update(valid_pct=round(float(valid.mean() * 100), 2),
               min_m=round(float(np.nanmin(a)), 2), max_m=round(float(np.nanmax(a)), 2),
               mean_m=round(float(np.nanmean(a)), 2))
    # Drape: vertices every 50 m local over the 2 km square (41x41).
    # Local offset -> merc offset = local / cos(lat); -> fractional pixel centre.
    coslat = math.cos(math.radians(lat))
    verts, nan_v = [], 0
    for iz in range(41):
        row = []
        for ix in range(41):
            dx_local, dz_local = -1000 + 50 * ix, -1000 + 50 * iz  # dz south
            fx = (dx_local / coslat) / exp_scale + px / 2 - 0.5
            fy = (dz_local / coslat) / exp_scale + px / 2 - 0.5
            h = bilinear_scalar(a, fx, fy)
            if not math.isfinite(h):
                nan_v += 1
            row.append(h + 0.18)
        verts.append(row)
    v = np.array(verts)
    # independent check: numpy bilinear at same coords, assert Y == DEM+0.18
    max_dev = 0.0
    for iz in range(41):
        for ix in range(41):
            if not math.isfinite(v[iz, ix]):
                continue
            fx = ((-1000 + 50 * ix) / coslat) / exp_scale + px / 2 - 0.5
            fy = ((-1000 + 50 * iz) / coslat) / exp_scale + px / 2 - 0.5
            fx = min(max(fx, 0), px - 1.001); fy = min(max(fy, 0), px - 1.001)
            x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
            h2 = ((a[y0, x0] * (1 - tx) + a[y0, x0 + 1] * tx) * (1 - ty) +
                  (a[y0 + 1, x0] * (1 - tx) + a[y0 + 1, x0 + 1] * tx) * ty)
            max_dev = max(max_dev, abs(v[iz, ix] - (h2 + 0.18)))
    assert max_dev < 0.01, f"{name} drape deviation {max_dev}"
    # slope between adjacent vertices + midpoint faceting deviation
    slopes, facet = [], []
    for iz in range(41):
        for ix in range(41):
            for jz, jx in ((iz, ix + 1), (iz + 1, ix)):
                if jx > 40 or jz > 40 or not (math.isfinite(v[iz, ix]) and math.isfinite(v[jz, jx])):
                    continue
                slopes.append(abs(v[jz, jx] - v[iz, ix]) / 50.0)
                mx_local = -1000 + 25 * (ix + jx); mz_local = -1000 + 25 * (iz + jz)
                fx = (mx_local / coslat) / exp_scale + px / 2 - 0.5
                fy = (mz_local / coslat) / exp_scale + px / 2 - 0.5
                hm = bilinear_scalar(a, fx, fy)
                if math.isfinite(hm):
                    facet.append(abs((hm + 0.18) - (v[iz, ix] + v[jz, jx]) / 2))
    res["drape"] = {"vertices": "41x41 @50m", "nan_vertices": nan_v,
                    "offset_m": 0.18, "max_impl_deviation_m": round(max_dev, 6),
                    "assert": "PASS Y==bilinear+0.18 within 0.01m",
                    "max_adjacent_slope_pct": round(max(slopes) * 100, 2) if slopes else None,
                    "mean_adjacent_slope_pct": round(float(np.mean(slopes)) * 100, 2) if slopes else None,
                    "max_midpoint_facet_deviation_m": round(max(facet), 3) if facet else None}
    return res

def aerial_proof(name, lat, lon, service, url, tag):
    bb, side = bbox_merc(lat, lon)
    content, status, latency, cached = fetch_cached(
        f"aerial_{tag}_{name.replace(' ', '_')}.jpg", url,
        dict(bbox=",".join(f"{v:.2f}" for v in bb), bboxSR=3857, imageSR=3857,
             size="512,512", format="jpg", f="image"),
        expect=lambda c: c[:2] == b"\xff\xd8")
    res = {"service": service, "status": status, "bytes": len(content),
           "latency_s": latency, "cached": cached}
    if status == 200 and content[:2] == b"\xff\xd8":
        im = Image.open(io.BytesIO(content)); im.load()
        res["px"] = list(im.size); res["format"] = im.format
        res["local_m_per_px"] = round(SIDE_LOCAL / im.size[0], 2)
    else:
        res["error"] = content[:200].decode("utf-8", "replace")
    return res

def service_meta(name, url):
    content, status, latency, cached = fetch_cached(
        f"meta_{name}.json", url, dict(f="json"), timeout=60)
    res = {"status": status, "bytes": len(content)}
    try:
        d = json.loads(content)
        for k in ("copyrightText", "description", "serviceDescription", "name"):
            if d.get(k):
                res[k] = re.sub(r"<[^>]+>", " ", str(d[k]))[:400].strip()
        if d.get("layers"):
            res["layers"] = [{"id": l["id"], "name": l["name"]} for l in d["layers"]]
    except Exception as ex:
        res["error"] = str(ex)[:160]
    return res

def overpass_counts(name, lat, lon, half_m=1000):
    dlat = half_m / 111320.0
    dlon = half_m / (111320.0 * math.cos(math.radians(lat)))
    bb = f"{lat-dlat:.6f},{lon-dlon:.6f},{lat+dlat:.6f},{lon+dlon:.6f}"
    q = (f"[out:json][timeout:60];"
         f"(way[\"building\"]({bb});relation[\"building\"]({bb}););out count;"
         f"way[\"highway\"]({bb});out count;"
         f"(way[\"waterway\"]({bb});way[\"natural\"=\"water\"]({bb});relation[\"natural\"=\"water\"]({bb}););out count;"
         f"node[\"place\"]({bb});out count;")
    cache = os.path.join(CACHE, f"overpass_{name.replace(' ', '_')}_{half_m}.json")
    if os.path.exists(cache):
        content, status, latency, cached = open(cache, "rb").read(), 200, 0.0, True
    else:
        t0 = time.time()
        r = requests.post("https://overpass-api.de/api/interpreter",
                          data={"data": q}, headers=UA, timeout=180)
        latency = round(time.time() - t0, 2); content, status, cached = r.content, r.status_code, False
        DOWNLOADED[0] += len(content)
        print(f"  overpass {name}: HTTP {status} {len(content)}B {latency}s", flush=True)
        if status == 200:
            open(cache, "wb").write(content)
        time.sleep(2.0)
    res = {"status": status, "bytes": len(content), "latency_s": latency,
           "cached": cached, "bbox": bb, "half_m": half_m}
    if status != 200:
        res["error"] = content[:300].decode("utf-8", "replace"); return res
    counts = [int(e["tags"]["total"]) for e in json.loads(content).get("elements", [])
              if e.get("type") == "count"]
    res["counts_raw"] = counts
    if len(counts) == 4:
        res["counts"] = dict(zip(["buildings", "highway_ways", "water", "place_nodes"], counts))
    return res

def tiger_places(name, lat, lon, layer_id):
    dlat = 1000 / 111320.0; dlon = 1000 / (111320.0 * math.cos(math.radians(lat)))
    geom = json.dumps({"xmin": lon - dlon, "ymin": lat - dlat,
                       "xmax": lon + dlon, "ymax": lat + dlat,
                       "spatialReference": {"wkid": 4326}})
    content, status, latency, cached = fetch_cached(
        f"tiger_{name.replace(' ', '_')}.json",
        f"https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/{layer_id}/query",
        dict(where="1=1", geometry=geom, geometryType="esriGeometryEnvelope",
             inSR=4326, spatialRel="esriSpatialRelIntersects",
             returnCountOnly="true", f="json"), timeout=60)
    res = {"status": status, "bytes": len(content), "latency_s": latency, "cached": cached}
    try:
        d = json.loads(content)
        res["count"] = d.get("count")
        if "error" in d:
            res["error"] = str(d["error"])[:200]
    except Exception as ex:
        res["error"] = str(ex)[:160]
    return res

def quadkeys_mi(z=9):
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
    # Michigan bbox (Flight prior-art coverage, state-sources.md)
    x0, y1 = tile(-90.6, 41.6); x1, y0 = tile(-82.0, 47.3)
    return [qk(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

def parse_size(s):
    m = re.match(r"([\d.]+)\s*(KB|MB|GB|B)", s or "")
    if not m:
        return 0
    return float(m.group(1)) * {"B": 1, "KB": 1e3, "MB": 1e6, "GB": 1e9}[m.group(2)]

def microsoft_proof():
    qks = quadkeys_mi()
    links = os.path.join(ROOT, "raw", "ms_dataset_links.csv")
    res = {"quadkeys_covering_mi_bbox": len(qks), "index": "raw/ms_dataset_links.csv (cached 2026-12-27, 2026-02-03 release URLs)"}
    if not os.path.exists(links):
        res["error"] = "cached dataset-links.csv missing; not downloaded in this lane"
        return res
    rows = {}
    with open(links, newline="") as f:
        for row in csv.DictReader(f):
            if (row.get("QuadKey") or "") in qks and row.get("Location") == "UnitedStates":
                rows[row["QuadKey"]] = row
    res["us_tiles_matched"] = len(rows)
    res["tiles_missing"] = sorted(set(qks) - set(rows))
    res["summed_tile_bytes_approx"] = int(sum(parse_size(r.get("Size")) for r in rows.values()))
    res["upload_dates"] = sorted({r.get("UploadDate") for r in rows.values()})
    res["sample_quadkeys"] = sorted(rows)[:5]
    res["michigan_building_count"] = "unknown - not published in index (no per-tile count column)"
    return res

def main():
    os.makedirs(CACHE, exist_ok=True)
    out = {"date": "2026-12-28", "points": {}, "services": {}, "failures": []}
    print("== service metadata ==", flush=True)
    for nm, url in [
        ("3dep", "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"),
        ("imageryonly", "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer"),
        ("naipplus", "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer"),
        ("mi_naip_2014", "https://imagery.michigan.gov/server/rest/services/Michigan_NAIP_2014/ImageServer"),
        ("tigerweb_places", "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer"),
    ]:
        out["services"][nm] = service_meta(nm, url)
        print(nm, out["services"][nm].get("status"), flush=True)
    tiger_layer = None
    for l in out["services"]["tigerweb_places"].get("layers", []):
        if "Incorporated Places" in l["name"]:
            tiger_layer = l["id"]; break
    out["tiger_incorporated_places_layer"] = tiger_layer

    for name, lat, lon in POINTS:
        print(f"== {name} {lat},{lon} ==", flush=True)
        p = {"lat": lat, "lon": lon}
        p["dem"] = dem_proof(name, lat, lon)
        p["aerial_usgs"] = aerial_proof(
            name, lat, lon, "USGSImageryOnly",
            "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export",
            "usgs")
        if name in ("Detroit", "Delton"):
            p["aerial_mi_2014"] = aerial_proof(
                name, lat, lon, "Michigan_NAIP_2014",
                "https://imagery.michigan.gov/server/rest/services/Michigan_NAIP_2014/ImageServer/exportImage",
                "mi2014")
        p["overpass"] = overpass_counts(name, lat, lon)
        if p["overpass"]["status"] != 200 or "counts" not in p["overpass"]:
            out["failures"].append(f"Overpass {name} 2km: {p['overpass'].get('error', p['overpass']['status'])}")
            print(f"  retry smaller bbox {name}", flush=True)
            p["overpass_retry_1km"] = overpass_counts(name, lat, lon, half_m=500)
        if tiger_layer is not None:
            p["tiger_places"] = tiger_places(name, lat, lon, tiger_layer)
        out["points"][name] = p
        print(json.dumps(p, indent=1)[:1200], flush=True)

    print("== microsoft ==", flush=True)
    out["microsoft"] = microsoft_proof()
    out["fresh_download_bytes"] = DOWNLOADED[0]
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["microsoft"], indent=1))
    print("fresh downloads:", DOWNLOADED[0], "failures:", out["failures"])

if __name__ == "__main__":
    main()

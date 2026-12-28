#!/usr/bin/env python3
"""Measured audit of the shipped Michigan Time Machine tree (2026-12-28 lane).

Counts only for sensitive-pattern scans. No network. Writes
raw/audit-2026-12-28.json and prints a summary.
"""
import json, math, os, re, statistics, zipfile, gzip, hashlib
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site"); DATA = os.path.join(SITE, "data")
def load(n):
    with open(os.path.join(DATA, n)) as f: return json.load(f)
def pct(n, d): return round(100.0 * n / d, 2) if d else 0.0
def quantiles(vals):
    if not vals: return {}
    s = sorted(vals)
    q = lambda f: s[min(len(s) - 1, int(f * len(s)))]
    return {"min": s[0], "p10": q(.1), "median": statistics.median(s),
            "p90": q(.9), "p99": q(.99), "max": s[-1]}
def shoelace(p):
    a = 0.0
    for i in range(len(p)):
        x1, z1 = p[i]; x2, z2 = p[(i + 1) % len(p)]
        a += x1 * z2 - x2 * z1
    return a / 2.0
def centroid(p):
    return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
# frame: origin 42.465,-85.46; z south
M_LAT, M_LON = 111082.29, 82244.91
def lat_of(z): return 42.465 - z / M_LAT
def lon_of(x): return -85.46 + x / M_LON

out = {}
man = load("manifest.json"); b = load("buildings.json"); r = load("roads.json")
w = load("water.json"); a = load("addresses.json"); pois = load("pois.json")
places = load("places.json"); trees = load("trees.json"); lt = load("trees_listing.json")
ai = load("aerial-index.json")

# --- buildings ---
years = [x["year"] for x in b if x.get("year")]
areas = [abs(shoelace(x["p"])) for x in b]
hs = [x["h"] for x in b]
out["buildings"] = {
    "n": len(b), "src": Counter(x.get("src") for x in b),
    "named": sum(1 for x in b if x.get("name")),
    "with_addr": sum(1 for x in b if x.get("addr")),
    "year_known": len(years), "year_values": Counter(years),
    "kind_top": Counter(x.get("kind") for x in b).most_common(15),
    "h_src": Counter(x.get("h_src") for x in b),
    "height_m": quantiles(hs), "area_m2_shoelace": quantiles([round(v,1) for v in areas]),
    "area_lt5": sum(1 for v in areas if v < 5), "area_lt20": sum(1 for v in areas if v < 20),
    "area_gt5000": sum(1 for v in areas if v > 5000),
    "area_gt20000": sum(1 for v in areas if v > 20000),
    "h_le1": sum(1 for v in hs if v <= 1), "h_gt20": sum(1 for v in hs if v > 20),
    "h_gt40": sum(1 for v in hs if v > 40),
    "poly_pts": quantiles([len(x["p"]) for x in b]),
    "dup_src_id": len(b) - len({(x.get("src"), x.get("src_id")) for x in b if x.get("src_id")}),
    "facades": sum(1 for x in b if x.get("facade")),
    "facade_profiles": Counter((x.get("facade") or {}).get("profile") for x in b if x.get("facade")),
}
big = sorted(zip(areas, b), key=lambda t: -t[0])[:12]
out["buildings"]["largest"] = [{"area": round(ar), "h": x["h"], "name": x.get("name"),
    "kind": x.get("kind"), "src": x.get("src")} for ar, x in big]
# era visibility under CURRENT renderer logic (JS % semantics)
def js_mod(v, n):
    m = abs(v) % n
    return m if v >= 0 else -m
def visible_now(x, year):
    by = x.get("year")
    if by and by > year: return False
    if not by and year < 1950 and js_mod(x["p"][0][0] * 7 + x["p"][0][1] * 13, 10) < 7:
        return False
    return True
out["era_visible_current_renderer"] = {str(y): sum(1 for x in b if visible_now(x, y))
                                      for y in (1830, 1850, 1880, 1900, 1920, 1949, 1950, 2026)}

# --- addresses / southern strip ---
out["addresses"] = {"n": len(a), "src": Counter(x.get("src") for x in a),
    "dup_text": len(a) - len({x["a"].lower() for x in a})}
bands = {}
for lo in (42.35, 42.38, 42.40, 42.41, 42.42, 42.44, 42.46, 42.50):
    hi = lo + 0.02 if lo < 42.50 else 42.58
    bb = [x for x in b if lo <= lat_of(centroid(x["p"])[1]) < hi]
    aa = [x for x in a if lo <= lat_of(x["z"]) < hi]
    bands[f"{lo:.2f}-{hi:.2f}"] = {"buildings": len(bb), "addresses": len(aa),
        "addr_per_bldg": round(len(aa) / len(bb), 3) if bb else None,
        "addr_src": dict(Counter(x.get("src") for x in aa))}
out["lat_bands"] = bands
# Kalamazoo Co north boundary ~42.408 in this extent (Richland/Gull Lake strip);
# report several cutoffs so the hole is quantified, not asserted.
for cut in (42.40, 42.408, 42.41, 42.42):
    bb = [x for x in b if lat_of(centroid(x["p"])[1]) < cut]
    aa = [x for x in a if lat_of(x["z"]) < cut]
    out.setdefault("south_of", {})[str(cut)] = {
        "buildings": len(bb), "addresses": len(aa),
        "addr_src": dict(Counter(x.get("src") for x in aa)),
        "addr_per_bldg": round(len(aa) / len(bb), 3) if bb else None}
# buildings with no address point within 60 m (grid)
grid = defaultdict(list)
for x in a: grid[(int(x["x"] // 60), int(x["z"] // 60))].append(x)
def has_addr_near(cx, cz, rad=60):
    gx, gz = int(cx // 60), int(cz // 60)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for x in grid.get((gx + dx, gz + dz), []):
                if (x["x"] - cx) ** 2 + (x["z"] - cz) ** 2 <= rad * rad: return True
    return False
for label, filt in (("all", lambda la: True), ("south_42.408", lambda la: la < 42.408),
                    ("north_42.408", lambda la: la >= 42.408)):
    sel = [x for x in b if filt(lat_of(centroid(x["p"])[1]))]
    near = sum(1 for x in sel if has_addr_near(*centroid(x["p"])))
    out.setdefault("bldg_with_addr_within60m", {})[label] = {
        "buildings": len(sel), "with_addr_60m": near, "pct": pct(near, len(sel))}

# --- roads / water / pois ---
out["roads"] = {"n": len(r), "named": sum(1 for x in r if x.get("name")),
    "named_pct": pct(sum(1 for x in r if x.get("name")), len(r)),
    "cls_top": Counter(x["cls"] for x in r).most_common(12),
    "named_by_cls": {c: [sum(1 for x in r if x["cls"] == c and x.get("name")),
                         sum(1 for x in r if x["cls"] == c)]
                     for c, _ in Counter(x["cls"] for x in r).most_common(8)},
    "w_src": Counter(x.get("w_src") for x in r),
    "width_m": quantiles([x["width"] for x in r]),
    "rail": sum(1 for x in r if str(x["cls"]).startswith("railway"))}
out["water"] = {"n": len(w), "named": sum(1 for x in w if x.get("name")),
    "polygons": sum(1 for x in w if not x.get("line")),
    "lines": sum(1 for x in w if x.get("line")),
    "kind": Counter(x.get("kind") for x in w).most_common(10),
    "named_kinds": Counter(x.get("kind") for x in w if x.get("name")).most_common(10)}
out["pois"] = {"n": len(pois), "named": sum(1 for x in pois if x.get("n")),
    "kind_top": Counter(x.get("kind") for x in pois).most_common(20),
    "named_by_kind": {k: [sum(1 for x in pois if x.get("kind") == k and x.get("n")),
                          sum(1 for x in pois if x.get("kind") == k)]
                      for k, _ in Counter(x.get("kind") for x in pois).most_common(15)}}
out["places"] = {"n": len(places), "kinds": Counter(x.get("kind") for x in places)}

# --- trees vs buildings/water/roads (all trees, both files) ---
def pip(px, pz, poly):
    inside = False; n = len(poly); j = n - 1
    for i in range(n):
        xi, zi = poly[i]; xj, zj = poly[j]
        if ((zi > pz) != (zj > pz)) and (px < (xj - xi) * (pz - zi) / (zj - zi) + xi):
            inside = not inside
        j = i
    return inside
CELL = 100.0
bgrid = defaultdict(list)
for x in b:
    xs = [q[0] for q in x["p"]]; zs = [q[1] for q in x["p"]]
    for gx in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
        for gz in range(int(min(zs) // CELL), int(max(zs) // CELL) + 1):
            bgrid[(gx, gz)].append(x["p"])
wgrid = defaultdict(list)
for x in w:
    if x.get("line"): continue
    xs = [q[0] for q in x["p"]]; zs = [q[1] for q in x["p"]]
    if max(xs) - min(xs) > 8000 or max(zs) - min(zs) > 8000:  # huge lake: coarse cells
        step = 500.0
        for gx in range(int(min(xs) // step), int(max(xs) // step) + 1):
            for gz in range(int(min(zs) // step), int(max(zs) // step) + 1):
                wgrid[("big", gx, gz)].append(x["p"])
        continue
    for gx in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
        for gz in range(int(min(zs) // CELL), int(max(zs) // CELL) + 1):
            wgrid[(gx, gz)].append(x["p"])
rgrid = defaultdict(list)
for x in r:
    p = x["p"]; hw = (x.get("width") or 6) / 2
    for i in range(len(p) - 1):
        (x1, z1), (x2, z2) = p[i], p[i + 1]
        for gx in range(int((min(x1, x2) - hw - 2) // CELL), int((max(x1, x2) + hw + 2) // CELL) + 1):
            for gz in range(int((min(z1, z2) - hw - 2) // CELL), int((max(z1, z2) + hw + 2) // CELL) + 1):
                rgrid[(gx, gz)].append((x1, z1, x2, z2, hw))
def seg_dist(px, pz, x1, z1, x2, z2):
    dx, dz = x2 - x1, z2 - z1; L2 = dx * dx + dz * dz
    t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (pz - z1) * dz) / L2))
    return math.hypot(px - (x1 + t * dx), pz - (z1 + t * dz))
def tree_violations(tlist):
    vb = vw = vr = 0
    for tx, tz, _s in tlist:
        gx, gz = int(tx // CELL), int(tz // CELL)
        if any(pip(tx, tz, p) for p in bgrid.get((gx, gz), [])): vb += 1
        if any(pip(tx, tz, p) for p in wgrid.get((gx, gz), [])) or \
           any(pip(tx, tz, p) for p in wgrid.get(("big", int(tx // 500), int(tz // 500)), [])): vw += 1
        if any(seg_dist(tx, tz, x1, z1, x2, z2) < hw
               for x1, z1, x2, z2, hw in rgrid.get((gx, gz), [])): vr += 1
    return {"n": len(tlist), "in_building": vb, "in_water_polygon": vw, "in_road_width": vr}
out["trees"] = {"base": tree_violations(trees), "listing": tree_violations(lt)}
out["trees"]["crown_m"] = quantiles([x[2] for x in trees + lt])

# --- aerial ---
chunks = ai["chunks"]
out["aerial"] = {"chunks": len(chunks), "src": Counter(c.get("src") for c in chunks),
    "index_source_field": ai.get("source", "")[:400],
    "chunk_fields": sorted({k for c in chunks for k in c}),
    "bytes_on_disk": sum(os.path.getsize(os.path.join(DATA, c["file"])) for c in chunks),
    "manifest_bytes": man["counts"].get("aerial_bytes"),
    "rect_w": quantiles([c["w"] for c in chunks]), "rect_h": quantiles([c["h"] for c in chunks])}

# --- payload / shipped tree ---
def tree_files(base):
    for root, _d, names in os.walk(base):
        for nm in names:
            p = os.path.join(root, nm)
            yield os.path.relpath(p, base), p
files = list(tree_files(SITE))
out["site"] = {"files": len(files), "bytes": sum(os.path.getsize(p) for _r, p in files),
    "by_top": {k: sum(os.path.getsize(p) for rel, p in files if rel.split(os.sep)[0] == k)
               for k in sorted({rel.split(os.sep)[0] for rel, _p in files})}}
initial = ["index.html", "vendor/three.module.js", "data/manifest.json",
           "data/buildings.json", "data/roads.json", "data/water.json",
           "data/addresses.json", "data/pois.json", "data/trees.json",
           "data/trees_listing.json", "data/dem_web.json", "data/dem_web.bin",
           "data/landmarks.json", "data/address_ranges.json", "data/aerial-index.json"]
out["initial_load"] = {}
tot = gz = 0
for rel in initial:
    p = os.path.join(SITE, rel); raw = open(p, "rb").read()
    g = len(gzip.compress(raw, 6)); tot += len(raw); gz += g
    out["initial_load"][rel] = {"bytes": len(raw), "gzip6": g}
out["initial_load"]["TOTAL"] = {"bytes": tot, "gzip6": gz}
idx = open(os.path.join(SITE, "index.html")).read()
out["index_html"] = {"bytes": len(idx.encode()),
    "sha256": hashlib.sha256(idx.encode()).hexdigest(),
    "mentions_aerial": idx.lower().count("aerial"),
    "mentions_chunk_streamed": idx.lower().count("chunk-streamed"),
    "mentions_standalone": idx.lower().count("standalone"),
    "zip_anchor": ".zip" in idx, "innerhtml_uses": idx.count("innerHTML")}

# --- sensitive-pattern scan of exact shipped tree (counts only) ---
pats = {
 "personal_key": re.compile(r'"(owner|phone|email|mobile|fax|contact:[^"]*|ref_name|addr:owner)"\s*:', re.I),
 "abs_home_path": re.compile(r"/home/[a-z_][a-z0-9_-]*/"),
 "tailnet_100_64_127": re.compile(r"\b100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]+\.[0-9]+\b"),
 "lan_192_168": re.compile(r"\b192\.168\.[0-9]+\.[0-9]+\b"),
 "private_key": re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
 "nsec": re.compile(r"nsec1[0-9a-z]{20,}"),
 "token_word": re.compile(r'"(api[_-]?key|access[_-]?token|secret|password)"\s*:', re.I),
}
scan = {}
for rel, p in files:
    if rel.endswith((".jpg", ".bin", ".zip")): continue
    txt = open(p, errors="ignore").read()
    for name, pat in pats.items():
        n = len(pat.findall(txt))
        if n: scan.setdefault(name, {})[rel] = n
out["shipped_scan_counts_only"] = scan

# --- download zips ---
zips = {}
dl = os.path.join(SITE, "download")
for nm in sorted(os.listdir(dl)) if os.path.isdir(dl) else []:
    p = os.path.join(dl, nm)
    with zipfile.ZipFile(p) as z:
        names = z.namelist()
        readme = z.read("README.txt").decode(errors="ignore") if "README.txt" in names else ""
        zips[nm] = {"bytes": os.path.getsize(p),
            "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
            "entries": len(names),
            "has_download_dir_entries": sum(1 for x in names if x.startswith("download/")),
            "has_raw_or_full_fidelity": sum(1 for x in names if x.startswith(("raw/", "full_fidelity/"))),
            "aerial_entries": sum(1 for x in names if x.startswith("data/aerial/")),
            "readme": readme}
out["zips"] = zips
out["version_json"] = json.load(open(os.path.join(SITE, "version.json")))
out["manifest_counts"] = man["counts"]

def default(o):
    if isinstance(o, Counter): return dict(o)
    raise TypeError(str(type(o)))
os.makedirs(os.path.join(ROOT, "raw"), exist_ok=True)
with open(os.path.join(ROOT, "raw", "audit-2026-12-28.json"), "w") as f:
    json.dump(out, f, indent=1, default=default)
print(json.dumps(out, indent=1, default=default)[:14000])

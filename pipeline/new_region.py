#!/usr/bin/env python3
"""Create a Time Machine region from nothing: scaffold + plan + validate.

Wikipedia-model region creation (docs/wiki-regions.md). A person or
their agent runs this to turn a name + bbox (or town + radius) into a
complete region package skeleton matching the current manifest
schema, with pipeline config, REFERENCES.md, CHECKPOINT.md and a
contributor checklist. Baking then reuses the existing fetchers
parameterized by the scaffold config; this tool does not modify the
existing hardcoded pipeline (pipeline/common.py keeps the live
region's bbox/origin).

Usage:
  new_region.py plan     --name Hastings --lat 42.646 --lon -85.292 --radius-km 3
  new_region.py plan     --name Hastings --bbox -85.34,42.62,-85.25,42.67
  new_region.py scaffold --name Hastings --bbox W,S,E,N --out DIR [--force]
  new_region.py validate DIR
  new_region.py fetch-osm DIR [--layer places|buildings]   # small slice, counts only

Rules: open/free data only; personal data never ships; confidence
tiers never blended; peer review before publish; maintainer final
approver. See CONTRIBUTING.md (v1.2.0) and docs/wiki-regions.md.
"""
import argparse, datetime, json, math, os, re, sys

RULES_VERSION = "1.2.0"
SCHEMA_VERSION = 1
# Michigan rough envelope, for warnings only (regions may fringe out).
MI_ENVELOPE = (-90.5, 41.6, -82.0, 47.1)  # w, s, e, n


def m_per_deg(lat):
    r = math.radians(lat)
    lat_m = 111132.92 - 559.82 * math.cos(2 * r) + 1.175 * math.cos(4 * r)
    lon_m = 111412.84 * math.cos(r) - 93.5 * math.cos(3 * r)
    return lat_m, lon_m


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not s:
        raise ValueError(f"cannot slugify name {name!r}")
    return s


def bbox_from_center(lat, lon, radius_km):
    m_lat, m_lon = m_per_deg(lat)
    dlat = radius_km * 1000.0 / m_lat
    dlon = radius_km * 1000.0 / m_lon
    return (round(lon - dlon, 6), round(lat - dlat, 6),
            round(lon + dlon, 6), round(lat + dlat, 6))


def parse_bbox(text):
    parts = [float(v) for v in text.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox must be W,S,E,N")
    w, s, e, n = parts
    if not (w < e and s < n):
        raise ValueError(f"bbox not ordered W<S<E<N properly: {text}")
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise ValueError(f"bbox out of range: {text}")
    return (w, s, e, n)


def ms_quadkeys(bbox, z=9):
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
    x0, y1 = tile(bbox[0], bbox[1]); x1, y0 = tile(bbox[2], bbox[3])
    return [qk(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def plan(name, bbox):
    """Dry-run estimates. Counts are estimates, labelled as such."""
    w, s, e, n = bbox
    origin_lat = round((s + n) / 2, 6)
    origin_lon = round((w + e) / 2, 6)
    m_lat, m_lon = m_per_deg(origin_lat)
    width_m = (e - w) * m_lon
    height_m = (n - s) * m_lat
    warnings = []
    if not (MI_ENVELOPE[0] <= w and e <= MI_ENVELOPE[2]
            and MI_ENVELOPE[1] <= s and n <= MI_ENVELOPE[3]):
        warnings.append("bbox extends outside the Michigan envelope; "
                        "confirm this is intended (fringe is fine, a typo is not)")
    if width_m > 120_000 or height_m > 120_000:
        warnings.append("region larger than 120 km on a side: split into "
                        "bounded slices or expect a long bake (CONTRIBUTING s3)")
    aerial = math.ceil(width_m / 2000) * math.ceil(height_m / 2000)
    tiles = math.ceil(width_m / 4000) * math.ceil(height_m / 4000)
    return {
        "name": name, "slug": slugify(name), "bbox": list(bbox),
        "origin": {"lat": origin_lat, "lon": origin_lon},
        "frame": {"units": "local metres", "x": "east", "z": "south",
                  "m_per_deg_lat": round(m_lat, 2),
                  "m_per_deg_lon": round(m_lon, 2),
                  "projection": "equirectangular about origin"},
        "estimates": {
            "width_km": round(width_m / 1000, 2),
            "height_km": round(height_m / 1000, 2),
            "area_km2": round(width_m * height_m / 1e6, 1),
            "aerial_chunks_2km_1024px": aerial,
            "aerial_mb_estimate": round(aerial * 0.31, 1),
            "dem_grid_10m": [int(round(width_m / 10)), int(round(height_m / 10))],
            "dem_bin_mb_estimate": round(width_m / 10 * height_m / 10 * 2 / 1e6, 1),
            "vector_tiles_4km_per_layer": tiles,
            "microsoft_quadkeys_z9": ms_quadkeys(bbox),
            "osm_tiles_approx": max(1, math.ceil((e - w) / 0.13)) *
                                max(1, math.ceil((n - s) / 0.06)),
            "note": "estimates from bbox geometry only; real counts come "
                    "from the bake and are quoted from output, never from this plan",
        },
        "warnings": warnings,
        "rules_version": RULES_VERSION,
    }


def manifest_skeleton(p, towns=None):
    """Manifest matching the live schema keys, counts honestly zero."""
    return {
        "name": "Michigan Time Machine",
        "package": f"{p['slug']} region data package (scaffold, not baked)",
        "built": None,
        "bbox": p["bbox"],
        "origin": p["origin"],
        "frame": p["frame"],
        "counts": {"buildings": 0, "roads": 0, "water": 0, "addresses": 0,
                   "pois": 0, "places": 0, "trees_total": 0,
                   "aerial_chunks": 0, "landmarks": 0},
        "dem": None,
        "version": "0.0.0-scaffold",
        "era_model": {"note": "not baked; era model is stated at bake time, "
                              "estimated tier labelled, never blended"},
        "aerial": {"index": "aerial-index.json", "chunks": 0,
                   "chunk_px": 1024, "approx_local_m": 2000},
        "files": {},
        "format": {},
        "regions": {p["slug"]: {
            "name": p["name"], "status": "scaffolded, not baked",
            "bbox": p["bbox"], "origin": p["origin"],
            "anchors": {t: {"kind": "town"} for t in (towns or [p["name"]])}}},
        "statewide_frame": {
            "truth": "each region's lat/lon anchor + bbox",
            "recommendation": "place regions statewide in EPSG:3078 "
                              "(Michigan GeoRef) or by lat/lon anchor; "
                              "per-region local metre frames are for "
                              "rendering, never merge two regions' local "
                              "coordinates directly"},
        "sources": [],
        "personal_data": "personal keys stripped at bake; assert-clean "
                         "scan gates publish; full_fidelity/ and raw/ "
                         "never deploy",
        "rules_version": RULES_VERSION,
        "schema_version": SCHEMA_VERSION,
    }


REFERENCES_TEMPLATE = """# {name} region — sources and licences

Record every source as it is used: provider, dataset, vintage,
licence in writing, access date, personal-data fields present and
strip rule, attribution text. If you cannot state a source's
licence, you cannot ship its data (CONTRIBUTING s5).

Planned open sources (acquisition order, CONTRIBUTING s3):
- OpenStreetMap (ODbL) — buildings, roads/rail, water, addresses,
  POIs, places, trees/woods. Extract date: _record at fetch_.
- Microsoft Global ML Building Footprints (ODbL) — fill.
- USGS 3DEP DEM (public domain) — EPSG:3857 exports only, extents
  asserted (4326 exports silently stretch; see Delton checkpoint).
- USDA NAIP via USGS NAIPPlus / USGSImageryOnly (public domain) —
  aerial chunks, per-chunk source recorded, vintage sampled and
  labelled, never claimed per-chunk without evidence.
- Census TIGER/Line address ranges (CC0) — estimated interpolation,
  labelled estimated.
- Library of Congress Sanborn / topo, state/county open GIS,
  municipal open data — as found, licence stated per source.

## Sources actually used
_None yet — scaffold only._
"""

CHECKPOINT_TEMPLATE = """# {name} region — CHECKPOINT

Status: scaffolded {date}, not baked. Rules v{rules}
(CONTRIBUTING.md). Lifecycle: proposed -> scaffolded -> baked ->
validated -> reviewed -> published -> maintained
(docs/wiki-regions.md).

## Extent / frame
- Bbox lon {w}..{e}, lat {s}..{n} (~{width} x {height} km).
- Origin lat {olat}, lon {olon}; local metres, x east, z south.
- Statewide truth = bbox + lat/lon anchor; never merge local frames.

## Counts
All zero — scaffold only. Quote counts from bake output, never
from the plan estimates.

## Known gaps
Everything. Year-built, address coverage, aerial vintage, and
landmark research are stated honestly at bake time.

## Next gate
Maintainer scope approval, then bake (CONTRIBUTING s3), validate,
peer review, publish. Nothing is sent to a museum until the
maintainer says so.
"""

CHECKLIST_TEMPLATE = """# {name} region — contributor checklist

- [ ] Region claim filed (CONTRIBUTING s13 template) and scope
      approved by maintainer.
- [ ] Sources gathered open/free only; licences in REFERENCES.md.
- [ ] Bake: OSM, Microsoft fill, DEM (EPSG:3857, extents asserted),
      aerial chunks (per-chunk source), TIGER ranges labelled
      estimated. Raw + full_fidelity outside site/, never deployed.
- [ ] Personal keys stripped at bake; assert-clean scan = 0.
- [ ] Counts per layer from output; registration at control points;
      honest gaps stated (year-built %, address %, aerial vintage).
- [ ] Confidence tiers documented/bracketed/estimated counted
      separately, never blended. Local knowledge = oral-history
      tier, named contributor, basis stated.
- [ ] Private-home boundary: no address-identifiable interiors.
- [ ] Checkpoint updated; peer review by a second reader.
- [ ] Publish: registry entry, version bump, download repackage,
      live verification by content/hash. Maintainer final approver.
"""

VALIDATE_SCRIPT = '''#!/usr/bin/env python3
"""Validate this region scaffold. Run: python3 validate_region.py [dir]"""
import json, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
fails = []
def check(cond, msg):
    print(("OK  " if cond else "FAIL"), msg)
    if not cond: fails.append(msg)
cfg = json.load(open(os.path.join(root, "region.json")))
man = json.load(open(os.path.join(root, "site", "data", "manifest.json")))
check(man["bbox"] == cfg["bbox"], f"manifest bbox {man['bbox']} == config")
check(man["origin"] == cfg["origin"], "manifest origin == config")
check(cfg["slug"] in man["regions"], "region present in manifest registry")
check(man["regions"][cfg["slug"]]["bbox"] == cfg["bbox"], "registry bbox == config")
for f in ("REFERENCES.md", "CHECKPOINT.md", "CONTRIBUTOR-CHECKLIST.md"):
    check(os.path.exists(os.path.join(root, f)), f"{f} present")
status = man["regions"][cfg["slug"]].get("status", "")
check(bool(status), f"region status stated: {status!r}")
print("RESULT:", "ALL OK" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
'''


def scaffold(name, bbox, out, towns=None, force=False):
    p = plan(name, bbox)
    if os.path.exists(out) and os.listdir(out) and not force:
        raise SystemExit(f"{out} exists and is not empty (use --force to overwrite scaffold files)")
    os.makedirs(os.path.join(out, "site", "data"), exist_ok=True)
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    os.makedirs(os.path.join(out, "full_fidelity"), exist_ok=True)
    os.makedirs(os.path.join(out, "proposals"), exist_ok=True)
    cfg = {"name": name, "slug": p["slug"], "bbox": p["bbox"],
           "origin": p["origin"], "frame": p["frame"],
           "towns": towns or [name], "status": "scaffolded",
           "rules_version": RULES_VERSION, "schema_version": SCHEMA_VERSION,
           "pipeline": {"osm_tiles_approx": p["estimates"]["osm_tiles_approx"],
                        "microsoft_quadkeys_z9": p["estimates"]["microsoft_quadkeys_z9"],
                        "aerial_chunk_local_m": 2000, "aerial_chunk_px": 1024,
                        "dem_dx_m": 10, "vector_tile_m": 4000},
           "estimates": p["estimates"]}
    def write(rel, text):
        path = os.path.join(out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return path
    write("region.json", json.dumps(cfg, indent=1) + "\n")
    write("site/data/manifest.json",
          json.dumps(manifest_skeleton(p, towns), indent=1) + "\n")
    today = datetime.date.today().isoformat()
    write("REFERENCES.md", REFERENCES_TEMPLATE.format(name=name))
    write("CHECKPOINT.md", CHECKPOINT_TEMPLATE.format(
        name=name, date=today, rules=RULES_VERSION,
        w=bbox[0], e=bbox[2], s=bbox[1], n=bbox[3],
        width=p["estimates"]["width_km"], height=p["estimates"]["height_km"],
        olat=p["origin"]["lat"], olon=p["origin"]["lon"]))
    write("CONTRIBUTOR-CHECKLIST.md", CHECKLIST_TEMPLATE.format(name=name))
    write("validate_region.py", VALIDATE_SCRIPT)
    write("proposals/README.md",
          "# Improvement proposals\n\nDrop proposal JSON here (schema: "
          "`pipeline/proposal_schema.json` in the Michigan Time Machine "
          "repo), or submit signed via Nostr. Proposals enter review; "
          "nothing publishes itself. See docs/wiki-regions.md.\n")
    write("raw/.gitkeep", "")
    write("full_fidelity/.gitkeep", "")
    return p


def validate_scaffold(out):
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(out, "validate_region.py"), out],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.stderr:
        sys.stderr.write(r.stderr)
    return r.returncode


OSM_LAYERS = {
    "places": '(node["place"]({b}););out body;',
    "buildings": '(way["building"]({b});relation["building"]({b}););out geom;',
}
MIRRORS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter"]


def fetch_osm_slice(out, layer):
    """One small Overpass slice for the scaffold bbox; counts + names only.

    Proof-of-pipeline, not a bake: stores counts (and place names) in
    raw/osm_slice_<layer>.json. Respect rate limits: one query, one
    retry on the second mirror, then stop and report.
    """
    import requests
    cfg = json.load(open(os.path.join(out, "region.json")))
    w, s, e, n = cfg["bbox"]
    q = "[out:json][timeout:120];" + OSM_LAYERS[layer].format(
        b=f"{s:.6f},{w:.6f},{n:.6f},{e:.6f}")
    ua = {"User-Agent": "MichiganTimeMachine/new-region (open-data replica; argutus.party)"}
    data, last = None, None
    for url in MIRRORS:
        try:
            r = requests.post(url, data={"data": q}, headers=ua, timeout=180)
            print(f"{layer} {url.split('/')[2]} -> {r.status_code} {len(r.content)}B")
            if r.status_code == 200:
                data = r.json(); break
            last = f"HTTP {r.status_code}"
        except Exception as ex:  # noqa: BLE001 - report, do not grind
            last = str(ex)[:160]
            print(f"{layer} ERR {last}")
    if data is None:
        raise SystemExit(f"Overpass slice failed ({last}); not retrying further")
    els = data.get("elements", [])
    result = {"layer": layer, "bbox": cfg["bbox"], "count": len(els),
              "fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "source": "OpenStreetMap via Overpass (ODbL)"}
    if layer == "places":
        result["places"] = sorted(
            (el.get("tags", {}).get("name"), el.get("tags", {}).get("place"))
            for el in els if el.get("tags", {}).get("name"))
    path = os.path.join(out, "raw", f"osm_slice_{layer}.json")
    with open(path, "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("plan", "scaffold"):
        sp = sub.add_parser(cmd)
        sp.add_argument("--name", required=True)
        sp.add_argument("--bbox", help="W,S,E,N")
        sp.add_argument("--lat", type=float)
        sp.add_argument("--lon", type=float)
        sp.add_argument("--radius-km", type=float, default=5.0)
        sp.add_argument("--towns", help="comma-separated anchor towns")
        if cmd == "scaffold":
            sp.add_argument("--out", required=True)
            sp.add_argument("--force", action="store_true")
    vp = sub.add_parser("validate"); vp.add_argument("dir")
    fp = sub.add_parser("fetch-osm"); fp.add_argument("dir")
    fp.add_argument("--layer", choices=sorted(OSM_LAYERS), default="places")
    args = ap.parse_args(argv)

    if args.cmd in ("plan", "scaffold"):
        if args.bbox:
            bbox = parse_bbox(args.bbox)
        elif args.lat is not None and args.lon is not None:
            bbox = bbox_from_center(args.lat, args.lon, args.radius_km)
        else:
            ap.error("give --bbox or --lat/--lon/--radius-km")
        towns = [t.strip() for t in args.towns.split(",")] if args.towns else None
        if args.cmd == "plan":
            print(json.dumps(plan(args.name, bbox), indent=1))
        else:
            p = scaffold(args.name, bbox, args.out, towns, args.force)
            print(f"scaffolded {args.name} ({p['slug']}) at {args.out}")
            print(json.dumps(p["estimates"], indent=1))
            for w in p["warnings"]:
                print("WARNING:", w)
            return validate_scaffold(args.out)
    elif args.cmd == "validate":
        return validate_scaffold(args.dir)
    elif args.cmd == "fetch-osm":
        fetch_osm_slice(args.dir, args.layer)
    return 0


if __name__ == "__main__":
    sys.exit(main())

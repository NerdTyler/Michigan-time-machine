#!/usr/bin/env python3
"""W1 water elevation bake for existing detail region (the maintainer 2026-12-28
water accuracy; folds into bottom-up band ship 2026-12-29).
Adds elev_m/elev_src (polygon), elev_profile/width_m (lines), kind2
to every water tile record. DEM-median estimated tier, labelled.
Audit: share of polygons whose render elevation now equals estimated
surface (by construction) + flatness stats; named lakes printed."""
import glob, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from water_audit import load_dem, dem_at, interior_samples, pct
from water_surface import polygon_surface, line_profile, WIDTH_BY_KIND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "site", "data")

def main():
    meta, h = load_dem()
    cache = {}
    stats = {"poly": 0, "line": 0, "poly_elev": 0, "flat_le_0.5": 0,
             "named": {}}
    for f in sorted(glob.glob(os.path.join(DATA, "tiles", "water_*.json"))):
        recs = json.load(open(f))
        for r in recs:
            key = (r.get("src_id"), tuple(r["p"][0]), len(r["p"]))
            if key in cache:
                r.update(cache[key]); continue
            kind = r.get("kind", "water")
            if r.get("line"):
                prof = line_profile(meta, h, r["p"])
                upd = {"elev_profile": [round(v, 1) for v in prof],
                       "elev_m": round(statistics.median(prof), 1) if prof else None,
                       "elev_src": "dem-estimated",
                       "width_m": WIDTH_BY_KIND.get(kind, 4.0),
                       "kind2": kind}
                stats["line"] += 1
            else:
                elev, flat, n = polygon_surface(meta, h, r["p"])
                upd = {"elev_m": round(elev, 1) if elev is not None else None,
                       "elev_src": "dem-estimated",
                       "kind2": "reservoir" if kind in ("reservoir", "basin")
                                else "lake"}
                stats["poly"] += 1
                if elev is not None:
                    stats["poly_elev"] += 1
                    if flat is not None and flat <= 0.5:
                        stats["flat_le_0.5"] += 1
                if r.get("name") in ("Crooked Lake", "Wall Lake", "Gun Lake",
                                     "Gull Lake", "Morrow Lake", "Fine Lake"):
                    stats["named"][r["name"]] = upd["elev_m"]
            cache[key] = upd
            r.update(upd)
        json.dump(recs, open(f, "w"), separators=(",", ":"))
    # dedupe note: tile records repeat across tiles; stats count uniques
    uniq_poly = sum(1 for v in cache.values() if "elev_profile" not in v)
    print(json.dumps(stats, indent=1))
    print("unique records", len(cache), "unique polygons", uniq_poly)
    json.dump(stats, open(os.path.join(ROOT, "raw", "water_elev_counts.json"), "w"), indent=1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Update staged manifest for Hastings expansion v0.9.0 from actual
stage files + hastings counts. Existing manifest fields preserved."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SITE_DATA, RAW, write_json

def load(p, d=None):
    return json.load(open(p)) if os.path.exists(p) else (d or {})

def main():
    man = load(os.path.join(SITE_DATA, "manifest.json"))
    c = man["counts"]
    osm = load(os.path.join(RAW, "hastings_osm_counts.json"))
    ms = load(os.path.join(RAW, "hastings_ms_counts.json"))
    barry = load(os.path.join(RAW, "hastings_barry_counts.json"))
    addr = load(os.path.join(RAW, "hastings_address_counts.json"))
    tiger = load(os.path.join(RAW, "hastings_tiger_counts.json"))
    par = load(os.path.join(RAW, "hastings_parity_counts.json"))
    lm = load(os.path.join(RAW, "hastings_landmarks_counts.json"))
    fix = load(os.path.join(RAW, "hastings_fix_trees_counts.json"))
    # facades counts file overwritten by signage run order; recompute from stage
    buildings = load(os.path.join(SITE_DATA, "buildings.json"), [])
    tiles_idx = load(os.path.join(SITE_DATA, "tiles", "index.json"))
    par_counts = load(os.path.join(RAW, "hastings_parity_counts.json"))
    places = load(os.path.join(SITE_DATA, "places.json"), [])
    pois = load(os.path.join(SITE_DATA, "pois.json"), [])
    addresses = load(os.path.join(SITE_DATA, "addresses.json"), [])
    ranges = load(os.path.join(SITE_DATA, "address_ranges.json"), [])
    trees = load(os.path.join(SITE_DATA, "trees.json"), [])
    trees_l = load(os.path.join(SITE_DATA, "trees_listing.json"), [])
    signage = load(os.path.join(SITE_DATA, "signage.json"))
    weather = load(os.path.join(SITE_DATA, "weather.json"))
    labels = load(os.path.join(SITE_DATA, "labels.json"))
    tours = load(os.path.join(SITE_DATA, "tours.json"))
    heroes = load(os.path.join(SITE_DATA, "heroes.json"))
    ai = load(os.path.join(SITE_DATA, "aerial-index.json"))
    dem = load(os.path.join(SITE_DATA, "dem.json"))
    facades = par_counts.get("facades_total") or sum(1 for b in buildings if b.get("facade"))
    c.update({
        "buildings": tiles_idx["layers"]["buildings"]["count"], "buildings_total": tiles_idx["layers"]["buildings"]["count"],
        "buildings_osm": osm["buildings_osm_after"],
        "buildings_osm_after": osm["buildings_osm_after"],
        "buildings_osm_named": osm["buildings_osm_named"],
        "buildings_osm_year": osm["buildings_osm_year"],
        "buildings_year_known": osm["buildings_osm_year"],
        "buildings_microsoft_fill": 148091 + ms["microsoft_fill_added"],
        "microsoft_height_tagged_fill": 137335 + ms["microsoft_height_tagged_added"],
        "roads": osm["roads_after"], "roads_after": osm["roads_after"],
        "roads_rail": osm["roads_rail"], "roads_named": osm["roads_named"],
        "water": osm["water_after"], "water_after": osm["water_after"],
        "water_named": osm["water_named"],
        "addresses": len(addresses), "merged_total": len(addresses),
        "address_ranges_tiger": len(ranges), "tiger_ranges": len(ranges),
        "pois": len(pois), "pois_after": len(pois), "pois_named": osm["pois_named"],
        "places": len(places), "places_after": len(places),
        "place_names": osm["place_names"],
        "trees": tiles_idx["layers"]["trees"]["count"], "trees_after": tiles_idx["layers"]["trees"]["count"],
        "trees_listing_estimated": tiles_idx["layers"]["trees_listing"]["count"],
        "trees_total": tiles_idx["layers"]["trees"]["count"] + tiles_idx["layers"]["trees_listing"]["count"],
        "trees_removed_hastings": fix.get("trees_removed"),
        "facade_total": facades, "facades_estimated": facades,
        "facades_listing_estimated": facades,
        "landmarks": lm["landmarks_total"], "documented": lm["documented"],
        "bracketed": lm["bracketed"], "estimated": lm["estimated"],
        "estimated_box": lm["estimated_box"],
        "exhibit_labels": len(labels["labels"]),
        "content_labels": sum(1 for l in labels["labels"] if l.get("category") in ("interior", "statue", "event")),
        "tours": len(tours["tours"]),
        "hero_placements": len(heroes["placements"]),
        "signage_nodes": signage["total"],
        "weather_stations": len(weather["stations"]),
        "aerial_chunks": ai["count"], "aerial_planned": ai["planned"],
        "aerial_missing": max(0, ai["planned"] - ai["count"]),
        "aerial_failed": len(ai.get("failed", [])),
        "aerial_bytes": ai["total_bytes"], "aerial_sources": ai["sources"],
        "dem_web_nx": fix.get("dem_web_nx"), "dem_web_nz": fix.get("dem_web_nz"),
        "dem_web_bytes": fix.get("dem_web_bytes"),
        "hastings_expansion": {
            "bbox_before": [-85.78, 42.05, -85.12, 42.58],
            "bbox_after": [-85.78, 42.05, -85.12, 42.74],
            "osm": {k: osm[k] for k in ("buildings_osm_added", "roads_added", "water_added",
                    "addresses_osm_added", "pois_added", "places_added",
                    "trees_nodes_added", "trees_scatter_added", "baseline_sample_unchanged")},
            "microsoft_fill_added": ms["microsoft_fill_added"],
            "barry_outlines_added": barry["barry_added"],
            "county_address_points_added": addr["added_by_src"],
            "tiger_fringe_counties_zero_in_bbox": ["26081", "26067", "26045"],
            "signage_added": par.get("signage_added"),
            "landmarks_added": lm["landmarks_added"],
            "transit": "Barry County Transit demand-response, no bus stops (agency FAQ accessed 2026-12-28); no GTFS stop layer invented",
            "nashville": "western fringe only inside bbox east edge -85.12; village centre east of bbox, labelled fringe",
        },
    })
    man["package"] = ("delton-kalamazoo-battle-creek-hastings data package (Delton/Prairieville/"
        "Banfield/Plainwell + Kalamazoo County + City of Battle Creek + Hastings/Middleville "
        "north strip; rectangle includes neighbouring-county fringes, Nashville western fringe only)")
    man["built"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    man["bbox"] = [-85.78, 42.05, -85.12, 42.74]
    man["version"] = "0.9.0"
    man["dem"] = {k: dem.get(k) for k in ("nx", "nz", "x0", "z0", "dx", "dz", "min_m", "max_m", "valid_pct")}
    man["era_model"]["building_year_known"] = osm["buildings_osm_year"]
    man["aerial"]["chunks"] = ai["count"]
    man["aerial"]["sources"] = ai["sources"]
    anchors = man["regions"]["delton"]["anchors"]
    for p in places:
        if p["n"] in ("Hastings", "Middleville", "Woodland", "Wayland") and \
           p["kind"] in ("village", "hamlet", "town", "city"):
            anchors[p["n"]] = {"lat": p["lat"], "lon": p["lon"], "kind": p["kind"]}
    man["regions"]["delton"]["name"] = ("Delton / Prairieville / Banfield / Plainwell + "
        "Kalamazoo County + Battle Creek + Hastings / Middleville")
    man["regions"]["delton"]["bbox"] = man["bbox"]
    man["regions"]["delton"]["anchors"] = anchors
    # file sizes (non-aerial, non-tile)
    files = {}
    for root, _, names in os.walk(SITE_DATA):
        for nm in sorted(names):
            p = os.path.join(root, nm)
            rel = os.path.relpath(p, SITE_DATA)
            if rel.startswith("aerial/") or (rel.startswith("tiles/") and rel != "tiles/index.json"):
                continue
            if os.path.islink(p):
                continue
            files[rel] = os.path.getsize(p)
    man["files"] = files
    write_json(os.path.join(SITE_DATA, "manifest.json"), man, compact=False)
    print(json.dumps({k: c[k] for k in ("buildings", "roads", "water", "addresses",
        "pois", "places", "trees_total", "facades_estimated", "landmarks",
        "exhibit_labels", "aerial_chunks", "signage_nodes", "weather_stations")}, indent=1))
    print("anchors", {k: anchors[k] for k in anchors if k in ("Hastings", "Middleville", "Woodland", "Wayland")})

if __name__ == "__main__":
    main()

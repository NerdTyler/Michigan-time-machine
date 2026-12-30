#!/usr/bin/env python3
"""Build site/data/manifest.json for Michigan Time Machine.

Regions: Delton (this pipeline, baked here) + Port Huron (referenced/synced
from the Port Huron Time Machine package, NOT rebaked or copied). Rerunning
this script refreshes the Port Huron reference snapshot from its live local
manifest, which is how this package stays up to date with that one.
Statewide placement truth is each region's lat/lon anchor + bbox; local
metre frames are per-region (see statewide_frame note).
"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, ORIGIN_LAT, ORIGIN_LON, M_LAT, M_LON, xy, write_json

PH_MANIFEST = os.path.expanduser("~/workspace/port-huron-diorama/site/data/manifest.json")

def load(p, default=None):
    return json.load(open(p)) if os.path.exists(p) else (default or {})

def port_huron_ref():
    if not os.path.exists(PH_MANIFEST):
        return {"status": "not found locally", "expected_path": PH_MANIFEST}
    ph = json.load(open(PH_MANIFEST))
    bbox = ph.get("bbox")                      # [w,s,e,n]
    olat, olon = ph.get("origin_lat"), ph.get("origin_lon")
    dx, dz = xy(olon, olat)                    # PH origin in Delton local frame (approx)
    ref = {"name": "Port Huron / Sarnia",
           "status": "referenced/synced, not rebaked - data stays in the Port Huron package",
           "source_package": "port-huron-diorama/site/data (Port Huron Time Machine)",
           "source_manifest": "port-huron-diorama/site/data/manifest.json (local sync source)",
           "source_built": ph.get("built"),
           "bbox": bbox, "origin": {"lat": olat, "lon": olon},
           "origin_offset_in_delton_frame_m": {"x": round(dx), "z": round(dz),
               "note": "equirectangular about Delton origin; indicative only at ~250 km - "
                       "place statewide by lat/lon anchor, not by this offset"},
           "counts_snapshot": {k: ph.get("counts", {}).get(k) for k in
                               ("buildings", "addresses", "streets", "trees", "aerial_chunks")},
           "sync": "rerun pipeline/build_manifest.py; it re-reads the Port Huron manifest "
                   "and refreshes this snapshot. No Port Huron geometry is copied here."}
    write_json(os.path.join(RAW, "port_huron_ref.json"), ref, compact=False)
    return ref

def main():
    counts = {}
    for f in ("osm_counts.json", "ms_counts.json", "naip_counts.json", "address_counts.json", "barry_buildings_counts.json", "tiger_ranges_counts.json", "landmarks_counts.json", "fix_trees_dem_counts.json", "expand_osm_counts.json", "expand_ms_counts.json", "expand_address_counts.json", "listing_reference_counts.json", "tile_layers_counts.json"):
        counts.update(load(os.path.join(RAW, f)))
    if isinstance(counts.get("dropped_personal_keys"), dict):
        d = counts.pop("dropped_personal_keys")
        counts["dropped_personal_key_records"] = sum(d.values())
        counts["dropped_personal_key_names"] = ",".join(sorted(d))
    # actual file/tile counts win over stale bake counters
    tiles_idx = load(os.path.join(SITE_DATA, "tiles", "index.json"))
    for key in ("buildings", "roads", "water", "trees"):
        counts[key] = tiles_idx["layers"][key]["count"]
    for key, fn in (("addresses","addresses.json"),("pois","pois.json")):
        counts[key] = len(load(os.path.join(SITE_DATA, fn), []))
    counts["trees_listing_estimated"] = tiles_idx["layers"]["trees_listing"]["count"]
    counts["trees_total"] = counts.get("trees",0) + counts["trees_listing_estimated"]
    counts["facades_estimated"] = counts.get("facade_total")
    counts["facades_listing_estimated"] = counts.get("facade_total")
    counts["landmarks"] = len(load(os.path.join(SITE_DATA, "landmarks.json"), []))
    counts["address_ranges_tiger"] = len(load(os.path.join(SITE_DATA, "address_ranges.json"), []))
    counts["buildings_year_known"] = counts.get("buildings_osm_year")
    # expansion-era totals override slice-1 bake counters
    if counts.get("buildings_osm_after"):
        counts["buildings_osm"] = counts["buildings_osm_after"]
    counts["buildings_total"] = counts["buildings"]
    if counts.get("trees_nodes_added") is not None:
        counts["trees_osm_nodes"] = 1442 + counts["trees_nodes_added"]
        counts["trees_wood_scatter_estimated"] = \
            25342 + counts.get("trees_scatter_added", 0)
    for stale in ("water_lines", "water_polygons", "pois_dropped_outside_extent",
                  "microsoft_in_bbox", "microsoft_dup_of_osm", "existing_osm",
                  "wood_polygons"):
        counts.pop(stale, None)
    new_dropped = counts.pop("dropped_personal_keys_new", {}) or {}
    if new_dropped:
        counts["dropped_personal_key_records"] = \
            counts.get("dropped_personal_key_records", 0) + sum(new_dropped.values())
    ai = load(os.path.join(SITE_DATA, "aerial-index.json"))
    if ai.get("count") is not None:
        counts["aerial_chunks"] = ai["count"]
        counts["aerial_planned"] = ai.get("planned")
        counts["aerial_missing"] = max(0, (ai.get("planned") or ai["count"]) - ai["count"])
    dem = load(os.path.join(SITE_DATA, "dem.json"))
    places = load(os.path.join(SITE_DATA, "places.json"), [])
    anchors = {}
    for p in places:
        if p["n"] in ("Delton", "Prairieville", "Banfield", "Plainwell",
                      "Kalamazoo", "Portage", "Battle Creek") and \
           p["kind"] in ("village", "hamlet", "town", "city"):
            anchors[p["n"]] = {"lat": p["lat"], "lon": p["lon"], "kind": p["kind"]}
    anchors["Banfield"]["note"] = "Johnstown Twp, Barry Co; post office 1880-1904 (verified 42.4636,-85.2886)"
    files = {}
    for root, _, names in os.walk(SITE_DATA):
        for nm in sorted(names):
            p = os.path.join(root, nm)
            rel = os.path.relpath(p, SITE_DATA)
            if rel.startswith("aerial/"):
                continue
            if rel.startswith("tiles/") and rel != "tiles/index.json":
                continue
            files[rel] = os.path.getsize(p)
    manifest = {
        "name": "Michigan Time Machine",
        "package": "delton-kalamazoo-battle-creek data package (second time machine: Delton/Prairieville/Banfield/Plainwell + Kalamazoo County + City of Battle Creek; rectangle includes neighbouring-county fringes)",
        "built": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "bbox": list(BBOX),
        "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
        "frame": {"units": "local metres", "x": "east", "z": "south",
                  "m_per_deg_lat": round(M_LAT, 2), "m_per_deg_lon": round(M_LON, 2),
                  "projection": "equirectangular about origin (slice-1 origin kept unchanged on expansion; <0.15% over region rectangle)"},
        "counts": counts,
        "dem": {k: dem.get(k) for k in ("nx", "nz", "x0", "z0", "dx", "dz", "min_m", "max_m", "valid_pct")},
        "version": "0.4.0",
        "era_model": {"building_year_known": counts.get("buildings_year_known"),
                      "unknown_stock": "modern mapped stock shown by stated estimated-stock share CDF, not documented history",
                      "cdf": [[1830,0],[1850,0.01],[1880,0.04],[1900,0.08],[1920,0.14],[1940,0.22],[1960,0.45],[1980,0.70],[2000,0.90],[2026,1]],
                      "roads_water_canopy": "modern mapped geometry in every era; motorway/trunk hidden before 1961, abandoned rail gated 1888-1937 (estimated outside Delton segment); era CDF unchanged for Kalamazoo/Battle Creek stock (estimated, no county year-built evidence to adjust)",
                      "aerial_shown_from": 2015},
        "aerial": {"index": "aerial-index.json", "chunks": counts.get("aerial_chunks"),
                   "chunk_px": 1024, "approx_local_m": 2000,
                   "sources": (load(os.path.join(SITE_DATA, "aerial-index.json")) or {}).get("sources"),
                   "vintage": "USDA NAIP; centre chunk sampled 2022-08-24 (MI NAIP 2022) via NAIPPlus catalog identify 2026-12-27; expansion chunks fetched 2026-12-28 fallback-first (USGSImageryOnly primary); per-chunk acquisition dates NOT verified; USGSImageryOnly service data refreshed June 2024; renderer shows aerial 2015+ only and streams chunks near the camera"},
        "files": files,
        "format": {
            "tiles/buildings_{tx}_{tz}.json": "[{p:[[x,z]...],h,year,name,kind,addr,src,src_id,area,h_src,facade?}] 4 km tiles, centroid-assigned; facade=estimated archetype (Delton-area aggregate listing-reference 2026-12-27; Kalamazoo/Portage/Battle Creek urban archetype by analogy 2026-12-28); never address-specific",
            "tiles/roads_{tx}_{tz}.json": "[{p:[[x,z]...],name,cls,width,surface,w_src,src_id}] 4 km tiles, bbox-assigned (dedupe src_id+first point); cls includes railway:*",
            "tiles/water_{tx}_{tz}.json": "[{p:[[x,z]...],name,kind,line,area,src_id}] 4 km tiles, bbox-assigned; line=true for waterway centrelines",
            "addresses.json": "[{a,x,z,src}] src=barry-addr|allegan-addr|osm",
            "pois.json": "[{n,x,z,kind,addr,src_id}]",
            "places.json": "[{n,x,z,kind,lat,lon,population,src_id}]",
            "tiles/trees_{tx}_{tz}.json": "[[x,z,s]...] s=crown diameter m approx; OSM nodes + wood-polygon scatter (estimated); violations vs buildings/roads/water = 0",
            "tiles/trees_listing_{tx}_{tz}.json": "[[x,z,s]...] estimated yard/street/lake/farm trees (Delton-area listing-reference priors; Kalamazoo/Portage/Battle Creek urban priors by analogy), excluded from roads/water/buildings; no listing address/photo data",
            "dem.json+dem.bin": "{nx,nz,x0,z0,dx,dz,encode,datum_m,nodata} + uint16 LE dm above datum, row0 north",
            "aerial-index.json": "{chunks:[{cx,cz,file,x,z,w,h}]} exact local rect per JPEG",
            "tiles/index.json": "{tile_m,layers:{layer:{count,tiles:{key:count}}}} lazy-load registry; pipeline/tile_layers.py --merge reconstructs full layers losslessly",
            "landmarks.json": "[{name,town,kind,x,z,p,h,roof,wall,year_from,confidence,basis,match,match_dist_m,src_id}] bespoke original massing on matched footprints; confidence documented|bracketed|estimated, never blended",
            "address_ranges.json": "[{name,zip_l,zip_r,l:[from,to],r:[from,to],parity_l,parity_r,p,src,tlid}] Census TIGER 2026 addrfeat potential ranges, Kalamazoo (26077) + Calhoun (26025) counties intersecting bbox; search interpolates, estimated position",
            "dem_web.json+dem_web.bin": "dem downsampled x4 nearest for browser; full dem.bin retained"},
        "regions": {
            "delton": {"name": "Delton / Prairieville / Banfield / Plainwell + Kalamazoo County + Battle Creek",
                       "status": "baked by this pipeline (site/data)",
                       "bbox": list(BBOX), "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
                       "anchors": anchors},
            "port_huron": port_huron_ref()},
        "statewide_frame": {
            "truth": "each region's lat/lon anchor + bbox",
            "recommendation": "place regions statewide in EPSG:3078 (Michigan GeoRef) or by "
                              "lat/lon anchor; per-region local metre frames are for rendering, "
                              "never merge two regions' local coordinates directly",
            "future_regions": "add a region entry with bbox/origin/anchors + its own data package; "
                              "manifest regions dict is the registry"},
        "sources": [
            {"name": "OpenStreetMap (Overpass)", "license": "ODbL 1.0, (c) OpenStreetMap contributors"},
            {"name": "Microsoft Global ML Building Footprints (2026-02-03 tiles)",
             "license": "ODbL 1.0, (c) Microsoft"},
            {"name": "USGS 3DEP DEM (National Map ImageServer)", "license": "public domain (USGS)"},
            {"name": "USDA NAIP via USGS NAIPPlus / USGSImageryOnly ImageServer", "license": "public domain (USDA/USGS)"},
            {"name": "Barry County AddressPoints + BuildingOutlines (county GIS)",
             "license": "Barry County Open Data: non-exclusive limited revocable license to use/reproduce/distribute, (c) Barry County"},
            {"name": "Realtor/listing pages (aggregate exterior look-notes only, 2026-12-27)",
             "license": "reference only; no listing photo, copy, address, price, agent, owner, interior or floorplan data shipped; archetypes estimated"},
            {"name": "US Census Bureau TIGER/Line 2026 addrfeat (Kalamazoo County 26077 + Calhoun County 26025)",
             "license": "CC0 / not copyrighted, publicly available without restrictions; acknowledge Census Bureau; potential address ranges, not individual addresses"},
            {"name": "US Census Bureau TIGERweb boundary extents (Kalamazoo County GEOID 26077, Battle Creek city place; Jan 1 2026 vintage, queried 2026-12-28)",
             "license": "CC0 / not copyrighted; acknowledge Census Bureau; extent verification only"},
            {"name": "Allegan County address points (AC GIS)",
             "license": "Allegan County GIS license agreement by download/use, convenience/no-liability, (c) Allegan County"}],
        "personal_data": "none shipped: owner/contact/phone/email keys stripped at bake in every "
                         "layer; full source tags retained in ../full_fidelity/ (outside site/, "
                         "never deploy). Validate with pipeline/validate.py.",
    }
    write_json(os.path.join(SITE_DATA, "manifest.json"), manifest, compact=False)
    print(json.dumps({"counts": counts, "anchors": anchors,
                      "port_huron": manifest["regions"]["port_huron"]}, indent=1))

if __name__ == "__main__":
    main()

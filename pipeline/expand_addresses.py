#!/usr/bin/env python3
"""County address points for the expansion rectangle fringes.

Barry + Allegan county GIS (licences recorded in REFERENCES.md) queried
over the new bbox; only points not already in addresses.json are
appended. Kalamazoo County address points remain licence-gated
(unstated licence, checked 2026-12-28) and Calhoun County has no
address-point layer in the OpenAddresses registry (centerlines only,
no licence stated, checked 2026-12-28) — neither ships; those areas
use OSM addresses + Census TIGER ranges (fetch_tiger_ranges.py).
Owner/mailing fields are never requested.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, xz, write_json
from fetch_addresses import query, clean

def main():
    addrs = json.load(open(os.path.join(SITE_DATA, "addresses.json")))
    before = len(addrs)
    seen = {(r["a"].lower().replace(".", ""), round(r["x"] / 25),
             round(r["z"] / 25)) for r in addrs}
    counts = {"addresses_before": before}
    recs = []
    feats = query("https://services.arcgis.com/i0SsdDzLI3mLGmPR/ArcGIS/rest/services/BarryAddressPoints_view/FeatureServer/0",
                  ["Full_Address", "Post_Comm", "Post_Code"])
    n = 0
    for f in feats:
        a = clean(f["properties"].get("Full_Address"))
        g = f.get("geometry") or {}
        if a and g.get("coordinates"):
            lon, lat = g["coordinates"][0], g["coordinates"][1]
            if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                continue
            x, z = xz(lon, lat)
            recs.append({"a": a.title() if a.isupper() else a,
                         "x": x, "z": z, "src": "barry-addr"}); n += 1
    counts["barry_in_new_bbox"] = n
    feats = query("https://gis.allegancounty.org/server/rest/services/Hosted/addresses_20240708/FeatureServer/44",
                  ["address", "city", "zip", "paretired", "unoccupied"])
    n = 0
    for f in feats:
        pr = f["properties"]
        if str(pr.get("paretired") or "").strip().upper() in ("Y", "YES", "1", "TRUE"):
            continue
        a = clean(pr.get("address"))
        city, zp = clean(pr.get("city")), clean(pr.get("zip"))
        g = f.get("geometry") or {}
        if a and g.get("coordinates"):
            lon, lat = g["coordinates"][0], g["coordinates"][1]
            if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                continue
            full = a + (f", {city.title()}" if city else "") + \
                   (f", {zp}" if zp else "")
            x, z = xz(lon, lat)
            recs.append({"a": full, "x": x, "z": z, "src": "allegan-addr"})
            n += 1
    counts["allegan_in_new_bbox"] = n
    added = []
    for r in recs:
        key = (r["a"].lower().replace(".", ""), round(r["x"] / 25),
               round(r["z"] / 25))
        if key in seen:
            continue
        seen.add(key); added.append(r)
    addrs += added
    write_json(os.path.join(SITE_DATA, "addresses.json"), addrs)
    counts["county_points_added"] = len(added)
    counts["added_by_src"] = {s: sum(1 for r in added if r["src"] == s)
                              for s in ("barry-addr", "allegan-addr")}
    counts["addresses_after"] = len(addrs)
    counts["kalamazoo_county_points"] = "not shipped: licence unstated (gate)"
    counts["calhoun_county_points"] = ("not shipped: no address-point layer "
                                       "in OpenAddresses registry, no licence stated")
    write_json(os.path.join(RAW, "expand_address_counts.json"), counts,
               compact=False)
    ac_path = os.path.join(RAW, "address_counts.json")
    ac = json.load(open(ac_path)) if os.path.exists(ac_path) else {}
    ac["merged_total"] = len(addrs)
    write_json(ac_path, ac, compact=False)
    print(json.dumps(counts, indent=1))

if __name__ == "__main__":
    main()

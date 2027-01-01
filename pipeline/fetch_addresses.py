#!/usr/bin/env python3
"""County address points for Delton region (the maintainer: expand search, 2026-12-27).

Sources (public county GIS services, discovered via OpenAddresses source
registry sources/us/mi/{barry,allegan,kalamazoo}.json):
- Barry County AddressPoints (Barry County / Central Dispatch): all assigned
  addresses, point at structure centre. Barry County Open Data license:
  non-exclusive limited revocable license to use/reproduce/distribute.
- Allegan County addresses_20240708 (AC GIS): county address points;
  county GIS license agreement by download/use, convenience/no-liability.
- Kalamazoo County Parcels_2025 situs address at parcel centroid
  (no county address-point service found; centroid labelled in counts).
Owner/mailing fields are never requested. Shipped: {a,x,z,src} only.
"""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, UA, xy, xz, write_json

BBOX_S = ",".join(str(v) for v in BBOX)

def query(url, fields, centroid=False):
    out, offset = [], 0
    while True:
        p = dict(where="1=1", geometry=BBOX_S, geometryType="esriGeometryEnvelope",
                 inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects",
                 outFields=",".join(fields), returnGeometry="true",
                 resultOffset=offset, resultRecordCount=2000, f="geojson")
        if centroid:
            p["returnCentroid"] = "true"
        req = urllib.request.Request(url + "/query?" + urllib.parse.urlencode(p),
                                     headers=UA)
        d = json.loads(urllib.request.urlopen(req, timeout=120).read())
        feats = d.get("features", [])
        out.extend(feats)
        print(url.split("/")[-3], offset, len(feats), flush=True)
        if len(feats) < 2000:
            return out
        offset += len(feats)

def clean(s):
    return " ".join(str(s).split()).strip(" ,") if s not in (None, "") else ""

def main():
    recs, counts = [], {}
    # Barry
    feats = query("https://services.arcgis.com/i0SsdDzLI3mLGmPR/ArcGIS/rest/services/BarryAddressPoints_view/FeatureServer/0",
                  ["Full_Address", "Post_Comm", "Post_Code"])
    n = 0
    for f in feats:
        a = clean(f["properties"].get("Full_Address"))
        g = f.get("geometry") or {}
        if a and g.get("coordinates"):
            x, z = xz(g["coordinates"][0], g["coordinates"][1])
            recs.append({"a": a.title() if a.isupper() else a, "x": x, "z": z, "src": "barry-addr"})
            n += 1
    counts["barry_address_points"] = n
    # Allegan (skip retired)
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
            full = a + (f", {city.title()}" if city else "") + (f", {zp}" if zp else "")
            x, z = xz(g["coordinates"][0], g["coordinates"][1])
            recs.append({"a": full, "x": x, "z": z, "src": "allegan-addr"})
            n += 1
    counts["allegan_address_points"] = n
    # Kalamazoo parcels situs at centroid (southern strip of bbox)
    feats = query("https://services3.arcgis.com/RGltUbqpl4h9E3Qh/arcgis/rest/services/Parcels_2025/FeatureServer/11",
                  ["PSSNUMBER", "PDRESSDIR", "PSSSTREET", "PDRESSAPT", "PRESSCITY", "PDRESSZIP"],
                  centroid=True)
    n = 0
    for f in feats:
        pr = f["properties"]
        num = clean(pr.get("PSSNUMBER"))
        street = clean(" ".join(clean(pr.get(k)) for k in ("PDRESSDIR", "PSSSTREET")))
        if not num or not street or num == "0":
            continue
        city, zp = clean(pr.get("PRESSCITY")), clean(pr.get("PDRESSZIP"))
        a = f"{num} {street.title()}" + (f", {city.title()}" if city else "") + (f", {zp}" if zp else "")
        c = (f.get("properties") or {}).get("centroid") or f.get("centroid")
        if not c:
            # geojson geometry is polygon; use first ring centroid approx
            g = f.get("geometry") or {}
            coords = (g.get("coordinates") or [[]])[0]
            if not coords:
                continue
            lon = sum(p[0] for p in coords) / len(coords)
            lat = sum(p[1] for p in coords) / len(coords)
        else:
            lon, lat = c["x"], c["y"]
        if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
            continue
        x, z = xz(lon, lat)
        recs.append({"a": a, "x": x, "z": z, "src": "kalamazoo-parcel-centroid"})
        n += 1
    counts["kalamazoo_parcel_situs"] = n
    # merge existing OSM addresses, dedupe by normalised text + 25 m grid
    existing = json.load(open(os.path.join(SITE_DATA, "addresses.json")))
    for e in existing:
        e.setdefault("src", "osm")
    allr = recs + existing
    seen, merged = set(), []
    for r in allr:
        key = (r["a"].lower().replace(".", ""), round(r["x"] / 25), round(r["z"] / 25))
        if key in seen:
            continue
        seen.add(key); merged.append(r)
    from common import xy as _xy
    _x0,_z1=_xy(BBOX[0],BBOX[1]); _x1,_z0=_xy(BBOX[2],BBOX[3])
    merged=[r for r in merged if _x0<=r["x"]<=_x1 and _z0<=r["z"]<=_z1]
    counts["existing_osm"] = len(existing)
    counts["merged_total"] = len(merged)
    write_json(os.path.join(RAW, "address_counts.json"), counts, compact=False)
    write_json(os.path.join(SITE_DATA, "addresses.json"), merged)
    print(counts)

if __name__ == "__main__":
    main()

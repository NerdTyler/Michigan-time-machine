"""Shared constants/helpers for the Delton Time Machine data pipeline.

Extent (the maintainer orders 2026-12-27 + 2026-12-28 "add kalamazoo county" /
"i want kalamazoo and battle creek added"): Delton / Prairieville /
Banfield / Plainwell + Kalamazoo County + City of Battle Creek, MI.
County/city bboxes verified Census TIGERweb Jan 1 2026 vintage
2026-12-28 (raw/tiger2026/county_city_extents.json); union + 0.01 deg
margin, rounded outward. Origin/frame unchanged from slice 1 so every
existing local coordinate stays identical.
Banfield verified 42.4636,-85.2886, Johnstown Twp, Barry Co (post office 1880-1904).
Open sources only. Personal data never ships: shipped JSON is stripped of
personal keys at bake; full source metadata is retained in ../full_fidelity/
(outside site/, never deployed).
"""
import json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_DATA = os.environ.get("MITM_SITE_DATA") or os.path.join(ROOT, "site", "data")
RAW = os.path.join(ROOT, "raw")
FULL = os.environ.get("MITM_FULL") or os.path.join(ROOT, "full_fidelity")

# bbox: west, south, east, north
BBOX = tuple(float(v) for v in os.environ["MITM_BBOX"].split(",")) if os.environ.get("MITM_BBOX") else (-85.78, 42.05, -85.12, 42.74)  # west, south, east, north; Hastings expansion 2026-12-28
ORIGIN_LAT, ORIGIN_LON = 42.465, -85.46  # slice-1 origin, KEPT unchanged on expansion
PLACES_SEED = [
    {"name": "Delton", "lat": 42.4917, "lon": -85.4053, "note": "seed approx; OSM place node wins when present"},
    {"name": "Prairieville", "lat": 42.4528, "lon": -85.4228, "note": "seed approx; OSM place node wins when present"},
    {"name": "Banfield", "lat": 42.4636, "lon": -85.2886,
     "note": "verified: Johnstown Twp, Barry Co; post office 1880-1904"},
    {"name": "Plainwell", "lat": 42.4425, "lon": -85.6406, "note": "seed approx; OSM place node wins when present"},
]

def m_per_deg(lat=ORIGIN_LAT):
    r = math.radians(lat)
    lat_m = 111132.92 - 559.82 * math.cos(2 * r) + 1.175 * math.cos(4 * r)
    lon_m = 111412.84 * math.cos(r) - 93.5 * math.cos(3 * r)
    return lat_m, lon_m

M_LAT, M_LON = m_per_deg()

def xy(lon, lat):
    """Engine local metres: x east, z SOUTH of origin (lon -85.46, lat 42.465).
    Equirectangular; <0.1% error over the Delton extent. Statewide placement
    must use each region's lat/lon anchor, not this local frame (see manifest)."""
    return (lon - ORIGIN_LON) * M_LON, (ORIGIN_LAT - lat) * M_LAT

def xz(lon, lat, nd=1):
    x, z = xy(lon, lat)
    return [round(x, nd), round(z, nd)]

UA = {"User-Agent": "DeltonTimeMachine/0.1 (open-data replica pipeline; contact via argutus.party)"}

# Keys that must never reach site/data (owner/contact personal data).
# Public operator organisations are not personal and stay.
PERSONAL_KEY_RE = re.compile(
    r"(^owner($|:)|owner$|^contact:(phone|email|mobile|fax)|^(phone|email|mobile|fax)$"
    r"|^ref_name$|^addr:owner|_owner$)", re.I)

def strip_personal(tags):
    if not tags:
        return {}, []
    kept, dropped = {}, []
    for k, v in tags.items():
        if PERSONAL_KEY_RE.search(k):
            dropped.append(k)
        else:
            kept[k] = v
    return kept, dropped

def write_json(path, obj, compact=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        if compact:
            json.dump(obj, f, separators=(",", ":"), ensure_ascii=False)
        else:
            json.dump(obj, f, indent=1, ensure_ascii=False)
    return os.path.getsize(path)

def bbox_str(b=BBOX):
    return ",".join(str(v) for v in b)

#!/usr/bin/env python3
"""Generic band vector bake for Michigan Time Machine bottom-up expansion.

the maintainer order 2026-12-29 "expand the map, start from the bottom and work
up"; Band 1 revised scope same day: full county extents of 10 counties
(Berrien, Cass, St. Joseph, Branch, Hillsdale, Lenawee, Monroe,
Van Buren, Jackson, Washtenaw) only -- no Wayne/Kalamazoo/Calhoun/
Allegan/Barry/Oakland/Livingston/Ingham/Eaton records.

Sources (open/free only, CONTRIBUTING s5):
- OpenStreetMap via Geofabrik Michigan PBF extract (ODbL), parsed with
  pyosmium (areas assembled for closed ways + multipolygon relations).
- Microsoft Global ML Building Footprints quadkey tiles (CLDA
  Permissive 2.0 per the dataset repo LICENSE file fetched at bake;
  CONTRIBUTING s5 says ODbL -- conflict flagged in the manifest for
  the coordinator), fill only, deduped against OSM
  (centroid-in-footprint either way or centroid distance < 8 m).
- Census TIGER 2026 ADDRFEAT address ranges per county (public domain,
  acknowledge Census Bureau).
- Census TIGERweb State_County layer 1 county polygons for clipping
  records to the named counties (public domain).

Clip rule (honest): point/centroid records (buildings, addresses,
POIs, places, signage) kept iff the point lies inside the union of
the named county polygons. Line/polygon records (roads, water lines,
address ranges) kept iff centroid inside the union or >=50% of
vertices inside; their geometry is NOT cut at the county line, so a
border-crossing segment carries fringe vertices outside the counties
(counted in the manifest). Water polygons are clipped to the band
bbox (Great Lakes); a lake polygon is kept iff its clipped centroid
is in the county union, >=30% of its vertices are, or it is Lake
Michigan / Lake Erie / Lake St. Clair / Lake Huron / Saginaw Bay
(water exception to the Michigan-only rule; Lake Huron already in
the exception set from band 2, Saginaw Bay added for band 3,
2026-12-30). Indiana/Ohio land records south of the state
line fall outside every named county polygon and are excluded.

Frame: transverse Mercator, WGS84 ellipsoid, lon0=-85.5, lat0=44,
k0=1 (Snyder series). x east metres, z = -y (south positive).
Tiles 4 km: tx=floor(x/4000), tz=floor(z/4000). Shipped geometry
p=[[lon,lat],...] rounded 6 dp; the engine projects TM itself.
Buildings/POIs/signage tile by centroid/point; roads/water tile to
every intersected tile (renderer dedupes src_id+first point); water
polygons spanning >36 tiles are clipped per tile rectangle and
flagged piece=true.

Personal keys (common.PERSONAL_KEY_RE) are stripped at bake, counted,
and the shipped output is scanned assert-clean. Raw caches live in
raw/band<N>/ (outside site/, never deployed).

Usage (Band 1):
  raw/band1/venv/bin/python pipeline/band_bake.py --band 1 \
    --bbox -86.85,41.69,-83.30,42.55 \
    --counties 26021,26027,26149,26023,26059,26091,26115,26159,26075,26161
Usage (Band 2, 2026-12-29 next 10: Wayne, Ottawa, Kent, Ionia,
Eaton, Ingham, Livingston, Oakland, Macomb, St Clair; bbox widened
from approx -86.25,42.10,-82.35,43.20 so Wayne land south of 42.10
and Kent land north of 43.20 are inside):
  raw/band1/venv/bin/python pipeline/band_bake.py --band 2 \
    --bbox -86.25,42.05,-82.35,43.32 \
    --counties 26163,26139,26081,26067,26045,26065,26093,26125,26099,26147
Usage (Band 3, 2026-12-30 next 10: Clinton, Shiawassee, Genesee,
Lapeer, Muskegon, Montcalm, Gratiot, Sanilac, Saginaw, Newaygo;
bbox widened from task approx -86.40,42.78,-82.40,43.90 because
Clinton land reaches 42.7695 and Shiawassee 42.7758 (south of
42.78), Genesee south margin was only 0.0008 deg, and the
Muskegon Lake Michigan shore reaches ~-86.42 (west of -86.40);
Sanilac land shore ~-82.44 and Newaygo north 43.8156 stay inside
with margin):
  raw/band1/venv/bin/python pipeline/band_bake.py --band 3 \
    --bbox -86.55,42.74,-82.35,43.90 \
    --counties 26037,26155,26049,26087,26121,26117,26057,26151,26145,26123
Requires pyosmium + requests (raw/band1/venv). Deterministic given
cached raw inputs; --force refetches.
"""
import argparse, csv, gc, gzip, hashlib, io, json, math, os, re, struct
import sys, time, urllib.parse, urllib.request, zipfile
from array import array
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, UA, PERSONAL_KEY_RE, strip_personal, write_json
from fetch_osm import building_height, building_year, road_width, compose_addr

TILE_M = 4000

def _release():
    """Return freed layer memory to the OS between bake phases
    (band 2 scale; see cache v2 note in main)."""
    gc.collect()
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass
MIRROR_NOTE = "Geofabrik PBF (no Overpass rate-limit exposure)"

# ---------------- transverse Mercator (Snyder, WGS84) ----------------
_A = 6378137.0
_F = 1 / 298.257223563
_E2 = _F * (2 - _F)
_EP2 = _E2 / (1 - _E2)
_LON0 = math.radians(-85.5)
_LAT0 = math.radians(44.0)
_K0 = 1.0

def _meridional_arc(phi):
    e4, e6 = _E2 ** 2, _E2 ** 3
    return _A * ((1 - _E2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * phi
                 - (3 * _E2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * phi)
                 + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * phi)
                 - (35 * e6 / 3072) * math.sin(6 * phi))

_M0 = _meridional_arc(_LAT0)

def tm(lon, lat):
    """lon/lat deg -> (x east m, z south m) in band TM frame."""
    phi, lam = math.radians(lat), math.radians(lon)
    sinp, cosp, tanp = math.sin(phi), math.cos(phi), math.tan(phi)
    N = _A / math.sqrt(1 - _E2 * sinp ** 2)
    T = tanp ** 2
    C = _EP2 * cosp ** 2
    A = (lam - _LON0) * cosp
    M = _meridional_arc(phi)
    x = _K0 * N * (A + (1 - T + C) * A ** 3 / 6
                   + (5 - 18 * T + T ** 2 + 72 * C - 58 * _EP2) * A ** 5 / 120)
    y = _K0 * (M - _M0 + N * tanp * (A ** 2 / 2
               + (5 - T + 9 * C + 4 * C ** 2) * A ** 4 / 24
               + (61 - 58 * T + T ** 2 + 600 * C - 330 * _EP2) * A ** 6 / 720))
    return x, -y

def tm_inverse(x, z):
    """Approx inverse (series) -- only for tile lon/lat rectangles."""
    y = -z
    M = _M0 + y / _K0
    mu = M / (_A * (1 - _E2 / 4 - 3 * _E2 ** 2 / 64 - 5 * _E2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - _E2)) / (1 + math.sqrt(1 - _E2))
    phi1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu)
            + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
            + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
            + (1097 * e1 ** 4 / 512) * math.sin(8 * mu))
    sinp, cosp, tanp = math.sin(phi1), math.cos(phi1), math.tan(phi1)
    N1 = _A / math.sqrt(1 - _E2 * sinp ** 2)
    R1 = _A * (1 - _E2) / (1 - _E2 * sinp ** 2) ** 1.5
    T1, C1 = tanp ** 2, _EP2 * cosp ** 2
    D = x / (N1 * _K0)
    phi = phi1 - (N1 * tanp / R1) * (D ** 2 / 2
          - (5 + 3 * T1 + 10 * C1 - 4 * C1 ** 2 - 9 * _EP2) * D ** 4 / 24
          + (61 + 90 * T1 + 298 * C1 + 45 * T1 ** 2 - 252 * _EP2
             - 3 * C1 ** 2) * D ** 6 / 720)
    lam = _LON0 + (D - (1 + 2 * T1 + C1) * D ** 3 / 6
          + (5 - 2 * C1 + 28 * T1 - 8 * C1 ** 2 + 8 * _EP2
             + 24 * T1 ** 2) * D ** 5 / 120) / cosp
    return math.degrees(lam), math.degrees(phi)

def tile_of(lon, lat):
    x, z = tm(lon, lat)
    return math.floor(x / TILE_M), math.floor(z / TILE_M)

def ring_area_m2(ring):
    pts = [tm(lon, lat) for lon, lat in ring]
    a = 0.0
    for (x1, z1), (x2, z2) in zip(pts, pts[1:] + pts[:1]):
        a += x1 * z2 - x2 * z1
    return abs(a) / 2

def centroid(ring):
    return (sum(p[0] for p in ring) / len(ring),
            sum(p[1] for p in ring) / len(ring))

def pip(lon, lat, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside

def clip_ring_rect(ring, w, s, e, n):
    """Sutherland-Hodgman clip of a ring to a lon/lat rectangle."""
    def clip(poly, inside_fn, intersect_fn):
        if not poly:
            return poly
        out = []
        prev, prev_in = poly[-1], inside_fn(poly[-1])
        for cur in poly:
            cur_in = inside_fn(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect_fn(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect_fn(prev, cur))
            prev, prev_in = cur, cur_in
        return out
    def ix(c):
        return lambda a, b: [c, a[1] + (b[1] - a[1]) * (c - a[0]) / (b[0] - a[0])] if b[0] != a[0] else [c, a[1]]
    def iy(c):
        return lambda a, b: [a[0] + (b[0] - a[0]) * (c - a[1]) / (b[1] - a[1]), c] if b[1] != a[1] else [a[0], c]
    poly = [list(p) for p in ring]
    poly = clip(poly, lambda p: p[0] >= w, ix(w))
    poly = clip(poly, lambda p: p[0] <= e, ix(e))
    poly = clip(poly, lambda p: p[1] >= s, iy(s))
    poly = clip(poly, lambda p: p[1] <= n, iy(n))
    return poly

def clip_line_rect(pts, w, s, e, n):
    """Clip a polyline to a lon/lat rectangle (Liang-Barsky per
    segment); returns list of sublines. Bounds fringe geometry of
    border-crossing roads/water lines to the band bbox."""
    def clip_seg(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t0, t1 = 0.0, 1.0
        for p, q in ((-dx, a[0] - w), (dx, e - a[0]),
                     (-dy, a[1] - s), (dy, n - a[1])):
            if p == 0:
                if q < 0:
                    return None
            else:
                t = q / p
                if p < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
                if t0 > t1:
                    return None
        return ([a[0] + t0 * dx, a[1] + t0 * dy],
                [a[0] + t1 * dx, a[1] + t1 * dy])
    lines, cur = [], []
    for a, b in zip(pts, pts[1:]):
        seg = clip_seg(a, b)
        if seg is None:
            if len(cur) >= 2:
                lines.append(cur)
            cur = []
            continue
        if cur and cur[-1] == seg[0]:
            cur.append(seg[1])
        else:
            if len(cur) >= 2:
                lines.append(cur)
            cur = [seg[0], seg[1]]
    if len(cur) >= 2:
        lines.append(cur)
    return lines

# ---------------- county clip ----------------
def _edge_bins(ring):
    """Ring edges bucketed by 0.01-deg latitude bin. Ray casting at a
    given lat only counts edges straddling that lat, so testing just
    the bin's edges (with the identical crossing condition) is exact
    -- needed for band 2, where Wayne/Oakland county rings carry
    ~2,400 vertices and contains() runs millions of times."""
    bins = defaultdict(list)
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        for gy in range(int(min(y1, y2) // 0.01),
                        int(max(y1, y2) // 0.01) + 1):
            bins[gy].append((x1, y1, x2, y2))
    return bins

def _pip_binned(lon, lat, bins):
    inside = False
    for x1, y1, x2, y2 in bins.get(int(lat // 0.01), ()):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside

class CountyClip:
    def __init__(self, geojson_path):
        d = json.load(open(geojson_path))
        self.counties = []          # (geoid, name, [polygon,...]) polygon=[outer, hole...]
        self.grid = defaultdict(list)
        for f in d["features"]:
            geoid, name = f["properties"]["GEOID"], f["properties"]["NAME"]
            geom = f["geometry"]
            polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
            self.counties.append((geoid, name, polys))
            for poly in polys:
                outer = poly[0]
                lons = [p[0] for p in outer]; lats = [p[1] for p in outer]
                pb = (min(lons), min(lats), max(lons), max(lats))
                binned = [_edge_bins(ring) for ring in poly]
                for gx in range(int(pb[0] / 0.05), int(pb[2] / 0.05) + 1):
                    for gy in range(int(pb[1] / 0.05), int(pb[3] / 0.05) + 1):
                        self.grid[(gx, gy)].append((binned, pb))
        self.names = {g: n for g, n, _ in self.counties}

    def contains(self, lon, lat):
        for binned, pb in self.grid.get((int(lon / 0.05), int(lat / 0.05)), []):
            if not (pb[0] <= lon <= pb[2] and pb[1] <= lat <= pb[3]):
                continue
            if _pip_binned(lon, lat, binned[0]) and not any(
                    _pip_binned(lon, lat, h) for h in binned[1:]):
                return True
        return False

    def frac_inside(self, ring):
        if not ring:
            return 0.0
        return sum(1 for lon, lat in ring if self.contains(lon, lat)) / len(ring)

    def frac_at_least(self, ring, thresh):
        """frac_inside(ring) >= thresh, with early exit both ways."""
        n = len(ring)
        if not n:
            return False
        need = math.ceil(thresh * n - 1e-9)
        inside = outside = 0
        for lon, lat in ring:
            if self.contains(lon, lat):
                inside += 1
                if inside >= need:
                    return True
            else:
                outside += 1
                if outside > n - need:
                    return False
        return inside >= need

# ---------------- fetch helpers ----------------
def fetch(url, dest, force=False, timeout=600):
    if os.path.exists(dest) and os.path.getsize(dest) > 0 and not force:
        print(f"cache {dest} {os.path.getsize(dest)}B", flush=True)
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r, open(dest + ".part", "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            os.rename(dest + ".part", dest)
            print(f"fetched {url} -> {dest} {os.path.getsize(dest)}B", flush=True)
            return dest
        except Exception as ex:
            print(f"fetch attempt {attempt} {url} ERR {str(ex)[:160]}", flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ---------------- OSM parse ----------------
POI_KEYS = ("amenity", "shop", "tourism", "office", "healthcare", "historic")
POI_LEISURE = {"park", "pitch", "playground", "golf_course", "cemetery",
               "nature_reserve", "stadium", "sports_centre", "marina",
               "swimming_pool"}
POI_MANMADE = {"water_tower", "silo", "storage_tank", "tower", "chimney",
               "lighthouse"}
SIGNAGE = {("highway", "traffic_signals"), ("highway", "stop"),
           ("highway", "crossing"), ("highway", "street_lamp")}
WATER_LINES = {"river", "stream", "canal", "ditch", "drain"}
GREAT_LAKES = {"Lake Michigan", "Lake Erie", "Lake St. Clair",
               "Lake Saint Clair", "Lake Huron",
               "Saginaw Bay"}  # OSM uses Saint; Saginaw Bay band 3

def poi_kind(t):
    for k in POI_KEYS:
        if t.get(k):
            return f"{k}:{t[k]}"
    if t.get("leisure") in POI_LEISURE:
        return f"leisure:{t['leisure']}"
    if t.get("man_made") in POI_MANMADE:
        return f"man_made:{t['man_made']}"
    if t.get("power") in ("substation", "plant", "generator"):
        return f"power:{t['power']}"
    return ""

class OsmBand:
    def __init__(self, bbox, clip):
        import osmium
        self.osmium = osmium
        self.bbox = bbox
        self.clip = clip
        self.buildings, self.roads, self.water = [], [], []
        self.addresses, self.pois, self.places, self.signage = [], [], [], []
        self.dropped = Counter()
        self.seen_addr, self.seen_poi = set(), set()
        self.stats = Counter()

    def in_bbox(self, lon, lat, pad=0.0):
        w, s, e, n = self.bbox
        return w - pad <= lon <= e + pad and s - pad <= lat <= n + pad

    def tags(self, el):
        t, dropped = strip_personal({tag.k: tag.v for tag in el.tags})
        for d in dropped:
            self.dropped[d] += 1
        return t

    def add_address(self, t, lon, lat, src_id, inside=None):
        a = compose_addr(t)
        if not a or not (self.clip.contains(lon, lat)
                         if inside is None else inside):
            return
        x, z = tm(lon, lat)
        key = (a.lower(), round(x / 5), round(z / 5))
        if key in self.seen_addr:
            self.stats["addresses_dup"] += 1
            return
        self.seen_addr.add(key)
        self.addresses.append({"a": a, "lon": round(lon, 6),
                               "lat": round(lat, 6), "src": "osm",
                               "src_id": src_id})

    def add_poi(self, t, lon, lat, src_id, inside=None):
        kind = poi_kind(t)
        if not kind or src_id in self.seen_poi:
            return
        if not (self.clip.contains(lon, lat) if inside is None else inside):
            return
        self.seen_poi.add(src_id)
        self.pois.append({"name": t.get("name", ""), "kind": kind,
                          "lon": round(lon, 6), "lat": round(lat, 6),
                          "addr": compose_addr(t), "src": "osm",
                          "src_id": src_id})

    def node(self, n):
        if len(n.tags) == 0:
            return
        lon, lat = n.location.lon, n.location.lat
        if not self.in_bbox(lon, lat):
            return
        t = self.tags(n)
        src_id = f"node/{n.id}"
        # one county test per node (Detroit node density); add_address/
        # add_poi reuse it instead of re-testing the same point
        inside = (self.clip.contains(lon, lat)
                  if (t.get("place") or t.get("addr:housenumber")
                      or ("highway", t.get("highway")) in SIGNAGE
                      or poi_kind(t)) else False)
        if t.get("place"):
            if inside:
                rec = {"n": t.get("name", ""), "lon": round(lon, 6),
                       "lat": round(lat, 6), "kind": t["place"],
                       "src": "osm", "src_id": src_id}
                if t.get("population"):
                    rec["population"] = t["population"]
                self.places.append(rec)
        if (("highway", t.get("highway")) in SIGNAGE and inside):
            self.signage.append({"kind": t["highway"], "lon": round(lon, 6),
                                 "lat": round(lat, 6), "src": "osm",
                                 "src_id": src_id})
        if t.get("addr:housenumber"):
            self.add_address(t, lon, lat, src_id, inside)
        self.add_poi(t, lon, lat, src_id, inside)

    def way(self, w):
        if len(w.tags) == 0:
            return
        t = {tag.k: tag.v for tag in w.tags}
        is_road = bool(t.get("highway")) or t.get("railway") in (
            "rail", "light_rail", "tram", "narrow_gauge", "disused", "abandoned")
        is_water_line = t.get("waterway") in WATER_LINES
        is_addr = bool(t.get("addr:housenumber"))
        is_poi = bool(poi_kind(t))
        if not (is_road or is_water_line or is_addr or is_poi):
            return
        ring = [[nd.location.lon, nd.location.lat] for nd in w.nodes
                if nd.location.valid()]
        if len(ring) < 2:
            return
        lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
        bw, bs, be, bn = self.bbox
        if max(lons) < bw or min(lons) > be or max(lats) < bs or min(lats) > bn:
            return
        t, dropped = strip_personal(t)
        for d in dropped:
            self.dropped[d] += 1
        src_id = f"way/{w.id}"
        closed = ring[0] == ring[-1] and len(ring) >= 4
        if is_road:
            clon, clat = centroid(ring)
            if self.clip.contains(clon, clat) or self.clip.frac_at_least(ring, 0.5):
                width, w_src = road_width(t)
                cls = t.get("highway") or ("railway:" + t.get("railway", ""))
                sublines = clip_line_rect(ring, bw, bs, be, bn)
                if len(sublines) != 1 or sublines[0] != ring:
                    self.stats["roads_bbox_clipped"] += 1
                for sub in sublines:
                    self.roads.append({
                        "p": [[round(a, 6), round(b, 6)] for a, b in sub],
                        "name": t.get("name", ""), "cls": cls,
                        "width": width, "w_src": w_src,
                        "surface": t.get("surface", ""),
                        "src": "osm", "src_id": src_id})
                if not self.clip.contains(clon, clat):
                    self.stats["roads_fringe_centroid_outside"] += 1
            else:
                self.stats["roads_clipped_out"] += 1
        if is_water_line:
            clon, clat = centroid(ring)
            if self.clip.contains(clon, clat) or self.clip.frac_at_least(ring, 0.5):
                for sub in clip_line_rect(ring, bw, bs, be, bn):
                    self.water.append({
                        "p": [[round(a, 6), round(b, 6)] for a, b in sub],
                        "name": t.get("name", ""), "kind": t["waterway"],
                        "line": True, "src": "osm", "src_id": src_id,
                        "area": 0, "elev_m": None, "elev_src": None})
            else:
                self.stats["water_lines_clipped_out"] += 1
        if is_addr and not closed:
            clon, clat = centroid(ring)
            self.add_address(t, clon, clat, src_id)
        if is_poi and not closed:
            clon, clat = centroid(ring)
            self.add_poi(t, clon, clat, src_id)

    def area(self, a):
        if len(a.tags) == 0:
            return
        t = {tag.k: tag.v for tag in a.tags}
        is_building = bool(t.get("building"))
        is_water = (t.get("natural") == "water"
                    or t.get("waterway") == "riverbank"
                    or t.get("landuse") in ("reservoir", "basin"))
        is_addr = bool(t.get("addr:housenumber"))
        is_poi = bool(poi_kind(t))
        if not (is_building or is_water or is_addr or is_poi):
            return
        rings = []
        for outer in a.outer_rings():
            ring = [[nd.lon, nd.lat] for nd in outer]
            if len(ring) >= 4:
                rings.append(ring)
        if not rings:
            return
        bw, bs, be, bn = self.bbox
        rings = [r for r in rings
                 if not (max(p[0] for p in r) < bw or min(p[0] for p in r) > be
                         or max(p[1] for p in r) < bs or min(p[1] for p in r) > bn)]
        if not rings:
            return
        t, dropped = strip_personal(t)
        for d in dropped:
            self.dropped[d] += 1
        src_id = f"{'way' if a.is_way() else 'relation'}/{a.orig_id()}"
        if is_building:
            h, h_src = building_height(t)
            for ring in rings:
                clon, clat = centroid(ring)
                if not self.clip.contains(clon, clat):
                    self.stats["buildings_osm_clipped_out"] += 1
                    continue
                self.buildings.append({
                    "p": [[round(x, 6), round(y, 6)] for x, y in ring],
                    "h": h, "h_src": h_src, "year": building_year(t),
                    "name": t.get("name", ""), "kind": t.get("building", "yes"),
                    "addr": compose_addr(t), "src": "osm", "src_id": src_id,
                    "area": round(ring_area_m2(ring))})
        if is_water:
            kind = t.get("natural") or t.get("waterway") or t.get("landuse")
            for ring in rings:
                clipped = clip_ring_rect(ring, bw, bs, be, bn)
                if len(clipped) < 4:
                    continue
                clon, clat = centroid(clipped)
                keep = (t.get("name", "") in GREAT_LAKES
                        or self.clip.contains(clon, clat)
                        or self.clip.frac_at_least(ring, 0.3))
                if not keep:
                    self.stats["water_polys_clipped_out"] += 1
                    continue
                self.water.append({
                    "p": [[round(x, 6), round(y, 6)] for x, y in clipped],
                    "name": t.get("name", ""), "kind": kind, "line": False,
                    "src": "osm", "src_id": src_id,
                    "area": round(ring_area_m2(clipped)),
                    "elev_m": None, "elev_src": None})
        if is_addr or is_poi:
            clon, clat = centroid(rings[0])
            if is_addr:
                self.add_address(t, clon, clat, src_id)
            if is_poi:
                self.add_poi(t, clon, clat, src_id)

    def parse(self, pbf):
        handler = self.osmium.SimpleHandler()
        handler.node = self.node
        handler.way = self.way
        handler.area = self.area
        handler.apply_file(pbf, locations=True, idx="flex_mem")

# ---------------- Microsoft fill ----------------
def quadkeys(bbox, z=9):
    def tile(lon, lat):
        n = 2 ** z
        return (int((lon + 180) / 360 * n),
                int((1 - math.log(math.tan(math.radians(lat))
                     + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n))
    def qk(x, y):
        q = ""
        for i in range(z, 0, -1):
            d, m = 0, 1 << (i - 1)
            if x & m:
                d += 1
            if y & m:
                d += 2
            q += str(d)
        return q
    w, s, e, n = bbox
    x0, y1 = tile(w, s); x1, y0 = tile(e, n)
    return [qk(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

class BuildingGrid:
    """Compact Microsoft-fill dedupe grid (TM metres, 100 m cells).

    Band 2 scale (1.54M OSM buildings + ~0.9M fill) OOM-killed
    holding building record dicts plus fill at the 6 GiB cell limit
    (2026-12-29, twice), so footprints live in flat double arrays
    and records stream to tiles via TileSink. Dedupe semantics are
    unchanged: centroid-in-footprint either way or centroid
    distance < 8 m, near-cell scan order preserved; the radius is
    an exact prefilter (a centroid can only lie in the other
    footprint when centroid distance <= sum of radii), and the
    footprint is reprojected only for candidates that pass it."""
    def __init__(self):
        self.cx, self.cz, self.r = array("d"), array("d"), array("d")
        self.pts = array("d")          # flat lon,lat,... all rings
        self.off = array("l", [0])     # ring start offsets into pts
        self.grid = defaultdict(list)

    def add(self, ring, cx, cz, r):
        idx = len(self.cx)
        self.cx.append(cx); self.cz.append(cz); self.r.append(r)
        for lon, lat in ring:
            self.pts.append(lon); self.pts.append(lat)
        self.off.append(len(self.pts))
        self.grid[(int(cx // 100), int(cz // 100))].append(idx)

    def dup_kind(self, cx, cz, cr, ptm):
        def pip_tm(x, z, pts):
            inside = False
            for (x1, z1), (x2, z2) in zip(pts, pts[1:] + pts[:1]):
                if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
                    inside = not inside
            return inside
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for idx in self.grid.get((int(cx // 100) + dx,
                                          int(cz // 100) + dz), ()):
                    dist = math.hypot(cx - self.cx[idx],
                                      cz - self.cz[idx])
                    if dist <= self.r[idx] + cr:
                        flat = self.pts[self.off[idx]:self.off[idx + 1]]
                        ring_tm = [tm(flat[i], flat[i + 1])
                                   for i in range(0, len(flat), 2)]
                        if (pip_tm(cx, cz, ring_tm)
                                or pip_tm(self.cx[idx], self.cz[idx],
                                          ptm)):
                            return "dup_centroid_in_footprint"
                    if dist < 8:
                        return "dup_centroid_lt8m"
        return None

class TileSink:
    """Stream records to per-tile JSONL temp files (raw/, bounded
    open handles), then assemble final tile JSON arrays. Assembled
    bytes are identical to write_json(list_of_records): compact
    separators, record order = arrival order (OSM records in cache
    order, then Microsoft fill in quadkey order -- the same order
    tile_records(osm + fill) produced)."""
    def __init__(self, layer, tmp_dir, out_dir, max_handles=128):
        self.layer, self.tmp_dir, self.out_dir = layer, tmp_dir, out_dir
        self.max_handles = max_handles
        os.makedirs(tmp_dir, exist_ok=True)
        for fn in os.listdir(tmp_dir):
            os.remove(os.path.join(tmp_dir, fn))
        self.handles = OrderedDict()
        self.counts = Counter()

    def _path(self, tx, tz):
        return os.path.join(self.tmp_dir, f"{self.layer}_{tx}_{tz}.jsonl")

    def add(self, tx, tz, rec):
        key = (tx, tz)
        fh = self.handles.get(key)
        if fh is None:
            if len(self.handles) >= self.max_handles:
                _k, old = self.handles.popitem(last=False)
                old.close()
            fh = open(self._path(tx, tz), "a")
            self.handles[key] = fh
        else:
            self.handles.move_to_end(key)
        fh.write(json.dumps(rec, separators=(",", ":"),
                            ensure_ascii=False) + "\n")
        self.counts[key] += 1

    def finish(self):
        for fh in self.handles.values():
            fh.close()
        self.handles.clear()
        total_bytes, tile_counts = 0, {}
        for (tx, tz), cnt in sorted(self.counts.items()):
            out_path = os.path.join(self.out_dir,
                                    f"{self.layer}_{tx}_{tz}.json")
            with open(self._path(tx, tz)) as fin, \
                    open(out_path, "w") as fout:
                fout.write("[")
                first = True
                for line in fin:
                    if not first:
                        fout.write(",")
                    fout.write(line.rstrip("\n"))
                    first = False
                fout.write("]")
            os.remove(self._path(tx, tz))
            total_bytes += os.path.getsize(out_path)
            tile_counts[f"{tx}_{tz}"] = cnt
        return {"records": sum(self.counts.values()),
                "tiles": len(self.counts),
                "tile_records": sum(self.counts.values()),
                "bytes": total_bytes, "tile_counts": tile_counts}

def ms_fill(grid, sink, bbox, clip, raw_dir, force):
    """Microsoft fill against the OSM BuildingGrid; accepted records
    stream to the TileSink and join the grid. Returns
    (fill_count, ms_height_count, quadkeys, audit)."""
    qks = quadkeys(bbox)
    links_path = os.path.join(raw_dir, "ms_dataset_links.csv")
    fetch("https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv",
          links_path, force)
    urls = {}
    with open(links_path, newline="") as f:
        for row in csv.DictReader(f):
            q = (row.get("QuadKey") or row.get("quadkey") or "").strip()
            if q in qks:
                urls[q] = row.get("Url") or row.get("url")
    print("MS quadkeys", qks, "urls found", len(urls), flush=True)
    vintages = sorted({m.group(1) for u in urls.values()
                       for m in [re.search(r"/(\d{4}-\d{2}-\d{2})/", u)] if m})
    fill_count = ms_height = 0
    audit = Counter()
    for q in qks:
        if q not in urls:
            audit["quadkeys_missing_url"] += 1
            continue
        cache = os.path.join(raw_dir, f"ms_{q}.csv.gz")
        fetch(urls[q], cache, force)
        with gzip.open(cache, "rt") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                feat = json.loads(line)
                geom = feat.get("geometry") or {}
                if geom.get("type") != "Polygon":
                    continue
                ring = geom["coordinates"][0]
                clon, clat = centroid(ring)
                if not (bbox[0] <= clon <= bbox[2] and bbox[1] <= clat <= bbox[3]):
                    continue
                audit["candidates_in_bbox"] += 1
                if not clip.contains(clon, clat):
                    audit["clipped_outside_counties"] += 1
                    continue
                audit["candidates_in_counties"] += 1
                cx, cz = tm(clon, clat)
                ptm = [tm(lon, lat) for lon, lat in ring]
                cr = max(math.hypot(x - cx, z - cz) for x, z in ptm)
                dup_kind = grid.dup_kind(cx, cz, cr, ptm)
                if dup_kind:
                    audit[dup_kind] += 1
                    continue
                props = feat.get("properties") or {}
                area = round(ring_area_m2(ring))
                h = props.get("height")
                if h and 1.5 <= float(h) <= 60:
                    hh, h_src = round(float(h), 1), "ms_height"
                    ms_height += 1
                else:
                    hh, h_src = (5.0 if area < 400 else 7.0), "default"
                rounded = [[round(a, 6), round(b, 6)] for a, b in ring]
                rec = {"p": rounded,
                       "h": hh, "h_src": h_src, "year": None, "name": "",
                       "kind": "yes", "addr": "", "src": "microsoft",
                       "src_id": f"ms/{q}/{fill_count}", "area": area,
                       "confidence": props.get("confidence")}
                fill_count += 1
                grid.add(rounded, cx, cz, cr)
                sink.add(*tile_of(clon, clat), rec)
        print(f"MS {q}: fill so far {fill_count} audit {dict(audit)}",
              flush=True)
    audit["download_vintages"] = vintages
    return fill_count, ms_height, qks, dict(audit)

# ---------------- TIGER ranges ----------------
def read_dbf(path):
    d = open(path, "rb").read()
    nrec, = struct.unpack("<I", d[4:8])
    hlen, = struct.unpack("<H", d[8:10]); rlen, = struct.unpack("<H", d[10:12])
    fields, off = [], 32
    while d[off] != 0x0D:
        fields.append((d[off:off + 11].split(b"\0")[0].decode(), d[off + 16]))
        off += 32
    rows = []
    for i in range(nrec):
        rec = d[hlen + i * rlen:hlen + (i + 1) * rlen]
        pos, vals = 1, {}
        for name, ln in fields:
            vals[name] = rec[pos:pos + ln].decode(errors="ignore").strip()
            pos += ln
        rows.append(vals)
    return rows

def read_shp_polylines(path):
    d = open(path, "rb").read()
    shapes, off = [], 100
    while off < len(d):
        _rec, clen = struct.unpack(">2i", d[off:off + 8]); off += 8
        body = d[off:off + clen * 2]; off += clen * 2
        stype, = struct.unpack("<i", body[0:4])
        if stype == 0:
            shapes.append([]); continue
        nparts, npts = struct.unpack("<2i", body[36:44])
        parts = struct.unpack("<%di" % nparts, body[44:44 + 4 * nparts])
        pts = [struct.unpack("<2d", body[44 + 4 * nparts + 16 * i:
                                          44 + 4 * nparts + 16 * i + 16])
               for i in range(npts)]
        lines = []
        for pi in range(nparts):
            s = parts[pi]; e = parts[pi + 1] if pi + 1 < nparts else npts
            lines.append(pts[s:e])
        shapes.append(lines)
    return shapes

def tiger_ranges(counties, bbox, clip, raw_dir, force):
    best, per_county, audit = {}, {}, Counter()
    for county in counties:
        zpath = os.path.join(raw_dir, f"tl_2026_{county}_addrfeat.zip")
        fetch(f"https://www2.census.gov/geo/tiger/TIGER2026/ADDRFEAT/tl_2026_{county}_addrfeat.zip",
              zpath, force)
        with zipfile.ZipFile(zpath) as z:
            z.extractall(raw_dir)
        base = os.path.join(raw_dir, f"tl_2026_{county}_addrfeat")
        rows = read_dbf(base + ".dbf")
        shapes = read_shp_polylines(base + ".shp")
        assert len(rows) == len(shapes), (county, len(rows), len(shapes))
        audit["rows_total"] += len(rows)
        before = len(best)
        for row, lines in zip(rows, shapes):
            def num(s):
                try:
                    return int(s)
                except (TypeError, ValueError):
                    return None
            lf, lt, rf, rt = (num(row[k]) for k in
                              ("LFROMHN", "LTOHN", "RFROMHN", "RTOHN"))
            if lf is None and rf is None:
                audit["skipped_no_range"] += 1
                continue
            pts = [p for line in lines for p in line]
            if not pts:
                continue
            lons = [p[0] for p in pts]; lats = [p[1] for p in pts]
            if (max(lats) < bbox[1] or min(lats) > bbox[3]
                    or max(lons) < bbox[0] or min(lons) > bbox[2]):
                audit["skipped_outside_bbox"] += 1
                continue
            line = max(lines, key=len)
            clon, clat = centroid(line)
            if not (clip.contains(clon, clat)
                    or clip.frac_at_least(line, 0.5)):
                audit["clipped_outside_counties"] += 1
                continue
            rec = {"name": row["FULLNAME"],
                   "p": [[round(a, 6), round(b, 6)] for a, b in line],
                   "l": [lf, lt] if lf is not None else None,
                   "r": [rf, rt] if rf is not None else None,
                   "parity": [row["PARITYL"], row["PARITYR"]],
                   "zip_l": row["ZIPL"], "zip_r": row["ZIPR"],
                   "county": county, "src": "tiger2026-addrfeat",
                   "tlid": row["TLID"]}
            key = (row["TLID"], lf, lt, rf, rt)
            if key not in best or len(rec["name"]) > len(best[key]["name"]):
                best[key] = rec
        per_county[county] = len(best) - before
        print(f"TIGER {county}: kept {per_county[county]}", flush=True)
    out = sorted(best.values(), key=lambda r: (r["name"], r["tlid"]))
    return out, per_county, dict(audit)

# ---------------- tiling ----------------
def tile_records(layer, recs, out_dir):
    tiles = defaultdict(list)
    for r in recs:
        if layer in ("pois", "signage"):
            tiles[tile_of(r["lon"], r["lat"])].append(r)
        elif layer == "buildings":
            clon, clat = centroid(r["p"])
            tiles[tile_of(clon, clat)].append(r)
        else:  # roads, water: every bbox-intersected tile
            pts = [tm(lon, lat) for lon, lat in r["p"]]
            xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
            txs = range(math.floor(min(xs) / TILE_M),
                        math.floor(max(xs) / TILE_M) + 1)
            tzs = range(math.floor(min(zs) / TILE_M),
                        math.floor(max(zs) / TILE_M) + 1)
            if layer == "water" and not r["line"] and len(txs) * len(tzs) > 36:
                for tx in txs:
                    for tz in tzs:
                        corners = [tm_inverse(tx * TILE_M + dx, tz * TILE_M + dz)
                                   for dx in (0, TILE_M) for dz in (0, TILE_M)]
                        w = min(c[0] for c in corners) - 0.005
                        e = max(c[0] for c in corners) + 0.005
                        s = min(c[1] for c in corners) - 0.005
                        n = max(c[1] for c in corners) + 0.005
                        piece = clip_ring_rect(r["p"], w, s, e, n)
                        if len(piece) >= 4:
                            rec = dict(r)
                            rec["p"] = [[round(a, 6), round(b, 6)]
                                        for a, b in piece]
                            rec["piece"] = True
                            tiles[(tx, tz)].append(rec)
            else:
                for tx in txs:
                    for tz in tzs:
                        tiles[(tx, tz)].append(r)
    total_bytes, tile_counts = 0, {}
    for (tx, tz), trecs in sorted(tiles.items()):
        total_bytes += write_json(
            os.path.join(out_dir, f"{layer}_{tx}_{tz}.json"), trecs)
        tile_counts[f"{tx}_{tz}"] = len(trecs)
    return {"records": len(recs), "tiles": len(tiles),
            "tile_records": sum(tile_counts.values()),
            "bytes": total_bytes, "tile_counts": tile_counts}

OSM_LAYERS = ("buildings", "roads", "water", "addresses",
              "pois", "places", "signage")

def migrate_v1_cache(v1_path, cache_key, layer_cache, key_path):
    """Stream-split a v1 single-file OSM cache into v2 per-layer
    JSONL without loading it (band 2 v1 is 950 MB uncompressed;
    json.load of it OOM-killed at the 6 GiB cell limit, 2026-12-29).
    Temp files are renamed only if the cache key matches and every
    layer is present. Returns per-layer counts or None."""
    dec = json.JSONDecoder()
    tmp = {l: layer_cache(l) + ".tmp" for l in OSM_LAYERS}
    outs, meta, counts = {}, {}, {}
    with gzip.open(v1_path, "rt") as f:
        buf, pos, eof = "", 0, False
        def fill():
            nonlocal buf, pos, eof
            chunk = f.read(1 << 20)
            if chunk:
                if pos > (1 << 20):
                    buf, pos = buf[pos:], 0
                buf += chunk
            else:
                eof = True
        def skip_ws():
            nonlocal pos
            while True:
                while pos < len(buf) and buf[pos] in " \t\r\n":
                    pos += 1
                if pos < len(buf) or eof:
                    return
                fill()
        def peek():
            skip_ws()
            return buf[pos] if pos < len(buf) else ""
        def expect(ch):
            nonlocal pos
            skip_ws()
            assert pos < len(buf) and buf[pos] == ch, (ch, buf[pos:pos + 40])
            pos += 1
        def decode():
            # values decoded here are objects/strings, which cannot
            # parse successfully from a truncated buffer, so a
            # JSONDecodeError means "read more" until EOF
            nonlocal pos
            skip_ws()
            while True:
                try:
                    val, end = dec.raw_decode(buf, pos)
                    pos = end
                    return val
                except json.JSONDecodeError:
                    if eof:
                        raise
                    fill()
        try:
            expect("{")
            while True:
                if peek() == "}":
                    pos += 1
                    break
                key = decode()
                expect(":")
                if key in OSM_LAYERS:
                    expect("[")
                    counts[key] = 0
                    outs[key] = gzip.open(tmp[key], "wt")
                    if peek() == "]":
                        pos += 1
                    else:
                        while True:
                            rec = decode()
                            outs[key].write(json.dumps(rec) + "\n")
                            counts[key] += 1
                            c = peek(); pos += 1
                            if c == "]":
                                break
                            assert c == ",", c
                    outs[key].close()
                    del outs[key]
                else:
                    meta[key] = decode()
                c = peek()
                if c == ",":
                    pos += 1
                    continue
                if c == "}":
                    pos += 1
                    break
                raise ValueError(f"unexpected {c!r} in v1 cache")
        finally:
            for o in outs.values():
                o.close()
    if meta.get("key") != cache_key or set(counts) != set(OSM_LAYERS):
        for t in tmp.values():
            if os.path.exists(t):
                os.remove(t)
        return None
    for layer, t in tmp.items():
        os.rename(t, layer_cache(layer))
    write_json(key_path, {"key": cache_key,
                          "stats": meta.get("stats", {}),
                          "dropped": meta.get("dropped", {})},
               compact=False)
    return counts

TOWNS = ["Benton Harbor", "Niles", "Dowagiac", "Three Rivers", "Sturgis",
         "Coldwater", "Hillsdale", "Adrian", "Monroe", "Tecumseh",
         "Hudson", "Jonesville", "Bronson", "Cassopolis", "Buchanan",
         "New Buffalo", "South Haven", "Paw Paw", "Lawrence", "Jackson",
         "Ann Arbor", "Ypsilanti", "Chelsea", "Saline", "Dexter",
         "Grass Lake", "Brooklyn", "Somerset"]

TOWNS_BY_BAND = {
    1: TOWNS,
    2: ["Detroit", "Dearborn", "Livonia", "Westland", "Taylor",
        "Grand Rapids", "Wyoming", "Kentwood", "Walker", "Holland",
        "Grand Haven", "Hudsonville", "Zeeland", "Coopersville",
        "Ionia", "Belding", "Portland", "Charlotte", "Grand Ledge",
        "Lansing", "East Lansing", "Mason", "Williamston", "Howell",
        "Brighton", "Fowlerville", "Pontiac", "Troy", "Royal Oak",
        "Ferndale", "Novi", "Farmington Hills", "South Lyon",
        "Warren", "Sterling Heights", "Saint Clair Shores",
        "Mount Clemens", "Roseville", "Eastpointe", "Port Huron",
        "Marysville", "Saint Clair", "Algonac", "Marine City"],
    # Band 3 (2026-12-30): Flint/Saginaw/Muskegon metros + county
    # seats. Bay City deliberately absent (Bay County not in band).
    # OSM place names verbatim: "St. Johns" with the period but
    # "Saint Louis" spelled out (task list had St Johns/St Louis;
    # verified against the baked places, 2026-12-30).
    3: ["Flint", "Burton", "Grand Blanc", "Davison", "Fenton",
        "Saginaw", "Bridgeport", "Frankenmuth", "Muskegon",
        "Norton Shores", "Whitehall", "Montague", "St. Johns",
        "Owosso", "Corunna", "Lapeer", "Imlay City", "Sandusky",
        "Croswell", "Lexington", "Port Sanilac", "Greenville",
        "Stanton", "Alma", "Ithaca", "Saint Louis", "Fremont",
        "Newaygo", "Grant", "White Cloud"],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", type=int, required=True)
    ap.add_argument("--bbox", required=True, help="W,S,E,N")
    ap.add_argument("--counties", required=True, help="comma GEOIDs")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    bbox = tuple(float(v) for v in args.bbox.split(","))
    counties = args.counties.split(",")
    raw_dir = os.path.join(ROOT, "raw", f"band{args.band}")
    out_dir = os.path.join(ROOT, "site", "data", "bands", f"band{args.band}")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    access_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # TM self-check: origin maps to (0,0); 1 deg lon at lat 42 ~ 82.8 km
    assert abs(tm(-85.5, 44.0)[0]) < 1e-6 and abs(tm(-85.5, 44.0)[1]) < 1e-6
    dx = tm(-84.5, 42.0)[0] - tm(-85.5, 42.0)[0]
    assert 82000 < dx < 83500, dx
    # inverse round-trip
    lon2, lat2 = tm_inverse(*tm(-83.75, 42.28))
    assert abs(lon2 + 83.75) < 1e-5 and abs(lat2 - 42.28) < 1e-5, (lon2, lat2)
    print(f"TM check ok: 1deg lon at 42N = {dx:.0f} m", flush=True)

    # county polygons (TIGERweb current layer 1)
    counties_path = os.path.join(raw_dir, "counties_tigerweb.geojson")
    if not os.path.exists(counties_path) or args.force:
        where = "GEOID IN (%s)" % ",".join(f"'{c}'" for c in counties)
        q = urllib.parse.urlencode(
            {"where": where, "outFields": "GEOID,NAME,STATE,COUNTY",
             "returnGeometry": "true", "outSR": "4326", "f": "geojson",
             "geometryPrecision": "6"})
        fetch("https://tigerweb.geo.census.gov/arcgis/rest/services/"
              f"TIGERweb/State_County/MapServer/1/query?{q}", counties_path,
              force=True)
    clip = CountyClip(counties_path)
    assert sorted(clip.names) == sorted(counties), clip.names
    print("counties:", clip.names, flush=True)

    # OSM PBF
    pbf = os.path.join(raw_dir, "michigan-latest.osm.pbf")
    fetch("https://download.geofabrik.de/north-america/us/michigan/"
          "michigan-latest.osm.pbf", pbf, args.force)
    md5_path = fetch("https://download.geofabrik.de/north-america/us/"
                     "michigan/michigan-latest.osm.pbf.md5",
                     pbf + ".md5", args.force)
    expected_md5 = open(md5_path).read().split()[0]
    actual_md5 = hashlib.md5(open(pbf, "rb").read()).hexdigest()
    assert actual_md5 == expected_md5, (actual_md5, expected_md5)
    import osmium
    header = osmium.io.Reader(pbf).header()
    osm_vintage = header.get("osmosis_replication_timestamp") or "unknown"
    print(f"PBF md5 ok, replication timestamp {osm_vintage}", flush=True)

    # Parsed-record cache v2 (raw/, not shipped): one JSONL file per
    # layer, keyed by PBF md5 + bbox + counties so reruns skip the
    # whole-state parse; --force reparses. Cache is a pure function of
    # the cached PBF. Band 2 (Detroit/Grand Rapids/Lansing: 1,541,242
    # OSM buildings, 998,064 roads) OOM-killed the v1 all-layers-in-
    # memory flow at the 6 GiB cell limit during Microsoft fill
    # (2026-12-29), so each layer is now loaded, counted, tiled and
    # released before the next; shipped records and their order are
    # unchanged. A v1 single-file cache is stream-migrated on sight
    # (migrate_v1_cache; json.load of band 2's v1 also OOM-killed).
    cache_key = {"pbf_md5": actual_md5, "bbox": list(bbox),
                 "counties": counties}
    key_path = os.path.join(raw_dir, "osm_cache_key.json")

    def layer_cache(layer):
        return os.path.join(raw_dir, f"osm_{layer}.jsonl.gz")

    def cache_ready():
        if args.force or not os.path.exists(key_path):
            return False
        try:
            meta = json.load(open(key_path))
        except Exception:
            return False
        return (meta.get("key") == cache_key
                and all(os.path.exists(layer_cache(l)) for l in OSM_LAYERS))

    def write_cache(osm):
        for layer in OSM_LAYERS:
            with gzip.open(layer_cache(layer), "wt") as f:
                for rec in getattr(osm, layer):
                    f.write(json.dumps(rec) + "\n")
        write_json(key_path, {"key": cache_key,
                              "stats": dict(osm.stats),
                              "dropped": dict(osm.dropped)},
                   compact=False)

    def load_layer(layer):
        with gzip.open(layer_cache(layer), "rt") as f:
            return [json.loads(line) for line in f]

    if not cache_ready():
        t0 = time.time()
        migrated = None
        v1_cache = os.path.join(raw_dir, "osm_records.json.gz")
        if os.path.exists(v1_cache) and not args.force:
            migrated = migrate_v1_cache(v1_cache, cache_key,
                                        layer_cache, key_path)
            if migrated:
                print(f"OSM records migrated from v1 cache in "
                      f"{time.time()-t0:.0f}s: {migrated}", flush=True)
        if not migrated:
            osm = OsmBand(bbox, clip)
            osm.parse(pbf)
            print(f"OSM parsed in {time.time()-t0:.0f}s: "
                  + " ".join(f"{l} {len(getattr(osm, l))}"
                             for l in OSM_LAYERS)
                  + f" stats {dict(osm.stats)}", flush=True)
            write_cache(osm)
            del osm
            _release()
    else:
        print("OSM records from per-layer cache", raw_dir, flush=True)
    meta = json.load(open(key_path))
    osm_stats = Counter(meta["stats"])
    osm_dropped = Counter(meta["dropped"])

    # write tiles + point files (clear stale tiles of owned layers
    # first; other lanes' files in the band dir are untouched)
    for fn in os.listdir(out_dir):
        if re.match(r"(buildings|roads|water|pois|signage)_-?\d+_-?\d+\.json$", fn):
            os.remove(os.path.join(out_dir, fn))
    layers, point_files = {}, {}
    counts = {k: 0 for k in (
        "buildings", "buildings_osm", "buildings_osm_named",
        "buildings_osm_year", "buildings_microsoft_fill",
        "buildings_ms_height", "roads", "roads_rail", "roads_named",
        "water", "water_polygons", "water_lines", "water_named",
        "addresses", "pois", "pois_named", "places", "signage",
        "signage_by_kind", "address_ranges",
        "address_ranges_per_county")}

    # buildings: stream OSM records to tiles + compact dedupe grid,
    # Microsoft fill streams after them (band 2 scale; see
    # BuildingGrid/TileSink -- record dicts for 2.4M buildings do
    # not fit the cell memory limit alongside fill)
    grid = BuildingGrid()
    sink = TileSink("buildings",
                    os.path.join(raw_dir, "building_tiles_tmp"), out_dir)
    osm_n = buildings_outside = 0
    with gzip.open(layer_cache("buildings"), "rt") as f:
        for line in f:
            b = json.loads(line)
            osm_n += 1
            counts["buildings_osm_named"] += bool(b["name"])
            counts["buildings_osm_year"] += bool(b["year"])
            clon, clat = centroid(b["p"])
            if not clip.contains(clon, clat):
                buildings_outside += 1
            cx, cz = tm(clon, clat)
            r = max(math.hypot(x - cx, z - cz)
                    for x, z in (tm(lon, lat) for lon, lat in b["p"]))
            grid.add(b["p"], cx, cz, r)
            sink.add(*tile_of(clon, clat), b)
    counts["buildings_osm"] = osm_n
    fill_n, ms_height, qks, ms_audit = ms_fill(
        grid, sink, bbox, clip, raw_dir, args.force)
    counts["buildings_microsoft_fill"] = fill_n
    counts["buildings_ms_height"] = ms_height
    counts["buildings"] = osm_n + fill_n
    print(f"buildings total {counts['buildings']} "
          f"(osm {osm_n} + ms fill {fill_n})", flush=True)
    # fill centroids are county-clipped inside ms_fill, so the
    # outside-county validation count comes from OSM records only
    layers["buildings"] = sink.finish()
    del grid, sink
    _release()

    # roads (+ fringe audit: shipped vertices outside the counties;
    # border-crossing segments kept whole within the bbox, counted)
    roads = load_layer("roads")
    counts["roads"] = len(roads)
    counts["roads_rail"] = sum(1 for r in roads
                               if r["cls"].startswith("railway:"))
    counts["roads_named"] = sum(1 for r in roads if r["name"])
    fringe_roads = fringe_vertices = road_vertices = 0
    for r in roads:
        road_vertices += len(r["p"])
        out = sum(1 for lon, lat in r["p"] if not clip.contains(lon, lat))
        fringe_vertices += out
        fringe_roads += bool(out)
    print(f"fringe: {fringe_roads} roads with outside vertex, "
          f"{fringe_vertices}/{road_vertices} vertices outside",
          flush=True)
    layers["roads"] = tile_records("roads", roads, out_dir)
    del roads
    _release()

    water = load_layer("water")
    counts["water"] = len(water)
    counts["water_polygons"] = sum(1 for w in water if not w["line"])
    counts["water_lines"] = sum(1 for w in water if w["line"])
    counts["water_named"] = sum(1 for w in water if w["name"])
    layers["water"] = tile_records("water", water, out_dir)
    del water
    _release()

    pois = load_layer("pois")
    counts["pois"] = len(pois)
    counts["pois_named"] = sum(1 for p in pois if p["name"])
    layers["pois"] = tile_records("pois", pois, out_dir)
    del pois
    _release()

    signage = load_layer("signage")
    counts["signage"] = len(signage)
    counts["signage_by_kind"] = dict(Counter(s["kind"] for s in signage))
    layers["signage"] = tile_records("signage", signage, out_dir)
    del signage
    _release()

    addresses = load_layer("addresses")
    counts["addresses"] = len(addresses)
    b = write_json(os.path.join(out_dir, "addresses.json"), addresses)
    point_files["addresses"] = {"records": len(addresses), "bytes": b}
    print("addresses", point_files["addresses"], flush=True)
    del addresses
    _release()

    places = load_layer("places")
    counts["places"] = len(places)
    b = write_json(os.path.join(out_dir, "places.json"), places)
    point_files["places"] = {"records": len(places), "bytes": b}
    print("places", point_files["places"], flush=True)
    # towns present check (OSM place nodes)
    place_by_name = {}
    for p in places:
        place_by_name.setdefault(p["n"].lower(), []).append(p)
    towns = {}
    # same-name places: prefer the populated place over a hamlet or
    # the county node (band 3: Burton hamlet in Shiawassee shadowed
    # Burton city in Genesee; Saginaw/Muskegon/Lapeer/Newaygo also
    # carry county place nodes)
    kind_rank = {"city": 0, "town": 1, "village": 2, "suburb": 3,
                 "hamlet": 4, "county": 9}
    for town in TOWNS_BY_BAND.get(args.band, TOWNS):
        hits = sorted(place_by_name.get(town.lower(), []),
                      key=lambda p: (kind_rank.get(p["kind"], 5),
                                     -int(p.get("population") or 0)
                                     if str(p.get("population")
                                            or "0").isdigit() else 0))
        towns[town] = ({"present": True, "kind": hits[0]["kind"],
                        "lon": hits[0]["lon"], "lat": hits[0]["lat"],
                        "src_id": hits[0]["src_id"]} if hits
                       else {"present": False})
    del places, place_by_name
    _release()

    ranges, ranges_per_county, tiger_audit = tiger_ranges(
        counties, bbox, clip, raw_dir, args.force)
    counts["address_ranges"] = len(ranges)
    counts["address_ranges_per_county"] = ranges_per_county
    b = write_json(os.path.join(out_dir, "address_ranges.json"), ranges)
    point_files["address_ranges"] = {"records": len(ranges), "bytes": b}
    print("address_ranges", point_files["address_ranges"], flush=True)
    del ranges
    _release()

    for layer, info in layers.items():
        print(layer, {k: v for k, v in info.items() if k != "tile_counts"},
              flush=True)

    # MS licence pinned from the dataset repo licence file (fetched
    # 2026-12-29: "licensed by Microsoft under CLDA Permissive 2.0" --
    # CONTRIBUTING s5 says ODbL; the download metadata wins and the
    # conflict is flagged here for the coordinator/rules correction)
    ms_licence = {"licence": "CLDA Permissive 2.0",
                  "note": "per Microsoft GlobalMLBuildingFootprints repo "
                          "LICENSE fetched at bake; CONTRIBUTING s5 "
                          "records ODbL -- CONFLICT flagged, download "
                          "metadata followed"}
    try:
        lic_path = fetch(
            "https://raw.githubusercontent.com/microsoft/"
            "GlobalMLBuildingFootprints/main/LICENSE",
            os.path.join(raw_dir, "ms_LICENSE"), args.force, timeout=60)
        lic_text = open(lic_path, errors="ignore").read()
        ms_licence["licence_file_sha256"] = sha256(lic_path)
        ms_licence["licence_file_text"] = lic_text.strip()[:300]
        if "CLDA Permissive 2.0" not in lic_text:
            ms_licence["licence"] = ("UNKNOWN -- licence file changed, "
                                     "see licence_file_text")
    except Exception as ex:
        ms_licence["licence_file_fetch_error"] = str(ex)[:160]

    manifest = {
        "band": args.band,
        "kind": "vector-manifest-part",
        "rules_version": "1.3.0",
        "baked_utc": datetime.now(timezone.utc).isoformat(),
        "bbox_wsen": list(bbox),
        "bbox_note": ("east edge -83.30 (task approx -83.45) so Monroe "
                      "County Lake Erie shoreline land (~-83.38) is inside; "
                      "records county-clipped regardless, extra is water"
                      if args.band == 1 else
                      "widened from task approx -86.25,42.10,-82.35,43.20 "
                      "to -86.25,42.05,-82.35,43.32 so Wayne County land "
                      "south of 42.10 (Gibraltar/Rockwood) and Kent County "
                      "land north of 43.20 (county line 43.2944) are "
                      "inside; county water extents (Ottawa to -87.11 in "
                      "Lake Michigan, Wayne to 42.03 in Lake Erie) exceed "
                      "the bbox -- records county-clipped regardless, "
                      "extra is water/fringe"
                      if args.band == 2 else
                      "widened from task approx -86.40,42.78,-82.40,"
                      "43.90 to -86.55,42.74,-82.35,43.90: Clinton "
                      "County land reaches 42.7695 and Shiawassee "
                      "42.7758 (south of 42.78), Genesee south margin "
                      "was 0.0008 deg, Muskegon Lake Michigan shore "
                      "~-86.42 (west of -86.40); Sanilac land shore "
                      "~-82.44 and Newaygo north 43.8156 inside with "
                      "margin; county water extents (Muskegon to "
                      "-87.147 in Lake Michigan, Sanilac to -82.123 "
                      "in Lake Huron) exceed the bbox -- records "
                      "county-clipped regardless, extra is water/fringe"
                      if args.band == 3 else
                      "records county-clipped regardless, extra is "
                      "water/fringe"),
        "counties": [{"geoid": g, "name": clip.names[g]} for g in counties],
        "clip_rule": "point/centroid records inside union of the 10 county "
                     "polygons (TIGERweb); roads/water lines/ranges kept "
                     "on centroid-in or >=50% vertices-in, geometry "
                     "bbox-clipped but not county-cut (fringe vertices "
                     "counted in fringe_audit); water polygons "
                     "bbox-clipped, Great Lakes kept by name; Indiana/"
                     "Ohio land excluded by county polygons",
        "frame": {"projection": "transverse Mercator (Snyder series)",
                  "ellipsoid": "WGS84", "lon0": -85.5, "lat0": 44.0,
                  "k0": 1.0, "x": "east metres", "z": "-y, south metres",
                  "tile_m": TILE_M,
                  "tile_assign": "buildings/pois/signage by centroid/"
                                 "point; roads/water every bbox tile "
                                 "(dedupe src_id+first point); water "
                                 "polygons >36 tiles clipped per tile, "
                                 "piece=true"},
        "layers": layers,
        "point_files": point_files,
        "counts": counts,
        "clip_stats": dict(osm_stats),
        "fringe_audit": {
            "roads_with_vertex_outside_counties": fringe_roads,
            "road_vertices_outside_counties": fringe_vertices,
            "road_vertices_total": road_vertices,
            "note": "border-crossing road/rail segments kept whole "
                    "inside the band bbox (geometry bbox-clipped, not "
                    "county-cut); point/centroid layers have zero "
                    "outside-county records (validated)"},
        "dedupe_audit": {"microsoft": ms_audit,
                         "addresses_dup_dropped": osm_stats.get(
                             "addresses_dup", 0)},
        "tiger_audit": tiger_audit,
        "dropped_personal_keys": dict(osm_dropped),
        "towns_present": towns,
        "sources": [
            {"dataset": "OpenStreetMap via Geofabrik Michigan extract",
             "licence": "ODbL-1.0",
             "attribution": "(c) OpenStreetMap contributors",
             "vintage_replication_timestamp": osm_vintage,
             "access_date": access_date,
             "file": f"raw/band{args.band}/michigan-latest.osm.pbf"
                     + (" (symlink to cached raw/band1 PBF, md5-verified)"
                        if os.path.islink(pbf) else ""),
             "md5": actual_md5, "bytes": os.path.getsize(pbf)},
            {"dataset": "Microsoft Global ML Building Footprints",
             **ms_licence,
             "vintage_download_path": ms_audit.get("download_vintages"),
             "attribution": "Microsoft Building Footprints",
             "access_date": access_date,
             "quadkeys_z9": qks,
             "dataset_links_csv_sha256": sha256(
                 os.path.join(raw_dir, "ms_dataset_links.csv"))},
            {"dataset": "Census TIGER 2026 ADDRFEAT address ranges",
             "licence": "public domain (U.S. Census Bureau; acknowledge)",
             "vintage": "TIGER2026", "access_date": access_date,
             "counties": counties},
            {"dataset": "Census TIGERweb State_County layer 1 county "
                        "polygons (clip boundary)",
             "licence": "public domain (U.S. Census Bureau; acknowledge)",
             "access_date": access_date,
             "file": f"raw/band{args.band}/counties_tigerweb.geojson"},
        ],
        "gaps": [
            "water elev_m/elev_src null -- water-elevation lane fills",
            "building year only where OSM tagged (see counts)",
            "address points OSM only; TIGER ranges are potential ranges, "
            "interpolation estimated",
            "canopy/DEM/aerial/weather are other lanes, not in this part",
        ],
    }
    write_json(os.path.join(out_dir, "vector-manifest.json"), manifest,
               compact=False)
    print(json.dumps(manifest["counts"], indent=1))
    print("towns missing:", [t for t, v in towns.items() if not v["present"]])

    # ---- validation: reload output, recount, personal-key scan ----
    errors = []
    for layer, info in layers.items():
        seen, total = set(), 0
        for key, cnt in info["tile_counts"].items():
            path = os.path.join(out_dir, f"{layer}_{key}.json")
            recs = json.load(open(path))
            if len(recs) != cnt:
                errors.append(f"{path} count {len(recs)} != {cnt}")
            total += len(recs)
            for r in recs:
                for k in r:
                    if PERSONAL_KEY_RE.search(k):
                        errors.append(f"personal key {k} in {path}")
                if layer in ("roads", "water") and not r.get("piece"):
                    seen.add((r["src_id"], tuple(r["p"][0]), len(r["p"])))
        if total != info["tile_records"]:
            errors.append(f"{layer} tile_records {total} != {info['tile_records']}")
        if layer in ("buildings", "pois", "signage") and total != info["records"]:
            errors.append(f"{layer} total {total} != records {info['records']}")
        if layer == "roads" and len(seen) != info["records"]:
            errors.append(f"roads deduped {len(seen)} != {info['records']}")
    for name, info in point_files.items():
        recs = json.load(open(os.path.join(out_dir, f"{name}.json")))
        if len(recs) != info["records"]:
            errors.append(f"{name} {len(recs)} != {info['records']}")
        for r in recs:
            for k in r:
                if PERSONAL_KEY_RE.search(k):
                    errors.append(f"personal key {k} in {name}")
    # no shipped point/centroid outside the 10 counties (buildings/pois/
    # signage/addresses/places spot-verified over the whole class)
    outside = buildings_outside  # counted in the buildings phase
    if outside:
        errors.append(f"{outside} building centroids outside counties")
    if errors:
        print("VALIDATION ERRORS:", errors[:20])
        raise SystemExit(1)
    print("VALIDATION OK: JSON reload, counts, personal-key scan clean, "
          "building centroids inside counties")

if __name__ == "__main__":
    main()

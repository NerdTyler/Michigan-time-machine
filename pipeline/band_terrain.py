#!/usr/bin/env python3
"""Band terrain / canopy / wetlands / weather / water-elevation lane.

Generic south-to-north band builder (the maintainer 2026-12-29 "expand the map,
start from the bottom and work up"; coordinator EXPAND-BOTTOM-UP file).
Default scope = Band 1 as limited by the maintainer 2026-12-29 11:00 ET to TEN
counties only: Berrien, Cass, St. Joseph, Branch, Hillsdale, Lenawee,
Monroe, Van Buren, Jackson, Washtenaw (full extents, bbox approx
lon -86.85..-83.45, lat 41.69..42.55, sparse land tiles). No Wayne /
no 11th county. Other bands reuse this script with --band/--counties/
--bbox/--stations.

Frame (STATEWIDE-DESIGN-2026-12-28 s2, Argutus Flight contract):
ellipsoidal transverse Mercator WGS84, lon0=-85.5, lat0=44.0, k0=1,
x east metres, z SOUTH metres. Tiles are TM-aligned squares addressed
by (tx,tz) = (floor(x/tile_m), floor(z/tile_m)).

Outputs owned by this lane (coordinator owns manifest/index/version):
  site/data/bands/<band>/dem/index.json + dem/<tx>_<tz>.bin
      8 km tiles, 201x201 nodes, 40 m posting, uint16 LE decimetres
      above datum_m=100 (nodata 65535), row 0 = north (smallest z),
      node (col,row) at x=tx*8000+col*40, z=tz*8000+row*40.
  site/data/bands/<band>/canopy.json
      4 km tiles {tx_tz:{tcc_mean_pct, grid_b64}}; grid = 20x20 cells
      of 200 m, uint8 percent canopy, 255=nodata, row-major N->S,
      base64. Plus era anchors + placement audit.
  site/data/bands/<band>/wetlands_<tx>_<tz>.json
      4 km tiles, plain record list [{p:[[lon,lat]...],kind,attr,
      acres[,holes]}] (detail-tile list convention), sparse: only
      non-empty tiles written.
  site/data/bands/<band>/weather.json
      GHCN-Daily pack, format identical to site/data/weather.json
      (pipeline/parity_weather_daily.py parse() reused verbatim).
  site/data/bands/<band>/water-elev.json
      {elevations:{src_id:{elev_m,elev_src}}, samples:[...]}.
      elevations filled only if vector water_<tx>_<tz>.json tiles
      exist at run time; otherwise empty + merge step documented.
Raw caches/audit under raw/<band>-terrain/ (never shipped).

Sources / licences (all open, retrieved date stamped in outputs):
  DEM     USGS 3DEP National Map ImageServer exportImage, EPSG:3857
          only (4326 silently expands an axis - fetch_dem.py lesson),
          F32, tiepoint/scale asserted per block export. Public domain.
  Canopy  USDA Forest Service NLCD Tree Canopy Cover via GeoPlatform
          ImageServer Vegetation/USFS_EDW_NLCD_TCC_CONUS, 2021 vintage
          (same vintage as pipeline/canopy_proof.py proof). Public.
  Wetland USFWS National Wetlands Inventory, Wetlands MapServer
          layer 0 query (www.fws.gov/wetlandsmapservice), simplified
          server-side maxAllowableOffset=0.00008 deg, precision 5dp.
          Public; acknowledgement requested by USFWS/NWI.
  Weather NOAA NCEI GHCN-Daily per-station access CSVs. Public.
  Water   USGS NHD large-scale waterbody/flowline (hydro.nationalmap
          .gov) for named-sample geometry + ELEVATION field; DEM
          interior-median estimator (docs/water-accuracy.md).
  County  Census TIGERweb State_County layer 13 polygons (inclusion
          test only, not shipped). Public domain.

Land/coast rule (stated, audited): a DEM/canopy tile is a candidate
iff a 500 m sample lattice over the tile hits >=1 point inside one of
the named county polygons (TIGERweb; county polygons extend into the
Great Lakes, so that alone is not land). A DEM tile is KEPT iff also
valid_pct>=50 and elev range (max-min) > 0.4 m -- open Great Lakes
surface in 3DEP is hydro-flattened flat (probed 2026-12-29: Lake
Michigan 175.9 m, Lake Erie 173.8 m NAVD88, range ~0), so pure-lake
tiles drop and are listed in dem/index.json dropped_lake_tiles.
Canopy tile kept iff candidate and (parent 8 km DEM tile kept or
tcc_mean_pct > 0). Wetland record kept iff polygon centroid inside a
named county; assigned to the 4 km tile containing its centroid
(polygons crossing a tile edge ship whole in the centroid tile).

Tiers never blended: DEM/TCC/NWI/GHCN/NHD-ELEVATION = documented
measurements; DEM-resample, canopy grid aggregation, wetland
simplification, water DEM-median elev = estimated, labelled as such.
"""
import argparse, base64, datetime, gzip, io, json, math, os, statistics
import sys, time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UA, write_json  # noqa: E402

TODAY = datetime.date.today().isoformat()

DEFAULT_COUNTIES = ["Berrien", "Cass", "St. Joseph", "Branch",
                    "Hillsdale", "Lenawee", "Monroe", "Van Buren",
                    "Jackson", "Washtenaw"]
DEFAULT_BBOX = (-86.85, 41.69, -83.45, 42.55)  # w,s,e,n (the maintainer limit)

# GHCN anchors for the 10 counties: long-record, geographically spread,
# chosen from ghcnd-stations/inventory filtered to the band bbox
# 2026-12-29 (372 MI stations in box, 106 with TMAX). Inventory spans:
#  USC00200710 BENTON HARBOR AP   1893-2026  Berrien (lake shore W)
#  USC00207690 S HAVEN           1895-2019  Van Buren (ended 2019)
#  USC00208184 THREE RIVERS      1895-2026  St. Joseph (Cass flanked)
#  USC00201675 COLDWATER ST SCH  1897-2026  Branch
#  USC00200032 ADRIAN 2 NNE      1887-2026  Lenawee (longest in band)
#  USC00205558 MONROE            1917-2003  Monroe (successor
#        USC00205563 2003-2020 also ended; no current TMAX at Monroe)
#  USW00014833 JACKSON REYNOLDS  1948-2026  Jackson
#  USC00200230 ANN ARBOR U OF M  1891-2026  Washtenaw (Ypsilanti
#        covered by this + Willow Run USW00014853 1948-2026 if a
#        9th station is ever allowed; cap here is 8)
DEFAULT_STATIONS = ["USC00200710", "USC00207690", "USC00208184",
                    "USC00201675", "USC00200032", "USC00205558",
                    "USW00014833", "USC00200230"]

DEM_URL = ("https://elevation.nationalmap.gov/arcgis/rest/services/"
           "3DEPElevation/ImageServer/exportImage")
TCC_URL = ("https://imagery.geoplatform.gov/iipp/rest/services/"
           "Vegetation/USFS_EDW_NLCD_TCC_CONUS/ImageServer/exportImage")
TCC_YEAR = 2021
NWI_URL = ("https://www.fws.gov/wetlandsmapservice/rest/services/"
           "Wetlands/MapServer/0/query")
NWI_TYPES = {  # WETLAND_TYPE -> shipped kind; Lake/Riverine/Pond are
    # open water (vector water lane), excluded here and counted.
    "Freshwater Emergent Wetland": "wetland-emergent",
    "Freshwater Forested/Shrub Wetland": "wetland-forested-shrub",
    "Other": "wetland-other",
}
TIGER_URL = ("https://tigerweb.geo.census.gov/arcgis/rest/services/"
             "TIGERweb/State_County/MapServer/13/query")
NHD_URL = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer"
GHCN_BASE = ("https://www.ncei.noaa.gov/data/"
             "global-historical-climatology-network-daily/access/")

# Great Lakes chart datum (IGLD85), docs/water-accuracy.md s3.
# NAVD88 correction approx: 3DEP probed surface 2026-12-29 was
# Michigan 175.9 / Erie 173.8 m NAVD88, i.e. IGLD85->NAVD88 offset
# roughly -0.1 m (Michigan) / +0.3 m (Erie) at those points; the
# correction varies by gauge (NOAA hydraulic corrector) and is NOT
# assumed zero. elev_m shipped for Great Lakes = chart datum value
# with elev_src naming the datum; renderer/coordinator applies the
# local corrector at integration if NAVD88 scene height is needed.
GREAT_LAKES = {"lake michigan": 176.0, "lake erie": 173.5,
               "lake huron": 176.0, "lake st. clair": 174.4,
               "lake saint clair": 174.4, "lake superior": 183.2,
               # Saginaw Bay is Lake Huron water: same IGLD85
               # chart datum 176.0 m (band3, 2026-12-30).
               "saginaw bay": 176.0}

# --- transverse Mercator (Snyder series, WGS84) ---------------------
_A = 6378137.0
_F = 1.0 / 298.257223563
_E2 = _F * (2 - _F)
_EP2 = _E2 / (1 - _E2)
_LON0, _LAT0 = math.radians(-85.5), math.radians(44.0)


def _meridian_arc(lat):
    e2, e4, e6 = _E2, _E2 ** 2, _E2 ** 3
    return _A * ((1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * lat
                 - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024)
                 * math.sin(2 * lat)
                 + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * lat)
                 - (35 * e6 / 3072) * math.sin(6 * lat))


_M0 = _meridian_arc(_LAT0)


def tm_forward(lon, lat):
    """lon/lat deg -> (x east m, z south m), lon0 -85.5 lat0 44 k0 1."""
    phi, lam = math.radians(lat), math.radians(lon)
    s, c, t = math.sin(phi), math.cos(phi), math.tan(phi)
    nu = _A / math.sqrt(1 - _E2 * s * s)
    eta2 = _EP2 * c * c
    dl = lam - _LON0
    x = nu * c * dl + nu / 6 * c ** 3 * dl ** 3 * (1 - t * t + eta2) \
        + nu / 120 * c ** 5 * dl ** 5 * (5 - 18 * t * t + t ** 4
                                         + 72 * eta2 - 58 * _EP2)
    y = (_meridian_arc(phi) - _M0
         + nu / 2 * s * c * dl ** 2
         + nu / 24 * s * c ** 3 * dl ** 4
         * (5 - t * t + 9 * eta2 + 4 * eta2 ** 2)
         + nu / 720 * s * c ** 5 * dl ** 6
         * (61 - 58 * t * t + t ** 4 + 270 * eta2 - 445 * _EP2))
    return x, -y


def tm_inverse(x, z):
    """(x east m, z south m) -> lon/lat deg."""
    y = -z
    mu = (_M0 + y) / (_A * (1 - _E2 / 4 - 3 * _E2 ** 2 / 64
                            - 5 * _E2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - _E2)) / (1 + math.sqrt(1 - _E2))
    phi1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu)
            + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
            + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
            + (1097 * e1 ** 4 / 512) * math.sin(8 * mu))
    s, c, t = math.sin(phi1), math.cos(phi1), math.tan(phi1)
    nu = _A / math.sqrt(1 - _E2 * s * s)
    rho = _A * (1 - _E2) / (1 - _E2 * s * s) ** 1.5
    eta2 = _EP2 * c * c
    d = x / nu
    lat = phi1 - (nu * t / rho) * (
        d ** 2 / 2
        - (5 + 3 * t * t + 10 * eta2 - 4 * eta2 ** 2 - 9 * _EP2)
        * d ** 4 / 24
        + (61 + 90 * t * t + 298 * eta2 + 45 * t ** 4 - 252 * _EP2
           - 3 * eta2 ** 2) * d ** 6 / 720)
    lon = _LON0 + (d - (1 + 2 * t * t + eta2) * d ** 3 / 6
                   + (5 - 2 * eta2 + 28 * t * t - 8 * eta2 ** 2
                      + 8 * _EP2 + 24 * t ** 4) * d ** 5 / 120) / c
    return math.degrees(lon), math.degrees(lat)


def _selftest_tm():
    for lon, lat in [(-86.454, 42.116), (-83.394, 41.914),
                     (-83.743, 42.280), (-85.638, 41.930),
                     (-84.401, 42.246), (-86.273, 42.403)]:
        x, z = tm_forward(lon, lat)
        lon2, lat2 = tm_inverse(x, z)
        assert abs(lon2 - lon) < 1e-7 and abs(lat2 - lat) < 1e-7, \
            (lon, lat, lon2, lat2)
    # origin + scale sanity: 1 deg lat at lon0 ~110.9 km z
    x, z = tm_forward(-85.5, 43.0)
    assert abs(x) < 1e-6 and 110000 < z < 112000, (x, z)


_R = 6378137.0


def merc(lon, lat):
    return (_R * math.radians(lon),
            _R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


# --- generic helpers -------------------------------------------------
class Band:
    def __init__(self, args):
        self.name = args.band
        self.counties = args.counties
        self.bbox = args.bbox
        self.out = os.path.join(ROOT, "site", "data", "bands", self.name)
        self.raw = os.path.join(ROOT, "raw", f"{self.name}-terrain")
        self.workers = args.workers
        os.makedirs(self.out, exist_ok=True)
        os.makedirs(self.raw, exist_ok=True)
        self._counties = None

    def audit_path(self):
        return os.path.join(self.raw, "audit.json")

    def load_audit(self):
        if os.path.exists(self.audit_path()):
            return json.load(open(self.audit_path()))
        return {"band": self.name, "counties": self.counties,
                "bbox": list(self.bbox)}

    def save_audit(self, audit):
        audit["updated"] = TODAY
        write_json(self.audit_path(), audit, compact=False)


def http_get(url, params, timeout=120, tries=4, binary=False):
    last = None
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA,
                             timeout=timeout)
            if r.status_code == 200 and len(r.content) > 2:
                if binary:
                    return r.content
                if r.text.lstrip().startswith(("{", "[")):
                    return r.json()
                last = f"non-json 200: {r.text[:80]!r}"
            else:
                last = f"HTTP {r.status_code}: {r.text[:80]!r}"
        except Exception as ex:  # noqa: BLE001 - retry then report
            last = str(ex)[:160]
        if attempt < tries - 1:
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed: {last}")


def fetch_cached(path, url, params, binary=False, timeout=120):
    if os.path.exists(path) and os.path.getsize(path) > 2:
        if binary:
            return open(path, "rb").read(), "cache"
        return json.load(open(path)), "cache"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = http_get(url, params, timeout=timeout, binary=binary)
    tmp = path + ".tmp"
    if binary:
        open(tmp, "wb").write(data)
    else:
        with open(tmp, "w") as f:
            json.dump(data, f)
    os.replace(tmp, path)
    return data, "downloaded"


# --- counties ---------------------------------------------------------
def load_counties(band):
    if band._counties is not None:
        return band._counties
    cache = os.path.join(band.raw, "counties.json")
    names = ",".join(f"'{n}'" for n in band.counties)
    data, how = fetch_cached(cache, TIGER_URL, dict(
        where=f"STATE='26' AND BASENAME IN ({names})",
        outFields="BASENAME,GEOID,AREALAND,AREAWATER",
        returnGeometry="true", outSR=4326, geometryPrecision=5,
        maxAllowableOffset=0.0001, f="json"))
    feats = data.get("features", [])
    got = sorted(f["attributes"]["BASENAME"] for f in feats)
    assert got == sorted(band.counties), (got, band.counties)
    counties = []
    for f in feats:
        rings = f["geometry"]["rings"]
        xs = [p[0] for r in rings for p in r]
        ys = [p[1] for r in rings for p in r]
        counties.append({"name": f["attributes"]["BASENAME"],
                         "geoid": f["attributes"]["GEOID"],
                         "arealand_m2": f["attributes"]["AREALAND"],
                         "areawater_m2": f["attributes"]["AREAWATER"],
                         "rings": rings,
                         "bbox": (min(xs), min(ys), max(xs), max(ys))})
    print(f"counties [{how}]: " + ", ".join(
        f"{c['name']} land={c['arealand_m2']/1e6:.0f}km2"
        for c in counties))
    band._counties = counties
    return counties


def point_in_counties(band, lon, lat):
    """Even-odd ray cast across all rings of each county feature."""
    for c in load_counties(band):
        w, s, e, n = c["bbox"]
        if not (w <= lon <= e and s <= lat <= n):
            continue
        inside = False
        for ring in c["rings"]:
            for i in range(len(ring) - 1):
                x1, y1 = ring[i]
                x2, y2 = ring[i + 1]
                if (y1 > lat) != (y2 > lat):
                    if lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                        inside = not inside
        if inside:
            return c["name"]
    return None


def candidate_tiles(band, tile_m):
    """Tiles whose 500 m sample lattice hits a named county."""
    w, s, e, n = band.bbox
    corners = [tm_forward(lon, lat) for lon, lat in
               [(w, s), (w, n), (e, s), (e, n)]]
    xs = [c[0] for c in corners]
    zs = [c[1] for c in corners]
    tx0, tx1 = int(math.floor(min(xs) / tile_m)), \
        int(math.floor(max(xs) / tile_m))
    tz0, tz1 = int(math.floor(min(zs) / tile_m)), \
        int(math.floor(max(zs) / tile_m))
    step = 500.0
    nstep = int(tile_m / step)
    tiles = []
    for tz in range(tz0, tz1 + 1):
        for tx in range(tx0, tx1 + 1):
            hit = None
            for iz in range(nstep + 1):
                for ix in range(nstep + 1):
                    lon, lat = tm_inverse(tx * tile_m + ix * step,
                                          tz * tile_m + iz * step)
                    if not (w - 0.05 <= lon <= e + 0.05
                            and s - 0.05 <= lat <= n + 0.05):
                        continue
                    hit = point_in_counties(band, lon, lat)
                    if hit:
                        break
                if hit:
                    break
            if hit:
                tiles.append((tx, tz))
    print(f"candidate {tile_m} m tiles: {len(tiles)} "
          f"(grid x {tx0}..{tx1}, z {tz0}..{tz1})")
    return tiles


# --- raster block fetch (DEM + TCC share geometry) -------------------
BLOCK_M = 16000  # 2x2 DEM tiles / 4x4 canopy tiles per export


def block_key(tx, tz, tile_m):
    per = BLOCK_M // tile_m
    return (tx // per, tz // per)  # floor div handles negatives


def fetch_block_raster(band, kind, bx, bz):
    """Export one 16 km TM block from an ImageServer in EPSG:3857.

    Returns (array, merc_bbox, px_merc). Tiepoint/scale asserted
    against the requested mercator extent (fetch_dem.py law).
    kind='dem' F32 metres NAVD88; kind='tcc' U8 percent 0-100.
    """
    cache = os.path.join(band.raw, f"{kind}-blocks",
                         f"block_{bx}_{bz}.tif")
    margin = 400.0  # TM metres beyond block, for resample edges
    x0, z0 = bx * BLOCK_M - margin, bz * BLOCK_M - margin
    x1, z1 = (bx + 1) * BLOCK_M + margin, (bz + 1) * BLOCK_M + margin
    pts = [tm_inverse(x, z) for x, z in
           [(x0, z0), (x1, z0), (x0, z1), (x1, z1),
            ((x0 + x1) / 2, z0), ((x0 + x1) / 2, z1)]]
    mpts = [merc(lon, lat) for lon, lat in pts]
    mx0 = min(p[0] for p in mpts)
    mx1 = max(p[0] for p in mpts)
    my0 = min(p[1] for p in mpts)
    my1 = max(p[1] for p in mpts)
    lat_c = sum(p[1] for p in pts) / len(pts)
    # ~40 m ground pixels: merc px = 40 / cos(lat)
    nx = max(16, int(round((mx1 - mx0) * math.cos(math.radians(lat_c))
                           / 40.0)))
    px = (mx1 - mx0) / nx
    ny = max(16, int(round((my1 - my0) / px)))
    # re-derive exact extent so pixels are exactly square mercator
    my1 = my0 + ny * px
    if kind == "dem":
        params = dict(bbox=f"{mx0},{my0},{mx1},{my1}", bboxSR=3857,
                      imageSR=3857, size=f"{nx},{ny}", format="tiff",
                      pixelType="F32", noData=-9999, f="image",
                      interpolation="RSP_BilinearInterpolation")
        url = DEM_URL
    else:
        t0 = int((TCC_YEAR - 1970) * 365.25 * 86400 * 1000)
        params = dict(bbox=f"{mx0},{my0},{mx1},{my1}", bboxSR=3857,
                      imageSR=3857, size=f"{nx},{ny}", format="tiff",
                      pixelType="U8", f="image",
                      time=f"{t0},{t0 + 86400000 * 364}",
                      interpolation="RSP_BilinearInterpolation")
        url = TCC_URL
    content, how = fetch_cached(cache, url, params, binary=True,
                                timeout=180)
    im = Image.open(io.BytesIO(content))
    assert im.size == (nx, ny), (kind, bx, bz, im.size, nx, ny)
    tie, scale = im.tag_v2.get(33922), im.tag_v2.get(33550)
    assert tie and scale, (kind, bx, bz, "no tiepoint/scale tags")
    assert abs(tie[3] - mx0) < scale[0] and abs(tie[4] - my1) < scale[1], \
        (kind, bx, bz, "extent expanded", tie, mx0, my1)
    assert abs(scale[0] - px) < 0.01 * px, (kind, bx, bz, scale, px)
    arr = read_raster_array(content, im)
    if arr.ndim == 3:
        arr = arr[:, :, 0]
    return arr.astype(np.float64), (mx0, my0, mx1, my1), how


def read_raster_array(content, im):
    """Array from an exportImage TIFF.

    TCC exports are sparse tiled TIFFs (128x128 tiles, offset 0 =
    empty/nodata tile over water); PIL raises 'truncated' or fills
    garbage there, so uncompressed tiled U8 is assembled by hand
    with empty tiles = 255 nodata. Everything else via PIL.
    """
    tags = im.tag_v2
    if 324 in tags and 325 in tags and tags.get(259, 1) == 1 \
            and im.mode == "L":
        tw, th = tags[322], tags[323]
        offsets, counts = tags[324], tags[325]
        nx, ny = im.size
        across = (nx + tw - 1) // tw
        arr = np.full((ny, nx), 255, dtype=np.uint8)
        for i, (off, cnt) in enumerate(zip(offsets, counts)):
            if off == 0 or cnt == 0:
                continue
            tile = np.frombuffer(content, dtype=np.uint8, count=cnt,
                                 offset=off)
            tile = tile[:tw * th].reshape(th, tw)
            ty, tx = divmod(i, across)
            y0, x0 = ty * th, tx * tw
            hh, ww = min(th, ny - y0), min(tw, nx - x0)
            arr[y0:y0 + hh, x0:x0 + ww] = tile[:hh, :ww]
        return arr
    return np.array(im)


def sample_raster(arr, merc_bbox, lons, lats):
    """Bilinear sample of a north-up mercator raster at lon/lat arrays."""
    mx0, my0, mx1, my1 = merc_bbox
    ny, nx = arr.shape
    mx = _R * np.radians(lons)
    my = _R * np.log(np.tan(np.pi / 4 + np.radians(lats) / 2))
    fx = (mx - mx0) / (mx1 - mx0) * nx - 0.5
    fy = (my1 - my) / (my1 - my0) * ny - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, nx - 2)
    y0 = np.clip(np.floor(fy).astype(int), 0, ny - 2)
    dx = np.clip(fx - x0, 0, 1)
    dy = np.clip(fy - y0, 0, 1)
    return ((arr[y0, x0] * (1 - dx) + arr[y0, x0 + 1] * dx) * (1 - dy)
            + (arr[y0 + 1, x0] * (1 - dx)
               + arr[y0 + 1, x0 + 1] * dx) * dy)


def tm_inverse_np(x, z):
    """Vectorised tm_inverse for numpy arrays (same Snyder series)."""
    y = -z
    mu = (_M0 + y) / (_A * (1 - _E2 / 4 - 3 * _E2 ** 2 / 64
                            - 5 * _E2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - _E2)) / (1 + math.sqrt(1 - _E2))
    phi1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * np.sin(2 * mu)
            + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * np.sin(4 * mu)
            + (151 * e1 ** 3 / 96) * np.sin(6 * mu)
            + (1097 * e1 ** 4 / 512) * np.sin(8 * mu))
    s, c, t = np.sin(phi1), np.cos(phi1), np.tan(phi1)
    nu = _A / np.sqrt(1 - _E2 * s * s)
    rho = _A * (1 - _E2) / (1 - _E2 * s * s) ** 1.5
    eta2 = _EP2 * c * c
    d = x / nu
    lat = phi1 - (nu * t / rho) * (
        d ** 2 / 2
        - (5 + 3 * t * t + 10 * eta2 - 4 * eta2 ** 2 - 9 * _EP2)
        * d ** 4 / 24
        + (61 + 90 * t * t + 298 * eta2 + 45 * t ** 4 - 252 * _EP2
           - 3 * eta2 ** 2) * d ** 6 / 720)
    lon = _LON0 + (d - (1 + 2 * t * t + eta2) * d ** 3 / 6
                   + (5 - 2 * eta2 + 28 * t * t - 8 * eta2 ** 2
                      + 8 * _EP2 + 24 * t ** 4) * d ** 5 / 120) / c
    return np.degrees(lon), np.degrees(lat)


def tm_grid_lonlat(x_start, z_start, step, count):
    """count x count lattice of TM points -> (lons, lats) arrays."""
    xs = x_start + step * np.arange(count, dtype=np.float64)
    zs = z_start + step * np.arange(count, dtype=np.float64)
    xx, zz = np.meshgrid(xs, zs)
    return tm_inverse_np(xx, zz)


# --- DEM ---------------------------------------------------------------
def run_dem(band):
    tiles = candidate_tiles(band, 8000)
    blocks = sorted({block_key(tx, tz, 8000) for tx, tz in tiles})
    print(f"DEM: {len(tiles)} candidate tiles, {len(blocks)} blocks")
    fetched = {}

    def get(b):
        arr, mb, how = fetch_block_raster(band, "dem", b[0], b[1])
        return b, arr, mb, how

    with ThreadPoolExecutor(band.workers) as ex:
        for b, arr, mb, how in ex.map(get, blocks):
            fetched[b] = (arr, mb)
            print(f"  dem block {b} [{how}] {arr.shape}", flush=True)

    dem_dir = os.path.join(band.out, "dem")
    os.makedirs(dem_dir, exist_ok=True)
    index_tiles, dropped = {}, []
    total_bytes = 0
    for tx, tz in tiles:
        arr, mb = fetched[block_key(tx, tz, 8000)]
        lons, lats = tm_grid_lonlat(tx * 8000, tz * 8000, 40.0, 201)
        elev = sample_raster(arr, mb, lons, lats)
        # >100 (the encode datum): bilinear blends against source
        # nodata (-9999) at data edges produce spurious sub-datum
        # pits (band3: 5 nodes at -37.8..4.3 m beside nodata,
        # neighbours ~240 m); Michigan surface is >170 m, so
        # anything at/below datum is artifact -> nodata.
        valid = np.isfinite(elev) & (elev > 100) & (elev < 1000)
        valid_pct = float(valid.mean() * 100)
        if valid.sum() == 0:
            dropped.append({"tile": f"{tx}_{tz}", "reason": "no valid"})
            continue
        vmin, vmax = float(elev[valid].min()), float(elev[valid].max())
        vmean = float(elev[valid].mean())
        if valid_pct < 50 or (vmax - vmin) <= 0.4:
            dropped.append({"tile": f"{tx}_{tz}",
                            "reason": "open Great Lakes surface "
                                      "(flat hydro-flattened DEM)",
                            "min": round(vmin, 2), "max": round(vmax, 2),
                            "valid_pct": round(valid_pct, 1)})
            continue
        enc = np.full((201, 201), 65535, dtype="<u2")
        enc[valid] = np.clip(np.round((elev[valid] - 100.0) * 10),
                             0, 65534).astype("<u2")
        fname = f"{tx}_{tz}.bin"
        enc.tofile(os.path.join(dem_dir, fname))
        total_bytes += enc.nbytes
        index_tiles[f"{tx}_{tz}"] = {
            "file": fname, "min": round(vmin, 1), "max": round(vmax, 1),
            "mean": round(vmean, 1), "valid_pct": round(valid_pct, 2)}
    index = {
        "band": band.name, "counties": band.counties,
        "bbox": list(band.bbox), "retrieved": TODAY,
        "frame": "transverse Mercator WGS84 lon0=-85.5 lat0=44 k0=1, "
                 "x east m, z south m",
        "tile_m": 8000, "posting_m": 40, "nodes": [201, 201],
        "datum_m": 100, "nodata": 65535,
        "encode": "uint16 LE decimetres above datum_m NAVD88; "
                  "row 0 = north edge (z=tz*8000), rows advance +40 m "
                  "south; cols advance +40 m east from x=tx*8000; "
                  "node (col,row) exactly at those TM coordinates",
        "source": "USGS 3DEP National Map 3DEPElevation ImageServer "
                  "exportImage EPSG:3857 F32, bilinear, ~40 m ground "
                  "pixels, tiepoint/scale asserted per 16 km block; "
                  "bilinear resample to TM nodes (estimated step, "
                  "source measurement documented tier)",
        "licence": "USGS public domain",
        "land_rule": "candidate iff 500 m lattice hits a named-county "
                     "polygon (TIGERweb); kept iff valid_pct>=50 and "
                     "elev range >0.4 m (pure Great Lakes surface is "
                     "flat 175.9 m Michigan / 173.8 m Erie NAVD88 in "
                     "3DEP and drops; see dropped_lake_tiles)",
        "tile_count": len(index_tiles), "bytes": total_bytes,
        "dropped_lake_tiles": dropped,
        "tiles": index_tiles,
    }
    write_json(os.path.join(dem_dir, "index.json"), index, compact=False)
    print(f"DEM kept {len(index_tiles)} tiles ({total_bytes} bytes), "
          f"dropped {len(dropped)} lake/invalid")
    audit = band.load_audit()
    audit["dem"] = {"candidate_tiles": len(tiles),
                    "blocks": len(blocks),
                    "kept_tiles": len(index_tiles),
                    "dropped": dropped, "bytes": total_bytes,
                    "elev_min": min(t["min"] for t in index_tiles.values()),
                    "elev_max": max(t["max"] for t in index_tiles.values())}
    band.save_audit(audit)
    return index


class DemSampler:
    """Bilinear NAVD88 elevation from shipped band DEM tiles."""

    def __init__(self, band):
        self.dir = os.path.join(band.out, "dem")
        self.index = json.load(open(os.path.join(self.dir, "index.json")))
        self.cache = {}

    def tile(self, tx, tz):
        key = (tx, tz)
        if key not in self.cache:
            meta = self.index["tiles"].get(f"{tx}_{tz}")
            if meta is None:
                self.cache[key] = None
            else:
                a = np.fromfile(os.path.join(self.dir, meta["file"]),
                                dtype="<u2").reshape(201, 201)
                elev = a.astype(np.float64) / 10.0 + 100.0
                elev[a == 65535] = np.nan
                self.cache[key] = elev
        return self.cache[key]

    def at_tm(self, x, z):
        tx, tz = int(math.floor(x / 8000)), int(math.floor(z / 8000))
        # nodes on the east/south edge live in the neighbour tile too;
        # clamp inside this tile (edge node value identical by design)
        a = self.tile(tx, tz)
        if a is None:
            return None
        fx = min(max((x - tx * 8000) / 40.0, 0.0), 200.0)
        fz = min(max((z - tz * 8000) / 40.0, 0.0), 200.0)
        x0 = min(int(fx), 199)
        z0 = min(int(fz), 199)
        dx, dz = fx - x0, fz - z0
        vals = [a[z0, x0], a[z0, x0 + 1], a[z0 + 1, x0], a[z0 + 1, x0 + 1]]
        if any(math.isnan(v) for v in vals):
            good = [v for v in vals if not math.isnan(v)]
            return float(np.mean(good)) if good else None
        return float((vals[0] * (1 - dx) + vals[1] * dx) * (1 - dz)
                     + (vals[2] * (1 - dx) + vals[3] * dx) * dz)

    def at_lonlat(self, lon, lat):
        x, z = tm_forward(lon, lat)
        return self.at_tm(x, z)



CANOPY_AUDIT_SAMPLES = {
    "band1": [
        ("benton-harbor", "village/lakeshore", 42.1244, -86.4267),
        ("south-haven", "village/lakeshore", 42.4014, -86.2825),
        ("adrian", "village/farm-belt", 41.9164, -84.0164),
        ("monroe", "village/lakeshore", 41.9139, -83.3942),
        ("hillsdale", "village/farm-belt", 41.9353, -84.6411),
        ("jackson", "urban", 42.2636, -84.4564),
        ("ann-arbor", "urban", 42.2981, -83.6639),
        ("ypsilanti-willow-run", "urban/airfield", 42.2367, -83.5264),
    ],
    # band2 GHCN coords: Detroit City AP USW00014822, Grand Rapids
    # USW00094860, Lansing Capital City AP USW00014836, Holland WTP
    # USC00203858, Pontiac WWTP USC00206658, Jeddo USC00204184
    # (Port Huron outskirts, St. Clair Co.).
    "band2": [
        ("detroit", "urban", 42.4072, -83.0089),
        ("grand-rapids", "urban", 42.8939, -85.5450),
        ("lansing", "urban", 42.7761, -84.5997),
        ("holland", "village/lakeshore", 42.7989, -86.2064),
        ("pontiac", "urban", 42.6389, -83.2556),
        ("port-huron-outskirts-jeddo", "rural/outskirts",
         43.1333, -82.5667),
    ],
    # band3 GHCN coords: Flint FCWOS USW00014826, Saginaw MBS
    # USW00014845, Muskegon Co AP USW00014840, Saint Johns
    # USC00207280, Owosso WWTP USC00206300, Lapeer WWTP
    # USC00204655, Sandusky USC00207350 (ghcnd-stations.txt
    # retrieved 2026-12-30, cached raw/band3-terrain/).
    "band3": [
        ("flint", "urban", 42.9669, -83.7500),
        ("saginaw-mbs", "urban/airfield", 43.5281, -84.0814),
        ("muskegon", "urban/lakeshore", 43.1711, -86.2369),
        ("st-johns", "village/farm-belt", 43.0128, -84.5547),
        ("owosso", "village/farm-belt", 43.0161, -84.1800),
        ("lapeer", "village/farm-belt", 43.0608, -83.3075),
        ("sandusky", "village/farm-belt", 43.4194, -82.8192),
    ],
}

# --- canopy ------------------------------------------------------------
def run_canopy(band):
    tiles = candidate_tiles(band, 4000)
    blocks = sorted({block_key(tx, tz, 4000) for tx, tz in tiles})
    print(f"canopy: {len(tiles)} candidate tiles, {len(blocks)} blocks")
    fetched = {}

    def get(b):
        arr, mb, how = fetch_block_raster(band, "tcc", b[0], b[1])
        return b, arr, mb, how

    with ThreadPoolExecutor(band.workers) as ex:
        for b, arr, mb, how in ex.map(get, blocks):
            fetched[b] = (arr, mb)
            print(f"  tcc block {b} [{how}] {arr.shape}", flush=True)

    dem_index = json.load(open(os.path.join(band.out, "dem",
                                            "index.json")))
    dem_tiles = set(dem_index["tiles"])
    out_tiles, dropped = {}, []
    for tx, tz in tiles:
        arr, mb = fetched[block_key(tx, tz, 4000)]
        # 100x100 samples at 40 m centres -> 20x20 cells of 200 m
        lons, lats = tm_grid_lonlat(tx * 4000 + 20, tz * 4000 + 20,
                                    40.0, 100)
        vals = sample_raster(arr, mb, lons, lats)
        vals[(vals < 0) | (vals > 100)] = np.nan  # 254/255 nodata
        grid = np.full((20, 20), 255, dtype=np.uint8)
        for iz in range(20):
            for ix in range(20):
                cell = vals[iz * 5:(iz + 1) * 5, ix * 5:(ix + 1) * 5]
                if np.isfinite(cell).sum() >= 5:
                    grid[iz, ix] = int(round(float(np.nanmean(cell))))
        good = grid[grid != 255]
        mean_pct = float(good.mean()) if len(good) else 0.0
        parent = f"{tx // 2}_{tz // 2}"
        if parent not in dem_tiles and mean_pct <= 0:
            dropped.append(f"{tx}_{tz}")
            continue
        out_tiles[f"{tx}_{tz}"] = {
            "tcc_mean_pct": round(mean_pct, 2),
            "grid_b64": base64.b64encode(grid.tobytes()).decode()}
    means = [t["tcc_mean_pct"] for t in out_tiles.values()]
    audit_samples = canopy_audit(band, out_tiles)
    from canopy_proof import ERA_FOREST
    doc = {
        "band": band.name, "counties": band.counties,
        "bbox": list(band.bbox), "retrieved": TODAY,
        "frame": "transverse Mercator WGS84 lon0=-85.5 lat0=44 k0=1, "
                 "x east m, z south m",
        "tile_m": 4000, "cell_m": 200, "grid": [20, 20],
        "grid_encode": "grid_b64 = base64 of 400 uint8 row-major "
                       "north->south, west->east; value = percent tree "
                       "canopy cover in the 200 m cell, 255 = nodata; "
                       "cell (col,row) centre x=tx*4000+(col+0.5)*200, "
                       "z=tz*4000+(row+0.5)*200",
        "source": f"USDA Forest Service NLCD Tree Canopy Cover "
                  f"{TCC_YEAR} vintage via GeoPlatform ImageServer "
                  f"Vegetation/USFS_EDW_NLCD_TCC_CONUS exportImage "
                  f"EPSG:3857 U8 ~40 m ground pixels, tiepoint "
                  f"asserted per 16 km block; 40 m samples aggregated "
                  f"to 200 m cell means (estimated aggregation of a "
                  f"documented measurement)",
        "licence": "USFS public data; cite USDA Forest Service NLCD TCC",
        "land_rule": "candidate iff 500 m lattice hits a named-county "
                     "polygon; kept iff parent 8 km DEM tile kept or "
                     "tcc_mean_pct>0 (pure-lake tiles drop)",
        "tile_count": len(out_tiles),
        "dropped_lake_tiles": dropped,
        "tcc_mean_pct_over_tiles": {
            "min": round(min(means), 2), "max": round(max(means), 2),
            "mean": round(float(np.mean(means)), 2),
            "median": round(float(np.median(means)), 2)},
        "era_anchors": {
            "note": "forest-cover fraction anchors from "
                    "docs/canopy-aging.md / pipeline/canopy_proof.py "
                    "ERA_FOREST: documented anchors, estimated "
                    "interpolation, never blended with TCC. Southern "
                    "LP column applies to this band. Renderer scales "
                    "modern TCC stand by era fraction / modern "
                    "fraction and ages trees (tree_age_scale).",
            "years": {str(y): {"state": v[0], "south": v[1], "up": v[2]}
                      for y, v in sorted(ERA_FOREST.items())}},
        "audit": audit_samples,
        "tiles": out_tiles,
    }
    path = os.path.join(band.out, "canopy.json")
    n = write_json(path, doc)
    print(f"canopy kept {len(out_tiles)} tiles, dropped "
          f"{len(dropped)}, {n} bytes ({gzip.compress(open(path,'rb').read(),9).__len__()} gz)")
    audit = band.load_audit()
    audit["canopy"] = {"candidate_tiles": len(tiles),
                       "kept_tiles": len(out_tiles),
                       "dropped_lake": dropped, "bytes": n,
                       "tcc": doc["tcc_mean_pct_over_tiles"],
                       "audit_samples": audit_samples}
    band.save_audit(audit)
    return doc


def canopy_audit(band, out_tiles):
    """Placement-math audit on sample 2x2 km boxes (canopy_proof math).

    Town centres are GHCN station coordinates (documented positions,
    not invented), per band in CANOPY_AUDIT_SAMPLES. Forest + farm
    samples are data-selected from the shipped grid: highest-mean
    tile (forest) and tile whose mean is closest to 8% (farm-belt). Target = mean TCC of
    a fresh 256x256 TCC export over the 2 km box; modelled = seeded
    TCC-weighted placement (canopy_proof.place_to_target) crown-union
    coverage. Ratio must land 0.9-1.1 (the maintainer coverage law).
    """
    from canopy_proof import place_to_target
    # Town centres are GHCN station coordinates (documented
    # positions). Band2 Port Huron sample is Jeddo (St. Clair Co.,
    # NW outskirts) so the audit box stays outside the flagship
    # Port Huron bbox, which is live-synced and never rebaked.
    samples = CANOPY_AUDIT_SAMPLES.get(
        band.name, CANOPY_AUDIT_SAMPLES["band1"])[:]
    # data-selected forest / farm tiles from shipped grid
    ranked = sorted(out_tiles.items(),
                    key=lambda kv: -kv[1]["tcc_mean_pct"])
    for label, pick in [("forest-max-tile", ranked[0]),
                        ("farm-low-tile",
                         min(out_tiles.items(),
                             key=lambda kv: abs(
                                 kv[1]["tcc_mean_pct"] - 8.0)))]:
        tx, tz = (int(v) for v in pick[0].split("_"))
        lon, lat = tm_inverse(tx * 4000 + 2000, tz * 4000 + 2000)
        samples.append((f"{label}-{pick[0]}",
                        "forest" if "forest" in label else "farm",
                        lat, lon))
    results = []
    for name, cls, lat, lon in samples:
        tcc = fetch_tcc_box(band, name, lat, lon)
        target = float(np.nanmean(tcc)) / 100.0
        tol = min(0.005, max(0.001, target * 0.05))
        placed, after = place_to_target(tcc, target, seed=7, tol=tol)
        row = {"sample": name, "class": cls, "lat": round(lat, 4),
               "lon": round(lon, 4), "box_m": 2000,
               "tcc_mean_pct": round(target * 100, 2),
               "placed_trees": len(placed),
               "modelled_coverage_pct": round(after * 100, 2),
               "ratio_modelled_over_satellite":
                   round(after / target, 3) if target else None,
               "density_per_km2": round(len(placed) / 4)}
        results.append(row)
        print("canopy audit", json.dumps(row), flush=True)
    return {"method": "2x2 km box, TCC 2021 export 256x256, seeded "
                      "TCC-weighted placement + crown-union raster "
                      "(pipeline/canopy_proof.py place_to_target, "
                      "crown diam lognormal median 8 m clamp 4-15); "
                      "estimated model, audited vs satellite TCC",
            "target_ratio": "0.9-1.1",
            "samples": results}


def fetch_tcc_box(band, name, lat, lon, box_m=2000):
    cache = os.path.join(band.raw, "tcc-samples", f"{name}.tif")
    dlat = (box_m / 2) / 111082.29
    dlon = (box_m / 2) / (111412.84 * math.cos(math.radians(lat)))
    mx0, my0 = merc(lon - dlon, lat - dlat)
    mx1, my1 = merc(lon + dlon, lat + dlat)
    t0 = int((TCC_YEAR - 1970) * 365.25 * 86400 * 1000)
    content, _ = fetch_cached(cache, TCC_URL, dict(
        bbox=f"{mx0},{my0},{mx1},{my1}", bboxSR=3857, imageSR=3857,
        size="256,256", format="tiff", pixelType="U8",
        time=f"{t0},{t0 + 86400000 * 364}", f="image"),
        binary=True, timeout=90)
    _im = Image.open(io.BytesIO(content))
    arr = read_raster_array(content, _im).astype(float)
    if arr.ndim == 3:
        arr = arr[:, :, 0]
    arr[arr > 100] = np.nan
    return arr


# --- wetlands ------------------------------------------------------------
def ring_area(ring):
    a = 0.0
    for i in range(len(ring) - 1):
        a += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return a / 2


def ring_centroid(ring):
    a = ring_area(ring)
    if abs(a) < 1e-12:
        return (sum(p[0] for p in ring) / len(ring),
                sum(p[1] for p in ring) / len(ring))
    cx = cy = 0.0
    for i in range(len(ring) - 1):
        cross = ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
        cx += (ring[i][0] + ring[i + 1][0]) * cross
        cy += (ring[i][1] + ring[i + 1][1]) * cross
    return cx / (6 * a), cy / (6 * a)


def run_wetlands(band):
    w, s, e, n = band.bbox
    where = "WETLAND_TYPE IN (" + ",".join(
        f"'{t}'" for t in NWI_TYPES) + ")"
    base_params = dict(where=where, geometry=f"{w},{s},{e},{n}",
                       geometryType="esriGeometryEnvelope", inSR=4326,
                       spatialRel="esriSpatialRelIntersects", f="json")
    count = http_get(NWI_URL, dict(base_params, returnCountOnly="true"),
                     timeout=180)["count"]
    # excluded open-water types, counted for the audit
    excluded = {}
    for t in ("Freshwater Pond", "Lake", "Riverine"):
        excluded[t] = http_get(NWI_URL, dict(
            base_params, where=f"WETLAND_TYPE='{t}'",
            returnCountOnly="true"), timeout=180)["count"]
    print(f"NWI wetlands in bbox: {count} (excluded open water "
          f"{excluded})")
    offsets = list(range(0, count, 500))

    def get_page(off):
        cache = os.path.join(band.raw, "nwi", f"page_{off}.json")
        data, how = fetch_cached(cache, NWI_URL, dict(
            base_params, outSR=4326,
            outFields="OBJECTID,WETLAND_TYPE,ATTRIBUTE,ACRES",
            returnGeometry="true", geometryPrecision=5,
            maxAllowableOffset=0.00008, orderByFields="OBJECTID",
            resultOffset=off, resultRecordCount=500), timeout=180)
        return off, data, how

    tiles, kept, outside, by_kind, acres_total = {}, 0, 0, {}, 0.0
    seen_ids = set()
    with ThreadPoolExecutor(band.workers) as ex:
        for off, data, how in ex.map(get_page, offsets):
            feats = data.get("features", [])
            print(f"  nwi page {off} [{how}] {len(feats)} feats",
                  flush=True)
            for f in feats:
                at = f["attributes"]
                if at["OBJECTID"] in seen_ids:
                    continue
                seen_ids.add(at["OBJECTID"])
                rings = [r for r in f["geometry"]["rings"] if len(r) >= 4]
                if not rings:
                    continue
                rings.sort(key=lambda r: -abs(ring_area(r)))
                outer, holes = rings[0], rings[1:]
                clon, clat = ring_centroid(outer)
                if not point_in_counties(band, clon, clat):
                    outside += 1
                    continue
                kind = NWI_TYPES[at["WETLAND_TYPE"]]
                rec = {"p": [[round(p[0], 5), round(p[1], 5)]
                             for p in outer[:-1]],
                       "kind": kind, "attr": at["ATTRIBUTE"],
                       "acres": round(float(at["ACRES"] or 0), 3)}
                if holes:
                    rec["holes"] = [[[round(p[0], 5), round(p[1], 5)]
                                     for p in h[:-1]] for h in holes]
                x, z = tm_forward(clon, clat)
                key = (int(math.floor(x / 4000)),
                       int(math.floor(z / 4000)))
                tiles.setdefault(key, []).append(rec)
                kept += 1
                by_kind[kind] = by_kind.get(kind, 0) + 1
                acres_total += rec["acres"]
    total_bytes = 0
    for (tx, tz), recs in sorted(tiles.items()):
        path = os.path.join(band.out, f"wetlands_{tx}_{tz}.json")
        total_bytes += write_json(path, recs)
    print(f"wetlands kept {kept} records in {len(tiles)} tiles "
          f"({total_bytes} bytes), outside counties {outside}, "
          f"by kind {by_kind}, {acres_total:.0f} acres")
    audit = band.load_audit()
    audit["wetlands"] = {
        "source": "USFWS NWI Wetlands MapServer layer 0 query, "
                  "maxAllowableOffset 0.00008 deg (~7-9 m), "
                  "geometryPrecision 5; public, USFWS/NWI "
                  "acknowledgement requested",
        "bbox_count_included_types": count,
        "excluded_open_water_counts": excluded,
        "pages": len(offsets), "kept_records": kept,
        "outside_named_counties": outside, "tiles": len(tiles),
        "bytes": total_bytes, "by_kind": by_kind,
        "acres_total": round(acres_total, 1),
        "assignment": "centroid-in-county filter, centroid 4 km tile, "
                      "polygon shipped whole"}
    band.save_audit(audit)
    return audit["wetlands"]



# Weather selection notes shipped in weather.json, per band.
# Band2: one long-record station per county, from ghcnd-stations /
# ghcnd-inventory filtered to bbox -86.25,42.10,-82.35,43.20 on
# 2026-12-29 (714 MI stations in box, 147 with TMAX; inventory
# cached raw/band2-terrain/). TMAX inventory spans:
#  USW00014822 DETROIT CITY AP    1948-2026  Wayne
#  USC00203858 HOLLAND WTP        1905-2015  Ottawa (PRCP to 2026;
#        current Holland Tulip City AP USW00004839 1996-2026 not
#        shipped, long record preferred)
#  USW00094860 GRAND RAPIDS       1963-2026  Kent (WB City
#        USC00203337 1903-1956 is the earlier city record)
#  USC00204078 IONIA 2SSW         1896-2013  Ionia
#  USC00201476 CHARLOTTE          1902-2019  Eaton (PRCP to 2026)
#  USW00014836 LANSING CAPITAL    1948-2026  Ingham
#  USC00203947 HOWELL WWTP        1891-2014  Livingston
#  USC00206658 PONTIAC WWTP       1894-2026  Oakland
#  USW00014804 MT CLEMENS ANG     1896-2026  Macomb
#  USC00206680 PORT HURON         1933-2026  St. Clair
# Band3: 11 stations (one per county + second Newaygo record),
# from ghcnd-stations/inventory retrieved 2026-12-30, filtered to
# the 10 county polygons (169 stations in counties, 57 with TMAX;
# inventory cached raw/band3-terrain/). TMAX inventory spans:
#  USC00207280 SAINT JOHNS        1894-2016  Clinton (PRCP 2026)
#  USC00206300 OWOSSO WWTP        1896-2026  Shiawassee
#  USW00014826 FLINT FCWOS        1948-2026  Genesee
#  USC00204655 LAPEER WWTP        1949-2026  Lapeer (predecessor
#        USC00204660 LAPEER 2 SE 1897-1949 not shipped)
#  USW00014840 MUSKEGON CO AP     1896-2026  Muskegon
#  USC00203429 GREENVILLE 2 NNE   1912-2024  Montcalm (ended)
#  USC00200146 ALMA               1887-2026  Gratiot
#  USC00207350 SANDUSKY           1909-2016  Sanilac (PRCP 2026;
#        USC00201052 BROWN CITY 1892-2011 not shipped)
#  USW00014845 SAGINAW MBS INTL   1898-2026  Saginaw
#  USC00205803 NEWAYGO HARDY DAM  1907-1974  Newaygo (long record)
#  USC00203025 FREMONT 4 WSW      2007-2026  Newaygo (current;
#        neither Newaygo record alone covers era+modern, both
#        shipped)
WEATHER_SELECTION = {
    "band1": "8 long-record stations spread across the 10 "
             "counties, chosen from GHCN station/inventory "
             "files filtered to the band bbox 2026-12-29 "
             "(372 MI stations in box, 106 with TMAX); "
             "inventory spans in pipeline/band_terrain.py. "
             "Known gaps: S HAVEN ended 2019, MONROE ended "
             "2003 (successor ended 2020) -- SE/lakeshore "
             "modern days fall back to Adrian/Benton Harbor, "
             "labelled estimated in UI.",
    "band2": "10 long-record stations, one per county (Detroit "
             "City AP, Holland WTP, Grand Rapids, Ionia 2SSW, "
             "Charlotte, Lansing Capital City AP, Howell WWTP, "
             "Pontiac WWTP, Mt Clemens ANG, Port Huron), chosen "
             "from GHCN station/inventory files filtered to the "
             "band bbox 2026-12-29 (714 MI stations in box, 147 "
             "with TMAX); TMAX inventory spans in "
             "pipeline/band_terrain.py. Known gaps: Holland WTP "
             "TMAX ended 2015, Ionia 2013, Howell 2014, "
             "Charlotte TMAX 2019 (PRCP continues) -- modern "
             "days there fall back to nearest current station "
             "(Grand Rapids/Lansing/Pontiac), labelled "
             "estimated in UI.",
    "band3": "11 long-record stations, one per county plus a "
             "second Newaygo record (Saint Johns, Owosso WWTP, "
             "Flint FCWOS, Lapeer WWTP, Muskegon Co AP, "
             "Greenville 2 NNE, Alma, Sandusky, Saginaw MBS "
             "Intl AP, Newaygo Hardy Dam + Fremont 4 WSW), "
             "chosen from GHCN station/inventory files "
             "retrieved 2026-12-30 and filtered to the 10 "
             "county polygons (169 stations in counties, 57 "
             "with TMAX); TMAX inventory spans in "
             "pipeline/band_terrain.py. Known gaps: Saint Johns "
             "and Sandusky TMAX ended 2016 (PRCP continues), "
             "Greenville ended 2024, Hardy Dam ended 1974 "
             "(Fremont covers 2007-2026) -- days beyond a "
             "record fall back to the nearest current station, "
             "labelled estimated in UI.",
}

# --- weather -------------------------------------------------------------
def run_weather(band, station_ids):
    from parity_weather_daily import ELEMENTS, parse
    stations = []
    for sid in station_ids:
        cache = os.path.join(band.raw, "ghcn", sid + ".csv")
        if os.path.exists(cache):
            text = open(cache, encoding="utf-8",
                        errors="replace").read()
            how = "cache"
        else:
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            r = requests.get(GHCN_BASE + sid + ".csv", headers=UA,
                             timeout=180)
            assert r.status_code == 200, (sid, r.status_code)
            text = r.text
            open(cache + ".tmp", "w", encoding="utf-8").write(text)
            os.replace(cache + ".tmp", cache)
            how = "downloaded"
            time.sleep(1)  # respect NCEI rate limits
        st = parse(sid, text)
        stations.append(st)
        print(f"{sid} {st['name']} [{how}] rows={st['counts']['rows']} "
              f"span={st['span']['start']}..{st['span']['end']} "
              f"tmax={st['counts']['tmaxC']} prcp={st['counts']['prcpMm']}")
    doc = {
        "dataset": "NOAA NCEI Global Historical Climatology Network - "
                   "Daily (GHCN-Daily), per-station access CSVs",
        "source": GHCN_BASE + "<STATION_ID>.csv",
        "licence": "NOAA NCEI public data (U.S. Government); cite "
                   "NOAA NCEI GHCN-Daily",
        "retrieved": TODAY, "tier": "documented",
        "tier_note": "Recorded station days only. Missing/pre-record "
                     "days are absent (null/absent year); any UI "
                     "fallback must be labelled estimated, never "
                     "blended with these records.",
        "band": band.name, "counties": band.counties,
        "selection": WEATHER_SELECTION.get(
            band.name,
            f"{len(stations)} long-record stations spread across "
            f"the counties {band.counties}, chosen from GHCN "
            "station/inventory files filtered to the band bbox; "
            "inventory spans documented in pipeline/band_terrain.py. "
            "Modern days beyond a station record fall back to the "
            "nearest current station, labelled estimated in UI."),
        "fields": [f for _e, f, _s, _l, _h in ELEMENTS],
        "scales": [s for _e, _f, s, _l, _h in ELEMENTS],
        "units": ["degC", "degC", "mm", "mm", "mm"],
        "lookup": "station.years[year][field_index][day_of_year-1] "
                  "/ scales[field_index]; null or absent = no record",
        "null_note": "null = missing or GHCN quality-flag rejected; "
                     "element arrays may be shorter than the year "
                     "(trailing nulls trimmed)",
        "stations": stations,
    }
    path = os.path.join(band.out, "weather.json")
    blob = json.dumps(doc, separators=(",", ":")).encode()
    open(path, "wb").write(blob)
    gz = len(gzip.compress(blob, 9))
    print(f"weather wrote {len(blob)} bytes ({gz} gz), "
          f"{len(stations)} stations")
    audit = band.load_audit()
    audit["weather"] = {"bytes": len(blob), "gzip_bytes": gz,
                        "stations": [
                            {"id": s["id"], "name": s["name"],
                             "lat": s["lat"], "lon": s["lon"],
                             "span": s["span"], "counts": s["counts"]}
                            for s in stations]}
    band.save_audit(audit)
    return doc


# --- water elevation estimator ------------------------------------------
def point_in_ring(lon, lat, ring):
    inside = False
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        if (y1 > lat) != (y2 > lat):
            if lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def polygon_interior_vals(sampler, ring, target=400):
    """DEM values on an interior lattice (spacing adapts to size)."""
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    w_m = (max(xs) - min(xs)) * 83000
    h_m = (max(ys) - min(ys)) * 111000
    spacing = min(200.0, max(20.0,
                             math.sqrt(max(w_m * h_m, 1) / target)))
    dlon = spacing / 83000
    dlat = spacing / 111000
    vals = []
    lat = min(ys) + dlat / 2
    while lat < max(ys):
        lon = min(xs) + dlon / 2
        while lon < max(xs):
            if point_in_ring(lon, lat, ring):
                v = sampler.at_lonlat(lon, lat)
                if v is not None:
                    vals.append(v)
            lon += dlon
        lat += dlat
    return vals


def polygon_surface_dem(sampler, ring):
    """DEM interior-median surface estimate (docs/water-accuracy.md).

    Returns (elev_m, flatness_m, n); flatness = median - p10
    (robust to island/shore samples).
    """
    vals = polygon_interior_vals(sampler, ring)
    if not vals:
        shore = [sampler.at_lonlat(p[0], p[1]) for p in ring[::7]]
        shore = [v for v in shore if v is not None]
        if not shore:
            return None, None, 0
        return float(np.percentile(shore, 10)), None, 0
    med = float(np.median(vals))
    return med, med - float(np.percentile(vals, 10)), len(vals)


SAMPLE_LAKES_BY_BAND = {
    "band1": ["Paw Paw Lake", "Diamond Lake", "Corey Lake",
              "Coldwater Lake", "Baw Beese Lake", "Devils Lake",
              "Wamplers Lake", "Maple Lake", "Clark Lake",
              "Barton Pond", "Ford Lake"],
    "band2": ["Lake Macatawa", "Reeds Lake", "Morrison Lake",
              "Lake Lansing", "Lake Chemung", "Cass Lake",
              "Walled Lake", "Orchard Lake"],
    "band3": ["Muskegon Lake", "White Lake", "Mona Lake",
              "Hess Lake", "Crystal Lake", "Lobdell Lake",
              "Holloway Reservoir", "C S Mott Lake", "Lake Fenton",
              "Nepessing Lake", "Barnes Lake", "Lake Ovid"],
}
SAMPLE_RIVERS_BY_BAND = {
    "band1": ["Saint Joseph River", "Black River",
              "Paw Paw River", "Dowagiac River", "Grand River",
              "Huron River", "River Raisin"],
    "band2": ["Grand River", "Thornapple River",
              "Looking Glass River", "Red Cedar River",
              "Huron River", "Clinton River", "Rouge River",
              "Black River", "Detroit River", "Saint Clair River"],
    "band3": ["Saginaw River", "Flint River", "Shiawassee River",
              "Cass River", "Tittabawassee River", "Muskegon River",
              "White River", "Maple River", "Looking Glass River",
              "Black River"],
}
GREAT_LAKE_ROWS_BY_BAND = {
    "band1": [("Lake Michigan", 176.0), ("Lake Erie", 173.5)],
    "band2": [("Lake Michigan", 176.0), ("Lake Huron", 176.0),
              ("Lake St. Clair", 174.4)],
    "band3": [("Lake Michigan", 176.0), ("Lake Huron", 176.0),
              ("Saginaw Bay", 176.0)],
}


def run_water(band):
    sampler = DemSampler(band)
    w, s, e, n = band.bbox
    samples = []
    # named lakes: NHD waterbody geometry + documented ELEVATION,
    # DEM interior-median estimate compared against it
    for name in SAMPLE_LAKES_BY_BAND.get(band.name, SAMPLE_LAKES_BY_BAND["band1"]):
      try:
        data, _how = fetch_cached(
            os.path.join(band.raw, "nhd-samples",
                         "lake-" + name.replace(" ", "_") + ".json"),
            f"{NHD_URL}/12/query", dict(
                where=f"GNIS_NAME='{name}'",
                geometry=f"{w},{s},{e},{n}",
                geometryType="esriGeometryEnvelope", inSR=4326,
                outSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outFields="GNIS_NAME,GNIS_ID,ELEVATION,AREASQKM,FTYPE",
                returnGeometry="true", geometryPrecision=5,
                maxAllowableOffset=0.00005, f="json"), timeout=120)
      except Exception as ex:  # noqa: BLE001 - documented fallback
        samples.append({"name": name, "kind": "lake",
                        "error": f"NHD sample query failed: {ex}; "
                                 "per-record DEM-median elevations "
                                 "unaffected (estimated tier)"})
        print("water sample TIMEOUT", name, flush=True)
        continue
      cands = []
      for f in data.get("features", []):
          rings = [r for r in f["geometry"]["rings"] if len(r) >= 4]
          if not rings:
              continue
          ring = max(rings, key=lambda r: abs(ring_area(r)))
          clon, clat = ring_centroid(ring)
          county = point_in_counties(band, clon, clat)
          if county:
              cands.append((f["attributes"]["AREASQKM"] or 0, f, ring,
                            county, clon, clat))
      if not cands:
          samples.append({"name": name, "kind": "lake",
                          "error": "no NHD waterbody centroid in "
                                   "named counties"})
          print("water sample MISS", name)
          continue
      cands.sort(key=lambda c: -c[0])
      area, f, ring, county, clon, clat = cands[0]
      elev, flat, nsamp = polygon_surface_dem(sampler, ring)
      nhd_elev = f["attributes"]["ELEVATION"]
      row = {"name": name, "kind": "lake", "county": county,
             "lat": round(clat, 4), "lon": round(clon, 4),
             "area_km2": round(area, 3),
             "gnis_id": f["attributes"]["GNIS_ID"],
             "elev_m": round(elev, 2) if elev is not None else None,
             "elev_src": "dem-interior-median (estimated)",
             "flatness_median_minus_p10_m":
                 round(flat, 2) if flat is not None else None,
             "interior_samples": nsamp,
             "nhd_elevation_m": nhd_elev,
             "diff_dem_minus_nhd_m":
                 round(elev - nhd_elev, 2)
                 if elev is not None and nhd_elev else None}
      samples.append(row)
      print("water lake", json.dumps(row), flush=True)
    # named rivers: NHD flowline vertices inside counties, DEM profile
    for name in SAMPLE_RIVERS_BY_BAND.get(band.name, SAMPLE_RIVERS_BY_BAND["band1"]):
      try:
        data, _how = fetch_cached(
            os.path.join(band.raw, "nhd-samples",
                         "river-" + name.replace(" ", "_") + ".json"),
            f"{NHD_URL}/6/query", dict(
                where=f"GNIS_NAME='{name}'",
                geometry=f"{w},{s},{e},{n}",
                geometryType="esriGeometryEnvelope", inSR=4326,
                outSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outFields="GNIS_NAME,GNIS_ID,lengthkm,flowdir",
                returnGeometry="true", geometryPrecision=5,
                maxAllowableOffset=0.0001, resultRecordCount=2000,
                f="json"), timeout=45)  # sample only; NHD
        # flowline query timed out 4x180s on Grand River
        # 2026-12-29, fallback documented in samples[]
      except Exception as ex:  # noqa: BLE001 - documented fallback
        samples.append({"name": name, "kind": "river",
                        "error": f"NHD sample query failed: {ex}; "
                                 "per-record DEM-median elevations "
                                 "unaffected (estimated tier)"})
        print("water sample TIMEOUT", name, flush=True)
        continue
      vals, length_km = [], 0.0
      for f in data.get("features", []):
          length_km += f["attributes"]["lengthkm"] or 0
          for path in f["geometry"]["paths"]:
              for p in path[::3]:
                  if point_in_counties(band, p[0], p[1]):
                      v = sampler.at_lonlat(p[0], p[1])
                      if v is not None:
                          vals.append(v)
      if not vals:
          samples.append({"name": name, "kind": "river",
                          "error": "no flowline samples in counties"})
          print("water sample MISS", name)
          continue
      row = {"name": name, "kind": "river",
             "nhd_length_km_in_bbox": round(length_km, 1),
             "profile_samples": len(vals),
             "elev_m_median": round(float(np.median(vals)), 1),
             "elev_m_min_downstream_end": round(min(vals), 1),
             "elev_m_max_upstream_end": round(max(vals), 1),
             "fall_m": round(max(vals) - min(vals), 1),
             "elev_src": "dem-profile (estimated); per-vertex "
                         "monotonic profile at renderer merge, "
                         "single elev_m is NOT sufficient for a "
                         "river reach"}
      samples.append(row)
      print("water river", json.dumps(row), flush=True)
    # Great Lakes chart datum rows (documented)
    for name, elev in GREAT_LAKE_ROWS_BY_BAND.get(
            band.name, GREAT_LAKE_ROWS_BY_BAND["band1"]):
        samples.append({"name": name, "kind": "great-lake",
                        "elev_m": elev,
                        "elev_src": "great-lakes-chart-datum IGLD85 "
                                    "(documented); NAVD88 correction "
                                    "approx -0.1 m Michigan-Huron / "
                                    "+0.3 m Erie from 3DEP probed "
                                    "surface 175.9 / 173.8 m "
                                    "2026-12-29, varies by gauge, "
                                    "not assumed 0"})
    # vector-tile enrichment if the water lane has shipped tiles
    elevations, vector_stats = enrich_vector_water(band, sampler)
    vector_tiles = vector_stats["tiles"]
    doc = {
        "band": band.name, "counties": band.counties,
        "bbox": list(band.bbox), "retrieved": TODAY,
        "estimator": "polygon: DEM (shipped band tiles) interior-"
                     "median, flatness median-p10 reported; line: DEM "
                     "profile median (per-vertex monotonic profile "
                     "required at merge); Great Lakes by name: IGLD85 "
                     "chart datum Michigan-Huron 176.0 / "
                     "St. Clair 174.4 / Erie 173.5 m with NAVD88 "
                     "correction approx -0.1/+0.3 m "
                     "(gauge-varying, NOAA hydraulic corrector). "
                     "NHD ELEVATION (documented) wins where the "
                     "coordinator can match it; DEM median is "
                     "estimated tier, never blended.",
        "source": "USGS NHD large-scale waterbody (layer 12) / "
                  "flowline (layer 6), hydro.nationalmap.gov, public "
                  "domain; DEM as dem/index.json",
        "vector_water_tiles_found": vector_tiles,
        "vector_water_stats": vector_stats,
        "merge_step": "coordinator: after vector water_<tx>_<tz>.json "
                      "tiles land, rerun `band_terrain.py water` -- "
                      "elevations{} fills keyed by each record's "
                      "src_id; merge elev_m/elev_src into the water "
                      "records (renderer draws polygon at elev_m, "
                      "line as ribbon on per-vertex profile). Until "
                      "then elevations{} may be empty and samples[] "
                      "is the estimator proof.",
        "samples": samples,
        "elevations": elevations,
    }
    path = os.path.join(band.out, "water-elev.json")
    nbytes = write_json(path, doc, compact=False)
    print(f"water-elev wrote {nbytes} bytes, {len(samples)} samples, "
          f"{len(elevations)} vector elevations from "
          f"{vector_tiles} vector tiles")
    audit = band.load_audit()
    audit["water"] = {"samples": samples, "bytes": nbytes,
                      "vector_stats": vector_stats,
                      "vector_elevations": len(elevations)}
    band.save_audit(audit)
    return doc


def enrich_vector_water(band, sampler):
    """Fill src_id->{elev_m,elev_src} from shipped water tiles, if any.

    Records are grouped by src_id first: the vector lane clips one
    feature into every tile it crosses (Lake Michigan = 217 tile
    copies of one relation), so DEM samples pool across all copies
    before the median. Missing = no DEM tile under any copy (pure
    lake tiles dropped from DEM, or vector tiles beyond this band's
    DEM extent); counted in stats, never silently zero-filled.
    """
    import glob
    files = sorted(glob.glob(os.path.join(band.out, "water_*.json")))
    groups, total_records = {}, 0
    for path in files:
        try:
            recs = json.load(open(path))
        except Exception as ex:  # noqa: BLE001
            print(f"  skip unreadable {path}: {ex}")
            continue
        if isinstance(recs, dict):
            recs = recs.get("records", [])
        for rec in recs:
            total_records += 1
            src_id = rec.get("src_id")
            p = rec.get("p") or []
            if src_id is None or len(p) < 2:
                continue
            g = groups.setdefault(str(src_id), {
                "name": (rec.get("name") or "").strip().lower(),
                "line": bool(rec.get("line")), "parts": []})
            g["parts"].append(p)
    elevations, missing = {}, 0
    for src_id, g in groups.items():
        if g["name"] in GREAT_LAKES:
            elevations[src_id] = {
                "elev_m": GREAT_LAKES[g["name"]],
                "elev_src": "great-lakes-chart-datum-IGLD85"}
            continue
        vals = []
        if g["line"]:
            for p in g["parts"]:
                for pt in p:
                    v = sampler.at_lonlat(pt[0], pt[1])
                    if v is not None:
                        vals.append(v)
            src = "dem-line-profile-median"
        else:
            for p in g["parts"]:
                ring = [list(pt) for pt in p]
                if ring[0] != ring[-1]:
                    ring.append(ring[0])
                vals.extend(polygon_interior_vals(sampler, ring,
                                                  target=120))
            if not vals:  # small pond: shoreline p10 fallback
                shore = []
                for p in g["parts"]:
                    for pt in p[::7]:
                        v = sampler.at_lonlat(pt[0], pt[1])
                        if v is not None:
                            shore.append(v)
                if shore:
                    elevations[src_id] = {
                        "elev_m": round(float(np.percentile(shore, 10)),
                                        2),
                        "elev_src": "dem-shoreline-p10"}
                    continue
            src = "dem-interior-median"
        if vals:
            elevations[src_id] = {
                "elev_m": round(float(np.median(vals)), 2),
                "elev_src": src}
        else:
            missing += 1
    stats = {"tiles": len(files), "records": total_records,
             "unique_src_ids": len(groups),
             "elevations": len(elevations), "missing_elev": missing,
             "missing_note": "no DEM tile under any tile-copy "
                             "(dropped pure-lake DEM tiles or vector "
                             "tiles beyond band DEM extent)"}
    print("vector water stats", json.dumps(stats))
    return elevations, stats


# --- main ------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=["counties", "dem", "canopy",
                                     "wetlands", "weather", "water",
                                     "all"])
    ap.add_argument("--band", default="band1")
    ap.add_argument("--counties", default=",".join(DEFAULT_COUNTIES),
                    help="comma-separated county BASENAMEs (Michigan)")
    ap.add_argument("--bbox", default=",".join(str(v) for v in
                                               DEFAULT_BBOX),
                    help="w,s,e,n lon/lat")
    ap.add_argument("--stations", default=",".join(DEFAULT_STATIONS))
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    args.counties = [c.strip() for c in args.counties.split(",") if c]
    args.bbox = tuple(float(v) for v in args.bbox.split(","))
    _selftest_tm()
    band = Band(args)
    steps = (["counties", "dem", "canopy", "wetlands", "weather",
              "water"] if args.step == "all" else [args.step])
    for step in steps:
        t0 = time.time()
        print(f"=== {step} ({band.name}) ===", flush=True)
        if step == "counties":
            load_counties(band)
        elif step == "dem":
            run_dem(band)
        elif step == "canopy":
            run_canopy(band)
        elif step == "wetlands":
            run_wetlands(band)
        elif step == "weather":
            run_weather(band, [s.strip() for s in
                               args.stations.split(",") if s.strip()])
        elif step == "water":
            run_water(band)
        print(f"=== {step} done in {time.time()-t0:.0f}s ===",
              flush=True)


if __name__ == "__main__":
    main()

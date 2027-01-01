#!/usr/bin/env python3
"""Canopy coverage proof: modelled tree crowns vs satellite canopy.

the maintainer orders 2026-12-28: "make sure trees create the same type of
coverage as the sat images" + "and age the same" + "you can
estimate, but get the sat images accurate with the tree coverage".

Source: USDA Forest Service NLCD Tree Canopy Cover (TCC), percent
canopy per 30 m pixel, via GeoPlatform ImageServer (public,
USFS-funded; accessed 2026-12-28). Values 0-100, 254/255 nodata.

For sample 2x2 km tiles (forest / village / urban / farm):
  BEFORE = current shipped trees in the box, crown-union coverage
           rasterised on a 5 m grid (rendered cone crown diameter
           = 6.4*s/6, s = record size field).
  TARGET = mean TCC fraction over the box (satellite canopy).
  AFTER  = seeded estimated placement: trees sampled weighted by
           TCC pixel value, crown diameters from stated archetype
           distribution, added until modelled crown-union coverage
           matches target within tolerance. Existing yard/street
           trees are retained as a subset in production; this proof
           places the full estimated stand to measure the count and
           coverage math.
Aging model functions (birth/growth/era fraction) live here too so
the renderer integration and tests share one definition.
"""
import io, json, math, os, random, urllib.parse, urllib.request
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "canopy-proof")
SERVICE = ("https://imagery.geoplatform.gov/iipp/rest/services/"
           "Vegetation/USFS_EDW_NLCD_TCC_CONUS/ImageServer")
ORIGIN_LAT, ORIGIN_LON = 42.465, -85.46
M_PER_DEG_LAT, M_PER_DEG_LON = 111082.29, 82244.91

SAMPLES = [
    # name, class, centre lat, centre lon
    ("yankee-springs", "forest", 42.625, -85.510),
    ("delton", "village/residential", 42.508, -85.403),
    ("kalamazoo-downtown", "urban", 42.291, -85.585),
    ("prairieville-farm", "farm", 42.472, -85.390),
]
BOX_M = 2000.0

# --- aging model (estimated, stated priors) -------------------------
# Statewide forest-cover fraction anchors. Documented anchors:
#  ~1830: ~95% of Michigan vegetation forest (MI DNR NLP plan §2,
#         early-mid 1800s estimate); southern LP had prairie/oak
#         savanna, so detail-region anchor lower (estimated 0.80).
#  ~1900-1929: 92% of original forest cut/destroyed by 1929
#         (Sparhawk 1929 via Bentley) -> remaining mature canopy
#         fraction small; cutover scrub not counted as canopy.
#  modern: ~50-55% of state land forested (19.3M ac, USFS/DNR);
#         southern LP far lower, UP far higher.
# Interpolation between anchors is ESTIMATED, labelled as such.
ERA_FOREST = {  # year: (statewide, southern-LP detail region, UP)
    1830: (0.95, 0.80, 0.97), 1870: (0.78, 0.55, 0.92),
    1900: (0.35, 0.18, 0.55), 1920: (0.22, 0.12, 0.38),
    1940: (0.30, 0.16, 0.48), 1960: (0.42, 0.20, 0.62),
    1980: (0.50, 0.24, 0.72), 2000: (0.53, 0.27, 0.76),
    2026: (0.55, 0.29, 0.78),
}

def era_forest_fraction(year, region="south"):
    idx = {"state": 0, "south": 1, "up": 2}[region]
    years = sorted(ERA_FOREST)
    if year <= years[0]:
        return ERA_FOREST[years[0]][idx]
    if year >= years[-1]:
        return ERA_FOREST[years[-1]][idx]
    for a, b in zip(years, years[1:]):
        if a <= year <= b:
            t = (year - a) / (b - a)
            return ERA_FOREST[a][idx] * (1 - t) + ERA_FOREST[b][idx] * t

def tree_age_scale(age, lifespan=90):
    """Height/crown scale 0..1 by age in years (estimated curve):
    sapling fast, mature plateau ~40-70, senescent decline, gone
    after lifespan (removal/replant handled by generations)."""
    if age < 0 or age > lifespan:
        return 0.0
    if age < 40:
        return 0.12 + 0.88 * (1 - math.exp(-age / 14.0))
    if age < lifespan * 0.78:
        return 1.0
    t = (age - lifespan * 0.78) / (lifespan * 0.22)
    return max(0.35, 1.0 - 0.55 * t)

def seeded_birth(tree_id, modern_year=2026):
    """Deterministic birth year for a modern-canopy tree: age
    distribution skewed young (most canopy is second/third growth),
    estimated prior. Yard/street generations replant on ~45 y cycle
    handled renderer-side by modulo generations."""
    rng = random.Random(tree_id * 2654435761 % (2 ** 32))
    age = int(min(110, rng.expovariate(1 / 34.0) + 4))
    return modern_year - age

# --- TCC fetch -------------------------------------------------------
def merc_x(lon): return lon * 20037508.34 / 180.0
def merc_y(lat):
    return math.log(math.tan((90 + lat) * math.pi / 360)) * 20037508.34 / math.pi

def fetch_tcc(name, lat, lon, year=2021):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"tcc-{name}-{year}.tif")
    dlat = (BOX_M / 2) / M_PER_DEG_LAT
    dlon = (BOX_M / 2) / M_PER_DEG_LON
    bbox = [merc_x(lon - dlon), merc_y(lat - dlat),
            merc_x(lon + dlon), merc_y(lat + dlat)]
    if not os.path.exists(path):
        # time extent ms; request the 2021 vintage explicitly
        t0 = int((year - 1970) * 365.25 * 86400 * 1000)
        q = urllib.parse.urlencode({
            "bbox": ",".join(f"{v:.1f}" for v in bbox), "bboxSR": 3857,
            "imageSR": 3857, "size": "256,256", "format": "tiff",
            "pixelType": "U8", "time": f"{t0},{t0 + 86400000 * 364}",
            "f": "image"})
        req = urllib.request.Request(SERVICE + "/exportImage?" + q,
                                     headers={"User-Agent": "michigan-time-machine canopy proof"})
        data = urllib.request.urlopen(req, timeout=90).read()
        open(path, "wb").write(data)
    img = Image.open(path)
    arr = np.array(img).astype(float)
    if arr.ndim == 3:
        arr = arr[:, :, 0]
    arr[arr > 100] = np.nan  # 254/255 nodata
    return arr

def local_xy(lat, lon):
    return ((lon - ORIGIN_LON) * M_PER_DEG_LON,
            (ORIGIN_LAT - lat) * M_PER_DEG_LAT)

_ALL_TREES = None
def existing_trees(lat, lon):
    global _ALL_TREES
    if _ALL_TREES is None:
        _ALL_TREES = []
        tiles = os.path.join(ROOT, "site/data/tiles")
        for fn in os.listdir(tiles):
            if not fn.startswith("trees"):
                continue
            recs = json.load(open(os.path.join(tiles, fn)))
            if isinstance(recs, dict):
                recs = recs.get("records", [])
            _ALL_TREES.extend(recs)
    cx, cz = local_xy(lat, lon)
    return [r for r in _ALL_TREES
            if abs(r[0] - cx) <= BOX_M / 2 and abs(r[1] - cz) <= BOX_M / 2]

def crown_union_fraction(trees, cell=5.0):
    """trees: (dx, dz, crown_diam_m) relative to box centre."""
    n = int(BOX_M / cell)
    grid = np.zeros((n, n), bool)
    for dx, dz, diam in trees:
        r = diam / 2
        i0 = max(0, int((dx - r + BOX_M / 2) / cell))
        i1 = min(n, int((dx + r + BOX_M / 2) / cell) + 1)
        j0 = max(0, int((dz - r + BOX_M / 2) / cell))
        j1 = min(n, int((dz + r + BOX_M / 2) / cell) + 1)
        if i1 <= i0 or j1 <= j0:
            continue
        ys, xs = np.mgrid[j0:j1, i0:i1]
        px = (xs + 0.5) * cell - BOX_M / 2
        pz = (ys + 0.5) * cell - BOX_M / 2
        grid[j0:j1, i0:i1] |= (px - dx) ** 2 + (pz - dz) ** 2 <= r * r
    return float(grid.mean())

def place_to_target(tcc, target, seed=7, tol=0.01):
    """Seeded estimated placement weighted by TCC pixel value.
    Crown diameter archetype: lognormal median 8 m, clamp 4-15 m
    (matches shipped size field range 4.5-15)."""
    rng = random.Random(seed)
    h, w = tcc.shape
    weights = np.nan_to_num(tcc, nan=0.0)
    flat = weights.ravel()
    if flat.sum() <= 0:
        return [], 0.0
    cum = np.cumsum(flat)
    trees = []
    cell = 5.0
    n = int(BOX_M / cell)
    grid = np.zeros((n, n), bool)
    frac = 0.0
    # incremental crown-union grid; overlap means raw crown area
    # must exceed target, increasingly so in dense forest.
    while frac < target - tol and len(trees) < 80000:
        for _ in range(250):
            k = int(np.searchsorted(cum, rng.random() * cum[-1]))
            py, px = divmod(k, w)
            dx = (px + rng.random()) / w * BOX_M - BOX_M / 2
            dz = (py + rng.random()) / h * BOX_M - BOX_M / 2
            diam = min(15.0, max(4.0, rng.lognormvariate(math.log(8.0), 0.35)))
            trees.append((dx, dz, diam))
            r = diam / 2
            i0 = max(0, int((dx - r + BOX_M / 2) / cell)); i1 = min(n, int((dx + r + BOX_M / 2) / cell) + 1)
            j0 = max(0, int((dz - r + BOX_M / 2) / cell)); j1 = min(n, int((dz + r + BOX_M / 2) / cell) + 1)
            if i1 > i0 and j1 > j0:
                ys, xs = np.mgrid[j0:j1, i0:i1]
                px_ = (xs + 0.5) * cell - BOX_M / 2
                pz_ = (ys + 0.5) * cell - BOX_M / 2
                grid[j0:j1, i0:i1] |= (px_ - dx) ** 2 + (pz_ - dz) ** 2 <= r * r
        frac = float(grid.mean())
    return trees, frac

def main():
    results = []
    for name, cls, lat, lon in SAMPLES:
        tcc = fetch_tcc(name, lat, lon)
        target = float(np.nanmean(tcc)) / 100.0
        cx, cz = local_xy(lat, lon)
        cur = existing_trees(lat, lon)
        before_trees = [(r[0] - cx, r[1] - cz, 6.4 * (r[2] if len(r) > 2 else 6) / 6)
                        for r in cur]
        before = crown_union_fraction(before_trees) if before_trees else 0.0
        placed, after = place_to_target(tcc, target)
        row = {
            "sample": name, "class": cls, "lat": lat, "lon": lon,
            "box_m": BOX_M, "tcc_mean_pct": round(target * 100, 2),
            "tcc_valid_px": int(np.sum(~np.isnan(tcc))),
            "current_trees": len(cur),
            "current_coverage_pct": round(before * 100, 2),
            "current_ratio": round(before / target, 3) if target else None,
            "placed_trees": len(placed),
            "placed_coverage_pct": round(after * 100, 2),
            "placed_ratio": round(after / target, 3) if target else None,
            "density_per_km2": round(len(placed) / (BOX_M / 1000) ** 2),
        }
        results.append(row)
        print(json.dumps(row))
    os.makedirs(CACHE, exist_ok=True)
    json.dump({"source": "USDA Forest Service NLCD TCC via GeoPlatform ImageServer, accessed 2026-12-28",
               "service": SERVICE, "samples": results},
              open(os.path.join(CACHE, "results.json"), "w"), indent=1)
    # aging sanity table
    print("era forest fraction (state/south/up):")
    for y in (1830, 1870, 1900, 1920, 1940, 1960, 1980, 2000, 2026):
        print(y, [round(era_forest_fraction(y, r), 3)
                  for r in ("state", "south", "up")])
    print("age scale:", {a: round(tree_age_scale(a), 3)
                         for a in (0, 5, 15, 30, 50, 75, 90, 100)})

if __name__ == "__main__":
    main()

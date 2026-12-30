#!/usr/bin/env python3
"""USGS 3DEP DEM via National Map ImageServer exportImage (F32 TIFF tiles).

Registration: exports requested in EPSG:3857 (square metres). A 4326 export
silently expands latitude to square-degree pixels (tiepoint 42.590 vs 42.58
requested - caught 2026-12-27), so 4326 is never used here. Tiepoint/scale
asserted per tile. Grid: 10 m local (x east, z south), row 0 = north.
site/data/dem.bin  uint16 LE, decimetres above 150 m NAVD88, nodata=65535
site/data/dem.json grid metadata (nx,nz,x0,z0,dx,dz,encode,...)
"""
import io, json, math, os, sys, time
import numpy as np
import requests
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, UA, ORIGIN_LAT, ORIGIN_LON, M_LAT, M_LON, write_json

URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
DX = 10.0
DATUM = 150.0
R = 6378137.0
COS0 = math.cos(math.radians(ORIGIN_LAT))

def merc(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

def main():
    w, s, e, n = BBOX
    mx0, my0 = merc(w, s); mx1, my1 = merc(e, n)   # mercator metres
    # local-metre extent (engine frame)
    width_m, height_m = (e - w) * M_LON, (n - s) * M_LAT
    nx = int(round(width_m / DX))
    # nz sized so mercator pixels are exactly square (service otherwise expands
    # the smaller-scale axis, centred); dz_local then differs from dx by <0.5%.
    nz = int(round((my1 - my0) / ((mx1 - mx0) / nx)))
    print(f"grid {nx}x{nz} local ({width_m:.0f} x {height_m:.0f} m); mercator span "
          f"{mx1-mx0:.0f} x {my1-my0:.0f} m; merc m/px {(mx1-mx0)/nx:.3f} x {(my1-my0)/nz:.3f}")
    grid = np.full((nz, nx), np.nan, dtype=np.float32)
    cols, rows = 2, 4
    for ri in range(rows):
        for ci in range(cols):
            x_a, x_b = nx * ci // cols, nx * (ci + 1) // cols
            z_a, z_b = nz * ri // rows, nz * (ri + 1) // rows  # row 0 north
            bx0 = mx0 + (mx1 - mx0) * x_a / nx; bx1 = mx0 + (mx1 - mx0) * x_b / nx
            by1 = my1 - (my1 - my0) * z_a / nz; by0 = my1 - (my1 - my0) * z_b / nz
            cache = os.path.join(RAW, f"dem3857_{ri}_{ci}_" + "_".join(str(v) for v in BBOX) + ".tif")
            if os.path.exists(cache):
                content = open(cache, "rb").read()
            else:
                content = None
                for attempt in range(8):
                    try:
                        r = requests.get(URL, params=dict(
                            bbox=f"{bx0},{by0},{bx1},{by1}", bboxSR=3857, imageSR=3857,
                            size=f"{x_b-x_a},{z_b-z_a}", format="tiff",
                            pixelType="F32", noData=-9999, f="image"),
                            headers=UA, timeout=300)
                        print(f"tile {ri},{ci} try{attempt} {r.status_code} {len(r.content)}B", flush=True)
                        if r.status_code == 200 and len(r.content) > 10000:
                            content = r.content; break
                    except Exception as ex:
                        print(" ERR", str(ex)[:120], flush=True)
                    time.sleep(5 * (attempt + 1))
                if content is None:
                    raise RuntimeError(f"DEM tile {ri},{ci} failed")
                open(cache, "wb").write(content)
            im = Image.open(io.BytesIO(content))
            assert im.size == (x_b - x_a, z_b - z_a), (im.size, x_b - x_a, z_b - z_a)
            tie, scale = im.tag_v2.get(33922), im.tag_v2.get(33550)
            print(f"tile {ri},{ci} size={im.size} tiepoint=({tie[3]:.1f},{tie[4]:.1f}) "
                  f"req=({bx0:.1f},{by1:.1f}) scale={scale[0]:.3f},{scale[1]:.3f}")
            assert abs(tie[3] - bx0) < scale[0] and abs(tie[4] - by1) < scale[1], "extent expanded!"
            a = np.array(im, dtype=np.float32)
            a[(a < -100) | (a > 1000)] = np.nan
            grid[z_a:z_b, x_a:x_b] = a
    valid = np.isfinite(grid)
    print(f"valid {valid.mean()*100:.2f}%  min {np.nanmin(grid):.1f} max {np.nanmax(grid):.1f} "
          f"mean {np.nanmean(grid):.1f} m NAVD88")
    enc = np.full((nz, nx), 65535, dtype="<u2")
    enc[valid] = np.clip(np.round((grid[valid] - DATUM) * 10), 0, 65534).astype("<u2")
    enc.tofile(os.path.join(SITE_DATA, "dem.bin"))
    x0 = (w - ORIGIN_LON) * M_LON          # west edge, local m
    z0 = (ORIGIN_LAT - n) * M_LAT          # north edge, local m (z south)
    meta = {"nx": nx, "nz": nz, "x0": round(x0, 1), "z0": round(z0, 1),
            "dx": round(width_m / nx, 3), "dz": round(height_m / nz, 3), "file": "dem.bin",
            "encode": "uint16 LE decimetres above datum_m; row 0 = north edge (z0), "
                      "rows advance +dz south; cols advance +dx east from x0; "
                      "pixel (col,row) centre at x0+(col+0.5)*dx, z0+(row+0.5)*dz",
            "datum_m": DATUM, "nodata": 65535, "units": "metres NAVD88",
            "source": "USGS 3DEP (National Map 3DEPElevation ImageServer, EPSG:3857 export, F32; "
                      "service copyright dated 2026-12-22)",
            "registration": "tiepoint/scale asserted per tile vs requested mercator extent; "
                            "local grid equirectangular about origin, mercator scale cos(lat0) applied "
                            "implicitly by nx/nz sizing (<0.15% N-S variation over extent)",
            "valid_pct": round(float(valid.mean() * 100), 2),
            "min_m": round(float(np.nanmin(grid)), 1), "max_m": round(float(np.nanmax(grid)), 1),
            "mean_m": round(float(np.nanmean(grid)), 1)}
    for name, lat, lon in [("Delton", 42.4998, -85.4081), ("Prairieville", 42.5048, -85.4550),
                           ("Banfield", 42.4636, -85.2886), ("Plainwell", 42.4426, -85.6418),
                           ("Kalamazoo", 42.2917, -85.5872), ("Portage", 42.2012, -85.5800),
                           ("Battle_Creek", 42.3212, -85.1797),
                           ("Hastings", 42.6498, -85.2886), ("Middleville", 42.7133, -85.4699)]:
        col = int((lon - w) / (e - w) * nx); row = int((n - lat) / (n - s) * nz)
        meta[f"elev_{name.lower()}_m"] = round(float(grid[row, col]), 1)
    write_json(os.path.join(SITE_DATA, "dem.json"), meta, compact=False)
    write_json(os.path.join(RAW, "dem_counts.json"), meta, compact=False)
    print(json.dumps(meta, indent=1))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""NAIP aerial chunks via USGS National Map NAIPPlus ImageServer.

USDA APFO direct (gis.apfo.usda.gov / naip.imagery1.arcgis.com) was unreachable
through this VM's egress proxy on 2026-12-27; USGS NAIPPlus serves the same
public-domain NAIP programme imagery. Chunks: ~2 km local, 1024 px JPEG
(~1.95 m/px; NAIP native ~0.6 m/px, refetch at 2048 for a detail pass).
Chunk grid is square in EPSG:3857 (4326 exports expand an axis - see DEM);
each chunk's exact local-metre rect is recorded in aerial-index.json.

2026-12-27 expansion: NAIPPlus 504'd for most chunks in slice 1 (5/308).
Retried first on re-run: probe chunks -1_0, 0_0 returned 200 (55s/27s),
but in production 5 of the first 11 attempted chunks 504'd on both
NAIPPlus attempts (~15s/chunk aggregate at 4 workers), so the run was
switched to --fallback-first: public-domain USGSImageryOnly MapServer
export (basemap.nationalmap.gov, also NAIP-based) primary, NAIPPlus as
per-chunk fallback. Default order remains NAIPPlus first.
Cached valid 1024px JPEGs are skipped, so reruns resume. Max 4 workers.
Index + counts are rewritten periodically during the run, so an
interrupted run still leaves an index matching the chunks on disk.

Vintage (sampled 2026-12-27 via NAIPPlus catalog identify at chunk 0_0
centre): primary raster m_4208537_nw_16_060_20220824, MI NAIP 2022,
acquisition 2022-08-24, 0.6 m, USDA-FSA-APFO. Service crdate-20250311,
copyright "USGS, USDA, The National Map: Orthoimagery. March 12, 2025."
USGSImageryOnly copyright: "Data refreshed June, 2024.v1.2" (NAIP-based).
Per-chunk source is recorded as "src" in aerial-index.json; acquisition
date is documented for the sampled centre chunk only, not every chunk.
"""
import argparse, io, json, math, os, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, UA, ORIGIN_LAT, ORIGIN_LON, M_LAT, M_LON, xy, write_json

URL = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage"
FALLBACK_URL = "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export"
SOURCES = [("USGSNAIPPlus", URL, 2), ("USGSImageryOnly", FALLBACK_URL, 3)]
R = 6378137.0
COS0 = math.cos(math.radians(ORIGIN_LAT))
SIDE_MERC = 2000.0 / COS0          # ~2000 local metres
PX = 1024
WORKERS = 4

def merc(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
def unmerc(mx, my):
    return math.degrees(mx / R), math.degrees(2 * math.atan(math.exp(my / R)) - math.pi / 2)

def chunk_list():
    ox, oy = merc(ORIGIN_LON, ORIGIN_LAT)
    w, s, e, n = BBOX
    cx0 = math.floor((merc(w, s)[0] - ox) / SIDE_MERC); cx1 = math.floor((merc(e, n)[0] - ox) / SIDE_MERC)
    # cz southward: chunk cz covers local z [cz*2000,(cz+1)*2000) approx; merc y decreases southward
    cz0 = math.floor((oy - merc(e, n)[1]) / SIDE_MERC); cz1 = math.floor((oy - merc(w, s)[1]) / SIDE_MERC)
    out = []
    for cz in range(cz0, cz1 + 1):
        for cx in range(cx0, cx1 + 1):
            mx0 = ox + cx * SIDE_MERC; mx1 = mx0 + SIDE_MERC
            my1 = oy - cz * SIDE_MERC; my0 = my1 - SIDE_MERC   # my1 = north edge
            lon_w, lat_n = unmerc(mx0, my1); lon_e, lat_s = unmerc(mx1, my0)
            x, z = xy(lon_w, lat_n)
            x2, z2 = xy(lon_e, lat_s)
            out.append({"cx": cx, "cz": cz, "file": f"aerial/{cx}_{cz}.jpg",
                        "x": round(x, 1), "z": round(z, 1),
                        "w": round(x2 - x, 1), "h": round(z2 - z, 1),
                        "bbox_merc": [mx0, my0, mx1, my1]})
    return out

def valid_jpeg(path):
    try:
        if os.path.getsize(path) <= 5000:
            return False
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            return im.format == "JPEG" and im.size == (PX, PX)
    except Exception:
        return False

def fetch(c, known_src=None, sources=SOURCES):
    """Return (chunk, status, src). status: cached / bytes / FAILED."""
    path = os.path.join(SITE_DATA, c["file"])
    if os.path.exists(path) and valid_jpeg(path):
        return c, "cached", known_src or "USGSNAIPPlus"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for src, url, attempts in sources:
        for attempt in range(attempts):
            try:
                r = requests.get(url, params=dict(
                    bbox=",".join(str(v) for v in c["bbox_merc"]), bboxSR=3857, imageSR=3857,
                    size=f"{PX},{PX}", format="jpg", f="image"), headers=UA, timeout=120)
                if r.status_code == 200 and r.content[:2] == b"\xff\xd8":
                    im = Image.open(io.BytesIO(r.content)); im.load()
                    if im.format == "JPEG" and im.size == (PX, PX):
                        tmp = f"{path}.tmp{os.getpid()}_{c['cx']}_{c['cz']}"
                        with open(tmp, "wb") as f:
                            f.write(r.content)
                        os.replace(tmp, path)
                        return c, f"{len(r.content)}B", src
                print(f"chunk {c['cx']}_{c['cz']} {src} try{attempt} "
                      f"{r.status_code} {len(r.content)}B", flush=True)
            except Exception as ex:
                print(f"chunk {c['cx']}_{c['cz']} {src} ERR {str(ex)[:100]}", flush=True)
            time.sleep(5 * (attempt + 1))
    return c, "FAILED", None

def write_index(chunks, done, failed):
    """done: {(cx,cz): src}; failed: [(cx,cz), ...] confirmed failures."""
    by_key = {(c["cx"], c["cz"]): c for c in chunks}
    done_chunks = [by_key[k] for k in sorted(done, key=lambda k: (k[1], k[0]))]
    total = sum(os.path.getsize(os.path.join(SITE_DATA, c["file"])) for c in done_chunks)
    src_counts = Counter(done.values())
    index = {
        "source": "USGS NAIPPlus ImageServer (USDA NAIP programme, public domain) "
                  "and USGSImageryOnly MapServer export (basemap.nationalmap.gov, "
                  "NAIP-based, public domain), order per run "
                  "(--fallback-first when NAIPPlus 504s); "
                  "see per-chunk src. Vintage sampled 2026-12-27: centre chunk "
                  "0_0 primary raster m_4208537_nw_16_060_20220824, MI NAIP 2022, "
                  "acquired 2022-08-24, 0.6 m (NAIPPlus catalog identify); "
                  "NAIPPlus service crdate-20250311; USGSImageryOnly data "
                  "refreshed June 2024. Acquisition date not verified per chunk.",
        "chunk_px": PX, "approx_local_m": 2000, "count": len(done_chunks),
        "planned": len(chunks),
        "failed": [list(k) for k in sorted(failed, key=lambda k: (k[1], k[0]))],
        "pending": len(chunks) - len(done_chunks) - len(failed),
        "sources": dict(src_counts),
        "total_bytes": total,
        "chunks": [{**{k: c[k] for k in ("cx", "cz", "file", "x", "z", "w", "h")},
                    "src": done[(c["cx"], c["cz"])]} for c in done_chunks]}
    write_json(os.path.join(SITE_DATA, "aerial-index.json"), index)
    write_json(os.path.join(RAW, "naip_counts.json"),
               {"aerial_chunks": len(done_chunks), "aerial_planned": len(chunks),
                "aerial_missing": len(chunks) - len(done_chunks),
                "aerial_failed": len(failed), "aerial_bytes": total,
                "aerial_sources": dict(src_counts)}, compact=False)
    return total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fallback-first", action="store_true",
                    help="USGSImageryOnly primary, NAIPPlus fallback (NAIPPlus 504s)")
    args = ap.parse_args()
    sources = list(reversed(SOURCES)) if args.fallback_first else SOURCES
    chunks = chunk_list()
    print(f"{len(chunks)} chunks, side_merc={SIDE_MERC:.1f} local w={chunks[0]['w']} h={chunks[0]['h']} "
          f"sources={[s[0] for s in sources]}", flush=True)
    # Preserve per-chunk source recorded by a previous run for cached files.
    known_src = {}
    idx_path = os.path.join(SITE_DATA, "aerial-index.json")
    if os.path.exists(idx_path):
        try:
            for c in json.load(open(idx_path)).get("chunks", []):
                if c.get("src"):
                    known_src[(c["cx"], c["cz"])] = c["src"]
        except Exception:
            pass
    done, failed = {}, []
    t0 = time.time(); last_write = 0.0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch, c, known_src.get((c["cx"], c["cz"])), sources): c for c in chunks}
        for i, fut in enumerate(as_completed(futs), 1):
            c, status, src = fut.result()
            if status == "FAILED":
                failed.append((c["cx"], c["cz"]))
            else:
                done[(c["cx"], c["cz"])] = src
            if i % 10 == 0 or time.time() - last_write > 60:
                write_index(chunks, done, failed)
                last_write = time.time()
                print(f"  {len(done)}/{len(chunks)} done, {len(failed)} failed, "
                      f"{time.time()-t0:.0f}s elapsed", flush=True)
    total = write_index(chunks, done, failed)
    print(f"done {len(done)} failed {len(failed)} total {total/1e6:.1f} MB "
          f"sources {dict(Counter(done.values()))} in {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Kalamazoo + Calhoun address ranges from Census TIGER 2026 addrfeat.

Why ranges, not points: Kalamazoo County's public parcel situs fields are
redacted and its County Address_Points service states no licence in its
metadata (checked 2026-12-28), so under CONTRIBUTING s5 those points do not
ship. TIGER/Line is CC0 / not copyrighted (acknowledge Census Bureau) and
its address ranges are documented potential ranges; the renderer
interpolates a searched number along the segment and labels the result
estimated. No individual address is fabricated as a record.

Scope (expanded 2026-12-28, the maintainer: Kalamazoo + Battle Creek added):
segments from Kalamazoo County (26077) and Calhoun County (26025)
addrfeat intersecting the region bbox, deduped by TLID+range keeping
the longest street-name variant. Calhoun has no county address-point
layer in the OpenAddresses registry (centerlines only, no licence
stated), so ranges + OSM carry Battle Creek addressing.
Raw zip cached in raw/tiger2026/ (never deployed).
"""
import json, os, struct, sys, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, UA, xy, write_json

COUNTIES = tuple(os.environ["MITM_TIGER_COUNTIES"].split(",")) if os.environ.get("MITM_TIGER_COUNTIES") else ("26077", "26025")  # Kalamazoo, Calhoun; Hastings expansion adds Kent/Ionia/Eaton fringes via env
URL_TMPL = "https://www2.census.gov/geo/tiger/TIGER2026/ADDRFEAT/tl_2026_{}_addrfeat.zip"
CACHE = os.path.join(RAW, "tiger2026")

def ensure_raw(county):
    os.makedirs(CACHE, exist_ok=True)
    zpath = os.path.join(CACHE, f"tl_2026_{county}_addrfeat.zip")
    if not os.path.exists(zpath):
        req = urllib.request.Request(URL_TMPL.format(county), headers=UA)
        with urllib.request.urlopen(req, timeout=180) as r, open(zpath, "wb") as f:
            f.write(r.read())
    with zipfile.ZipFile(zpath) as z:
        z.extractall(CACHE)
    return os.path.join(CACHE, f"tl_2026_{county}_addrfeat")

def read_dbf(path):
    d = open(path, "rb").read()
    nrec, = struct.unpack("<I", d[4:8])
    hlen, = struct.unpack("<H", d[8:10]); rlen, = struct.unpack("<H", d[10:12])
    fields, off = [], 32
    while d[off] != 0x0D:
        fields.append((d[off:off+11].split(b"\0")[0].decode(), d[off+16])); off += 32
    rows = []
    for i in range(nrec):
        rec = d[hlen+i*rlen:hlen+(i+1)*rlen]; pos = 1; vals = {}
        for name, ln in fields:
            vals[name] = rec[pos:pos+ln].decode(errors="ignore").strip(); pos += ln
        rows.append(vals)
    return rows

def read_shp_polylines(path):
    d = open(path, "rb").read()
    shapes, off = [], 100
    while off < len(d):
        _rec, clen = struct.unpack(">2i", d[off:off+8]); off += 8
        body = d[off:off+clen*2]; off += clen*2
        stype, = struct.unpack("<i", body[0:4])
        if stype == 0:
            shapes.append([]); continue
        nparts, npts = struct.unpack("<2i", body[36:44])
        parts = struct.unpack("<%di" % nparts, body[44:44+4*nparts])
        pts = [struct.unpack("<2d", body[44+4*nparts+16*i:44+4*nparts+16*i+16])
               for i in range(npts)]
        lines = []
        for pi in range(nparts):
            s = parts[pi]; e = parts[pi+1] if pi+1 < nparts else npts
            lines.append(pts[s:e])
        shapes.append(lines)
    return shapes

def num(s):
    try: return int(s)
    except (TypeError, ValueError): return None

def main():
    best = {}
    kept = skipped_norange = skipped_outside = 0
    rows_total = 0
    per_county = {}
    for county in COUNTIES:
      base = ensure_raw(county)
      rows = read_dbf(base + ".dbf")
      shapes = read_shp_polylines(base + ".shp")
      assert len(rows) == len(shapes), (len(rows), len(shapes))
      rows_total += len(rows)
      before = len(best)
      for row, lines in zip(rows, shapes):
          lf, lt, rf, rt = (num(row[k]) for k in ("LFROMHN", "LTOHN", "RFROMHN", "RTOHN"))
          if lf is None and rf is None:
              skipped_norange += 1; continue
          pts = [p for line in lines for p in line]
          if not pts: continue
          lons = [p[0] for p in pts]; lats = [p[1] for p in pts]
          if max(lats) < BBOX[1] or min(lats) > BBOX[3] or max(lons) < BBOX[0] or min(lons) > BBOX[2]:
              skipped_outside += 1; continue
          # longest part is the segment geometry
          line = max(lines, key=len)
          rec = {"name": row["FULLNAME"], "zip_l": row["ZIPL"], "zip_r": row["ZIPR"],
                 "l": [lf, lt] if lf is not None else None,
                 "r": [rf, rt] if rf is not None else None,
                 "parity_l": row["PARITYL"], "parity_r": row["PARITYR"],
                 "p": [[round(v, 1) for v in xy(lon, lat)] for lon, lat in line],
                 "src": "tiger2026-addrfeat", "tlid": row["TLID"]}
          key = (row["TLID"], lf, lt, rf, rt)
          if key not in best or len(rec["name"]) > len(best[key]["name"]):
              best[key] = rec
      per_county[county] = len(best) - before
    out = sorted(best.values(), key=lambda r: (r["name"], r["tlid"]))
    write_json(os.path.join(SITE_DATA, "address_ranges.json"), out)
    counts = {"tiger_addrfeat_rows_counties": rows_total,
              "tiger_ranges": len(out),
              "tiger_ranges_per_county": per_county,
              "skipped_no_range": skipped_norange,
              "skipped_outside_bbox": skipped_outside,
              "counties": list(COUNTIES)}
    write_json(os.path.join(RAW, "tiger_ranges_counts.json"), counts, compact=False)
    print(counts)

if __name__ == "__main__":
    main()

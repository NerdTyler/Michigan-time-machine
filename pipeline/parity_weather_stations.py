#!/usr/bin/env python3
"""Parity phase 1: NOAA GHCN-Daily stations in/near Michigan region bbox.
Open data (NOAA NCEI, public). Writes parity-data/weather-stations.json.
No site/ edits, no deploy. Station list only; daily series fetch is a
phase-2 slice step (pack like PH weather-daily.js)."""
import json, math, os, urllib.request

BBOX = (-85.78, 42.05, -85.12, 42.58)  # lon0,lat0,lon1,lat1 (manifest)
MARGIN = 0.35  # degrees, to catch Battle Creek/Kalamazoo airport stations
URL = "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/doc/ghcnd-stations.txt"
OUT = os.path.join(os.path.dirname(__file__), "..", "parity-data", "weather-stations.json")

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "michigan-time-machine parity-prep"})
    text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    rows = []
    for line in text.splitlines():
        if len(line) < 41:
            continue
        sid, lat, lon = line[0:11].strip(), float(line[12:20]), float(line[21:30])
        name, state = line[41:71].strip(), line[38:40].strip()
        if BBOX[0]-MARGIN <= lon <= BBOX[2]+MARGIN and BBOX[1]-MARGIN <= lat <= BBOX[3]+MARGIN:
            inside = BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]
            rows.append({"id": sid, "name": name, "state": state, "lat": lat, "lon": lon,
                         "inside_bbox": inside})
    rows.sort(key=lambda r: (not r["inside_bbox"], r["name"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = {"source": URL, "licence": "NOAA NCEI public data",
           "bbox": BBOX, "margin_deg": MARGIN,
           "counts": {"stations_near": len(rows),
                      "inside_bbox": sum(r["inside_bbox"] for r in rows)},
           "stations": rows,
           "note": "Inventory only. Record spans/elements verified per station at phase-2 fetch; estimated fallback labelled where no record."}
    json.dump(doc, open(OUT, "w"), indent=1)
    print(json.dumps(doc["counts"]))
    for r in rows:
        print(r["id"], r["name"], r["lat"], r["lon"], "IN" if r["inside_bbox"] else "near")

if __name__ == "__main__":
    main()

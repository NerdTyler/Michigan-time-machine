#!/usr/bin/env python3
"""Parity slice 2 (weather): pack real NOAA GHCN-Daily records for the
Michigan Time Machine anchor stations into site/data/weather.json.

Source (public, no account): NOAA NCEI Global Historical Climatology
Network - Daily, per-station CSV access files:
  https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/<STATION_ID>.csv
Raw CSVs are cached under raw/ghcn/ (never shipped); reruns reuse the
cache unless --refresh is given. One request per station, 1s apart.

Packed format (browser-usable, gzip-friendly):
  {
    "tier": "documented",            # recorded days only; no estimates
    "fields": ["tmaxC","tminC","prcpMm","snowMm","snwdMm"],
    "scales": [10,10,10,1,1],        # stored = round(value * scale)
    "stations": [ {
        "id": ..., "name": ..., "lat": ..., "lon": ..., "elev_m": ...,
        "source_url": ..., "span": {"start": "YYYY-MM-DD", "end": ...},
        "counts": {"rows": N, "tmaxC": N, ...},   # non-null days
        "element_spans": {"tmaxC": ["YYYY-MM-DD","YYYY-MM-DD"], ...},
        "years": { "2020": [[tmax...],[tmin...],[prcp...],
                            [snow...],[snwd...]], ... }
    } ]
  }
Lookup: station.years[year][field_index][day_of_year - 1] / scale.
null = no recorded value that day (missing, or rejected by GHCN
quality flag). An element array may be shorter than the year (trailing
nulls trimmed) or empty; an absent year means no recorded day at all
that year. Values are exact GHCN integers (tenths of degC / tenths of
mm for prcp, whole mm for snow/snwd) -- no rounding loss.
Pre-record / missing days are simply absent: any estimated fallback in
the UI must be labelled estimated and never blended with this tier.
"""
import argparse, csv, datetime, gzip, io, json, os, sys, time, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW_DIR = os.path.join(ROOT, "raw", "ghcn")
OUT = os.environ.get("MITM_WEATHER_OUT") or os.path.join(ROOT, "site", "data", "weather.json")
STATIONS_JSON = os.path.join(ROOT, "parity-data", "weather-stations.json")
BASE = ("https://www.ncei.noaa.gov/data/"
        "global-historical-climatology-network-daily/access/")

# Anchor stations (PARITY-DESIGN-2026-12-28.md slice 2) + Gull Lake coop.
STATION_IDS = [
    "USW00094815",  # KALAMAZOO BATTLE CREEK INTL AP
    "USW00014815",  # BATTLE CREEK KELLOGG AP
    "USC00204239",  # KALAMAZOO (coop)
    "USC00206630",  # PLAINWELL DAM (coop)
    "US1MIBR0020",  # DELTON 1.0 SE (CoCoRaHS)
    "USC00203504",  # GULL LAKE BIOLOGICAL STN (coop)
    "USC00203661",  # HASTINGS (coop, added Hastings expansion 2026-12-28)
]

# GHCN element -> (packed field, scale, plausible stored-value range).
# GHCN-Daily units: TMAX/TMIN tenths degC, PRCP tenths mm,
# SNOW/SNWD whole mm. Ranges are sanity gates only; anything outside
# is dropped to null and counted, never silently kept.
ELEMENTS = [
    ("TMAX", "tmaxC", 10, -700, 600),
    ("TMIN", "tminC", 10, -700, 600),
    ("PRCP", "prcpMm", 10, 0, 2000),
    ("SNOW", "snowMm", 1, 0, 2000),
    ("SNWD", "snwdMm", 1, 0, 3000),
]


def fetch(sid, refresh):
    """Return raw CSV text, caching under raw/ghcn/ (never shipped)."""
    os.makedirs(RAW_DIR, exist_ok=True)
    cache = os.path.join(RAW_DIR, sid + ".csv")
    if os.path.exists(cache) and not refresh:
        with open(cache, encoding="utf-8", errors="replace") as f:
            return f.read(), "cache"
    url = BASE + sid + ".csv"
    req = urllib.request.Request(
        url, headers={"User-Agent": "michigan-time-machine parity-weather"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        text = resp.read().decode("utf-8", "replace")
    tmp = cache + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, cache)
    return text, "downloaded"


def parse(sid, text):
    """Parse one GHCN access CSV into packed per-year element arrays."""
    reader = csv.DictReader(io.StringIO(text))
    cols = reader.fieldnames or []
    meta = {"id": sid, "name": None, "lat": None, "lon": None,
            "elev_m": None}
    days = {}  # date -> [v0..v4] stored ints or None
    stats = {"rows": 0, "duplicate_dates": 0, "qc_rejected": 0,
             "out_of_range": 0, "trace_prcp_days": 0}
    for row in reader:
        if not row.get("DATE"):
            continue
        stats["rows"] += 1
        if meta["name"] is None:
            meta["name"] = (row.get("NAME") or "").strip() or None
            for key, col in (("lat", "LATITUDE"), ("lon", "LONGITUDE"),
                             ("elev_m", "ELEVATION")):
                try:
                    meta[key] = float(row[col])
                except (TypeError, ValueError, KeyError):
                    meta[key] = None
        date = datetime.date.fromisoformat(row["DATE"].strip())
        if date in days:
            stats["duplicate_dates"] += 1
        vals = [None] * len(ELEMENTS)
        for i, (elem, _field, _scale, lo, hi) in enumerate(ELEMENTS):
            raw = (row.get(elem) or "").strip()
            if raw == "":
                continue
            # *_ATTRIBUTES is "mflag,qflag,sflag"; a non-empty qflag
            # means the value failed GHCN quality checks -> null.
            attrs = (row.get(elem + "_ATTRIBUTES") or "").split(",")
            mflag = attrs[0].strip() if len(attrs) > 0 else ""
            qflag = attrs[1].strip() if len(attrs) > 1 else ""
            if elem == "PRCP" and mflag == "T":
                stats["trace_prcp_days"] += 1  # trace; stored value 0
            if qflag:
                stats["qc_rejected"] += 1
                continue
            try:
                v = int(float(raw))
            except ValueError:
                stats["out_of_range"] += 1
                continue
            if v == -9999:
                continue
            if not lo <= v <= hi:
                stats["out_of_range"] += 1
                continue
            vals[i] = v
        days[date] = vals
    if not days:
        raise SystemExit(f"{sid}: no data rows parsed (columns={cols})")

    counts, spans = {}, {}
    for i, (_e, field, _s, _lo, _hi) in enumerate(ELEMENTS):
        have = [d for d in sorted(days) if days[d][i] is not None]
        counts[field] = len(have)
        spans[field] = ([have[0].isoformat(), have[-1].isoformat()]
                        if have else None)

    years = {}
    for date in sorted(days):
        vals = days[date]
        if all(v is None for v in vals):
            continue
        y = years.setdefault(str(date.year),
                             [None] * len(ELEMENTS))
        for i in range(len(ELEMENTS)):
            if y[i] is None:
                leap = (date.year % 4 == 0 and
                        (date.year % 100 != 0 or date.year % 400 == 0))
                y[i] = [None] * (366 if leap else 365)
            doy = date.timetuple().tm_yday - 1
            y[i][doy] = vals[i]
    # Trim trailing nulls per element-year; absent index reads as null.
    for y in years.values():
        for i in range(len(ELEMENTS)):
            arr = y[i]
            while arr and arr[-1] is None:
                arr.pop()

    station = dict(meta)
    station.update({
        "tier": "documented",
        "source_url": BASE + sid + ".csv",
        "span": {"start": min(days).isoformat(),
                 "end": max(days).isoformat()},
        "counts": dict({"rows": stats["rows"]}, **counts),
        "element_spans": spans,
        "qc_rejected": stats["qc_rejected"],
        "out_of_range_dropped": stats["out_of_range"],
        "duplicate_dates": stats["duplicate_dates"],
        "trace_prcp_days": stats["trace_prcp_days"],
        "years": years,
    })
    return station


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true",
                    help="re-download instead of using raw/ghcn cache")
    args = ap.parse_args()

    # Cross-check anchor IDs against the phase-1 inventory if present.
    if os.path.exists(STATIONS_JSON):
        inv = {s["id"] for s in
               json.load(open(STATIONS_JSON))["stations"]}
        missing = [s for s in STATION_IDS if s not in inv]
        if missing:
            print(f"WARNING: not in weather-stations.json: {missing}",
                  file=sys.stderr)

    stations = []
    for n, sid in enumerate(STATION_IDS):
        text, how = fetch(sid, args.refresh)
        st = parse(sid, text)
        stations.append(st)
        print(f"{sid} {st['name']} [{how}] rows={st['counts']['rows']} "
              f"span={st['span']['start']}..{st['span']['end']} "
              + " ".join(f"{f}={st['counts'][f]}"
                         for _e, f, _s, _l, _h in ELEMENTS))
        if how == "downloaded" and n < len(STATION_IDS) - 1:
            time.sleep(1)  # respect NCEI rate limits

    doc = {
        "dataset": "NOAA NCEI Global Historical Climatology Network - "
                   "Daily (GHCN-Daily), per-station access CSVs",
        "source": BASE + "<STATION_ID>.csv",
        "licence": "NOAA NCEI public data (U.S. Government); cite "
                   "NOAA NCEI GHCN-Daily",
        "retrieved": datetime.date.today().isoformat(),
        "tier": "documented",
        "tier_note": "Recorded station days only. Missing/pre-record "
                     "days are absent (null/absent year); any UI "
                     "fallback must be labelled estimated, never "
                     "blended with these records.",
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
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    blob = json.dumps(doc, separators=(",", ":")).encode()
    with open(OUT, "wb") as f:
        f.write(blob)
    print(f"wrote {OUT}: {len(blob)} bytes raw, "
          f"{len(gzip.compress(blob, 9))} bytes gzip-9, "
          f"{len(stations)} stations")


if __name__ == "__main__":
    main()

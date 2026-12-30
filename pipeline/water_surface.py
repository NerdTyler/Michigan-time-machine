#!/usr/bin/env python3
"""Per-body water surface elevation estimator (design proof).

Production bake (integration phase) assigns every water record:
  elev_m      surface elevation NAVD88 (polygon: one value;
              line: per-vertex profile, smoothed monotonic downstream)
  elev_src    'nhd' documented | 'dem' estimated | 'great-lakes' documented
  kind2       lake|pond|reservoir|river|stream|ditch|canal|wetland|marsh
  width_m     lines only, by class/order proxy (estimated)
  era_from/to dams/millponds/reservoirs where documented, else null
Renderer then draws polygons at elev_m-260 and lines as ribbons
following the profile; boat/swim read the same surface function.
This module proves the DEM estimator on shipped geometry.
"""
import math, statistics
from water_audit import load_dem, dem_at, interior_samples, pct


def polygon_surface(meta, h, poly):
    """Estimated surface: median DEM over interior samples.
    3DEP is hydro-flattened over lakes, so interior DEM ~= surface.
    Returns (elev_m, interior_p90-p10 flatness_m, n)."""
    interior = interior_samples(meta, h, poly)
    if not interior:
        shore = [dem_at(meta, h, p[0], p[1]) for p in poly]
        shore = [v for v in shore if v is not None]
        return (pct(shore, 0.1), None, 0) if shore else (None, None, 0)
    # flatness = median-p10: robust to island/shore samples inside
    # outer-ring-only polygons (Crooked Lake p90 is island terrain)
    return (statistics.median(interior),
            statistics.median(interior) - pct(interior, 0.1), len(interior))


def line_profile(meta, h, pts):
    """Per-vertex DEM profile, smoothed and forced non-increasing
    in digitised direction only if that direction is downhill
    overall (OSM waterways are normally digitised downstream;
    NHD flowdir is authoritative at integration)."""
    vals = [dem_at(meta, h, p[0], p[1]) for p in pts]
    vals = [v if v is not None else (vals[i-1] if i else 0)
            for i, v in enumerate(vals)]
    if len(vals) >= 2 and vals[-1] > vals[0]:
        vals = vals[::-1]  # digitised upstream; profile only
    sm = []
    for i in range(len(vals)):
        lo, hi = max(0, i - 2), min(len(vals), i + 3)
        sm.append(statistics.median(vals[lo:hi]))
    for i in range(1, len(sm)):  # water does not flow uphill
        sm[i] = min(sm[i], sm[i - 1])
    return sm


WIDTH_BY_KIND = {  # metres, estimated; NHDPlus stream order refines
    "river": 28.0, "canal": 10.0, "stream": 4.0,
    "ditch": 2.0, "drain": 2.5,
}

#!/usr/bin/env python3
"""Tests: water surface estimator on real shipped geometry + DEM."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from water_audit import load_dem, load_water, RENDER_ELEV
from water_surface import polygon_surface, line_profile

meta, h = load_dem()
water = load_water()
fails = 0
def check(name, cond, detail=""):
    global fails
    print(("OK  " if cond else "FAIL"), name, detail)
    if not cond:
        fails += 1

# Named lakes: DEM-estimated surface far from constant render elev,
# interior flat (hydro-flattened DEM) => estimator is sound.
expect = {"Crooked Lake": (281.8, 1.5), "Wall Lake": (282.2, 1.5),
          "Gun Lake": (226.2, 1.5), "Gull Lake": (267.6, 1.5),
          "Austin Lake": (260.1, 1.5)}
for name, (want, tol) in expect.items():
    polys = [w for w in water if w.get("name") == name and not w.get("line")]
    polys.sort(key=lambda w: -(w.get("area") or 0))
    elev, flat, n = polygon_surface(meta, h, polys[0]["p"])
    check(name, abs(elev - want) <= tol, f"surface~{elev:.1f} m want {want}+/-{tol}")
    check(name + " flat interior", flat is not None and flat < 2.0,
          f"median-p10={flat:.2f} m n={n}")
    if name != "Austin Lake":
        check(name + " render error large", abs(RENDER_ELEV - elev) > 5,
              f"error {RENDER_ELEV-elev:+.1f} m")

# River profile: monotonic non-increasing after smoothing, real drop.
segs = [w for w in water if w.get("name") == "Gun River" and w.get("line")]
prof = line_profile(meta, h, max(segs, key=lambda w: len(w["p"]))["p"])
check("Gun River profile monotonic",
      all(prof[i] <= prof[i-1] + 1e-9 for i in range(1, len(prof))),
      f"{prof[0]:.1f} -> {prof[-1]:.1f} m over {len(prof)} verts")
check("Gun River below render elev", max(prof) < RENDER_ELEV - 20,
      f"max {max(prof):.1f} vs render {RENDER_ELEV}")

print("RESULT:", "ALL OK" if fails == 0 else f"{fails} FAIL")
sys.exit(1 if fails else 0)

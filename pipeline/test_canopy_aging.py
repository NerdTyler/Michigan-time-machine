#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canopy_proof import era_forest_fraction, tree_age_scale, seeded_birth

fails = []
def check(name, cond):
    print(("OK  " if cond else "FAIL"), name)
    if not cond:
        fails.append(name)

# era anchors: forest collapses lumber era, recovers, UP > south
check("1830 state ~0.95", abs(era_forest_fraction(1830, "state") - 0.95) < 1e-9)
check("1920 low < 1830 and < 2026",
      era_forest_fraction(1920) < era_forest_fraction(1830)
      and era_forest_fraction(1920) < era_forest_fraction(2026))
check("UP > south modern", era_forest_fraction(2026, "up") > era_forest_fraction(2026, "south"))
check("monotonic recovery 1920->2026",
      all(era_forest_fraction(y) <= era_forest_fraction(y + 10)
          for y in range(1920, 2020, 10)))
# aging curve
check("sapling small", tree_age_scale(2) < 0.35)
check("mature plateau", tree_age_scale(50) == 1.0)
check("senescent decline", tree_age_scale(85) < tree_age_scale(60))
check("gone after lifespan", tree_age_scale(120) == 0.0)
check("unborn zero", tree_age_scale(-5) == 0.0)
check("seeded birth deterministic", seeded_birth(42) == seeded_birth(42))
check("seeded birth range", all(1900 <= seeded_birth(i) <= 2022 for i in range(500)))
# proof results: placed coverage within tolerance of satellite target
res = json.load(open(os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "canopy-proof/results.json")))
for s in res["samples"]:
    check(f"{s['sample']} placed ratio 0.85-1.05",
          0.85 <= s["placed_ratio"] <= 1.05)
    check(f"{s['sample']} current ratio < placed (gap proven)",
          s["current_ratio"] < s["placed_ratio"])
print("RESULT:", "ALL OK" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)

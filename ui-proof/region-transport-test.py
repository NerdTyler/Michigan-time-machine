#!/usr/bin/env python3
"""Adapter logic test against Port Huron source data (read-only):
bucket radius, era gates, search — mirrors site/index.html ph adapter.
Not a render test; screenshots remain the maintainer QA (renderer blocked)."""
import json, math, pathlib, sys
PH = pathlib.Path.home() / "workspace/port-huron-diorama/site/data"
fails = []
def check(c, m):
    print(("OK  " if c else "FAIL"), m)
    if not c: fails.append(m)

man = json.load(open(PH / "manifest.json"))
bld = json.load(open(PH / "buildings.json"))["b"]
streets = json.load(open(PH / "streets.json"))["segments"]
water = json.load(open(PH / "water.json"))["water"]
index = json.load(open(PH / "index.json"))
trees = json.load(open(PH / "trees-index.json"))
check(len(bld) == man["counts"]["buildings"] == 148666, f"buildings {len(bld)}")
check(man["counts"]["buildings_unknown_year"] == 97229, "unknown-year 97,229")
check(len(index["addr"]) == 89611, f"addresses {len(index['addr'])}")

# spawn: Port Huron town centre via adapter phXZ
sx = (-82.452 + 82.45) * 81541; sz = (43.0 - 42.974) * 111093
def centroid(flat):
    n = len(flat) / 2
    return sum(flat[0::2]) / n, sum(flat[1::2]) / n
def near_buckets(items, pt, radius=5600):
    out = []
    buckets = {}
    for it in items:
        x, z = pt(it); k = (math.floor(x/4000), math.floor(z/4000))
        buckets.setdefault(k, []).append(it)
    for (bx, bz), v in buckets.items():
        if math.hypot((bx+.5)*4000-sx, (bz+.5)*4000-sz) < radius: out += v
    return out

near = near_buckets(bld, lambda r: centroid(r[4]))
check(5000 < len(near) < 80000, f"buildings in near buckets at spawn: {len(near)}")
def hash_u(x, z):  # JS hashU equivalent sign behaviour not needed; share only
    h = (int(round(x*10)) * 374761393) ^ (int(round(z*10)) * 668265263)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFFFFFF) / 4294967296
CDF = [(1830,0),(1850,.01),(1880,.04),(1900,.08),(1920,.14),(1940,.22),(1960,.45),(1980,.70),(2000,.90),(2026,1)]
def share(y):
    for i in range(1, len(CDF)):
        a, fa = CDF[i-1]; b, fb = CDF[i]
        if y <= b: return fa + (fb-fa)*(y-a)/(b-a)
    return 1
for year in (1830, 1900, 1950, 2026):
    shown = sum(1 for r in near if (r[2] and r[2] <= year) or
                (not r[2] and hash_u(r[4][0], r[4][1]) < share(year)))
    print(f"     era {year}: {shown} of {len(near)} near buildings shown")
    if year == 2026: check(shown == len(near), "2026 shows all near buildings")
    if year == 1830: check(shown < len(near) * 0.02, "1830 shows ~no modern stock")
doc1950 = sum(1 for r in near if r[2] and r[2] <= 1950)
check(doc1950 > 1000, f"documented-year buildings by 1950 near spawn: {doc1950}")

snear = near_buckets(streets, lambda r: r["pts"][len(r["pts"])//2])
check(len(snear) > 1000, f"street segments near spawn: {len(snear)}")
check(all((not s.get("born")) or s["born"] <= 2026 for s in snear), "street born years sane")
wnear = near_buckets(water, lambda r: centroid(r[1]), 9000)
check(len(wnear) > 10, f"water polys near spawn: {len(wnear)}")
hits = [a for a in index["addr"] if "military" in a[0].lower()]
check(len(hits) > 50, f"search 'military' address hits: {len(hits)} e.g. {hits[0]}")
tt = [t for t in trees["tiles"] if math.hypot(t[0]*2000+1000-sx, t[1]*2000+1000-sz) < 3600]
check(0 < len(tt) < 60, f"tree tiles near spawn: {len(tt)} ({sum(t[2] for t in tt)} trees)")
cx, cz = math.floor(sx/1000), math.floor(sz/1000)
check(man["cx0"] <= cx < man["cx1"] and man["cz0"] <= cz < man["cz1"],
      f"aerial chunk at spawn {cx}_{cz} inside grid")
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)

#!/usr/bin/env python3
"""Audit fixes F2/F4: tree violations + web DEM.

F4: remove base trees standing in a building footprint, water polygon,
or road width (map law: trees never in roads/water/buildings). Removed
records are counted and kept in raw/trees_removed_2026-12-28.json
(outside site/, never deployed); metadata is retained, not stripped.
F2: dem_web.bin = dem.bin downsampled x4 for the browser (full 10 m
dem.bin stays in the package for self-host/museum use).
"""
import json, math, os, struct, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RAW, SITE_DATA, write_json

def pip(px, pz, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi = poly[i]; xj, zj = poly[j]
        if ((zi > pz) != (zj > pz)) and (px < (xj-xi)*(pz-zi)/(zj-zi)+xi):
            inside = not inside
        j = i
    return inside

def seg_dist(px, pz, x1, z1, x2, z2):
    dx, dz = x2-x1, z2-z1; L2 = dx*dx+dz*dz
    t = 0 if L2 == 0 else max(0, min(1, ((px-x1)*dx+(pz-z1)*dz)/L2))
    return math.hypot(px-(x1+t*dx), pz-(z1+t*dz))

def main():
    load = lambda n: json.load(open(os.path.join(SITE_DATA, n)))
    b, w, r, trees = load("buildings.json"), load("water.json"), load("roads.json"), load("trees.json")
    CELL = 100.0
    bgrid, wgrid, rgrid = defaultdict(list), defaultdict(list), defaultdict(list)
    for x in b:
        xs = [q[0] for q in x["p"]]; zs = [q[1] for q in x["p"]]
        for gx in range(int(min(xs)//CELL), int(max(xs)//CELL)+1):
            for gz in range(int(min(zs)//CELL), int(max(zs)//CELL)+1):
                bgrid[(gx, gz)].append(x["p"])
    for x in w:
        if x.get("line"): continue
        xs = [q[0] for q in x["p"]]; zs = [q[1] for q in x["p"]]
        step = 500.0 if (max(xs)-min(xs) > 8000 or max(zs)-min(zs) > 8000) else CELL
        key = "big" if step == 500.0 else None
        for gx in range(int(min(xs)//step), int(max(xs)//step)+1):
            for gz in range(int(min(zs)//step), int(max(zs)//step)+1):
                wgrid[(key, gx, gz) if key else (gx, gz)].append(x["p"])
    for x in r:
        p = x["p"]; hw = (x.get("width") or 6) / 2
        for i in range(len(p)-1):
            (x1, z1), (x2, z2) = p[i], p[i+1]
            for gx in range(int((min(x1,x2)-hw-2)//CELL), int((max(x1,x2)+hw+2)//CELL)+1):
                for gz in range(int((min(z1,z2)-hw-2)//CELL), int((max(z1,z2)+hw+2)//CELL)+1):
                    rgrid[(gx, gz)].append((x1, z1, x2, z2, hw))
    kept, removed = [], []
    why = {"building": 0, "water": 0, "road": 0}
    for tx, tz, s in trees:
        gx, gz = int(tx//CELL), int(tz//CELL); reason = None
        if any(pip(tx, tz, p) for p in bgrid.get((gx, gz), [])): reason = "building"
        elif any(pip(tx, tz, p) for p in wgrid.get((gx, gz), [])) or \
             any(pip(tx, tz, p) for p in wgrid.get(("big", int(tx//500), int(tz//500)), [])):
            reason = "water"
        elif any(seg_dist(tx, tz, x1, z1, x2, z2) < hw
                 for x1, z1, x2, z2, hw in rgrid.get((gx, gz), [])):
            reason = "road"
        if reason:
            why[reason] += 1; removed.append([tx, tz, s, reason])
        else:
            kept.append([tx, tz, s])
    write_json(os.path.join(SITE_DATA, "trees.json"), kept)
    removed_path = os.path.join(RAW, "trees_removed_2026-12-28.json")
    prior = json.load(open(removed_path)) if os.path.exists(removed_path) else []
    seen = {(r[0], r[1], r[2]) for r in prior}
    merged_removed = prior + [r for r in removed
                              if (r[0], r[1], r[2]) not in seen]
    write_json(removed_path, merged_removed)
    # DEM web downsample x4 (nearest, same encoding/datum)
    dem = load("dem.json")
    raw = open(os.path.join(SITE_DATA, "dem.bin"), "rb").read()
    u = struct.unpack("<%dH" % (len(raw)//2), raw)
    step = 4
    nx = (dem["nx"] + step - 1) // step; nz = (dem["nz"] + step - 1) // step
    out = []
    for row in range(nz):
        base = min(dem["nz"]-1, row*step) * dem["nx"]
        for col in range(nx):
            out.append(u[base + min(dem["nx"]-1, col*step)])
    web = dict(dem); web.update({"nx": nx, "nz": nz, "dx": dem["dx"]*step,
                                 "dz": dem["dz"]*step, "file": "dem_web.bin",
                                 "derived": "dem.bin downsampled x4 nearest for browser; full dem.bin retained in package"})
    with open(os.path.join(SITE_DATA, "dem_web.bin"), "wb") as f:
        f.write(struct.pack("<%dH" % len(out), *out))
    write_json(os.path.join(SITE_DATA, "dem_web.json"), web, compact=False)
    counts = {"trees_before": len(trees), "trees_after": len(kept),
              "trees_removed": len(removed), "removed_why": why,
              "dem_web_nx": nx, "dem_web_nz": nz,
              "dem_web_bytes": os.path.getsize(os.path.join(SITE_DATA, "dem_web.bin"))}
    write_json(os.path.join(RAW, "fix_trees_dem_counts.json"), counts, compact=False)
    print(counts)

if __name__ == "__main__":
    main()

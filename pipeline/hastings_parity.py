#!/usr/bin/env python3
"""Hastings expansion parity appends: signage nodes + facade/yard-tree
archetypes for NEW buildings only (existing records untouched).
Stage-aware via MITM_SITE_DATA. Signage: OSM Overpass north strip,
dedupe by node id vs parity-data/signage.json, append to both.
Facades: estimated urban/rural archetype by analogy (no new listing
research claimed), Hastings/Middleville/Woodland/Nashville-fringe
profiles; yard trees appended to trees_listing with exclusion checks.
"""
import collections, hashlib, json, math, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SITE_DATA, RAW, ORIGIN_LAT, ORIGIN_LON, M_LAT, M_LON, write_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRIP = (42.58, -85.78, 42.74, -85.12)  # s,w,n,e new area only

def signage():
    q = f"""[out:json][timeout:180];
(
 node["highway"="traffic_signals"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["highway"="stop"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["highway"="street_lamp"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["highway"="crossing"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["highway"="bus_stop"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["railway"="level_crossing"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["man_made"="water_tower"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
 node["amenity"="fountain"]({STRIP[0]},{STRIP[1]},{STRIP[2]},{STRIP[3]});
);
out body;"""
    cache = os.path.join(RAW, "hastings_signage_overpass.json")
    if os.path.exists(cache):
        doc_in = json.load(open(cache))
    else:
        data = urllib.parse.urlencode({"data": q}).encode()
        req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=data,
                                     headers={"User-Agent": "michigan-time-machine hastings-expansion"})
        doc_in = json.load(urllib.request.urlopen(req, timeout=240))
        json.dump(doc_in, open(cache, "w"))
    def kind(tags):
        for k in ("highway", "railway", "man_made", "amenity"):
            if k in tags:
                return f"{k}={tags[k]}"
        return "other"
    src_path = os.path.join(ROOT, "parity-data/signage.json")
    src = json.load(open(src_path))
    have = {n["id"] for n in src["nodes"]}
    added = []
    for e in doc_in.get("elements", []):
        if e["type"] != "node" or e["id"] in have:
            continue
        have.add(e["id"])
        added.append({"id": e["id"], "lat": e["lat"], "lon": e["lon"],
                      "kind": kind(e.get("tags", {})),
                      "name": e.get("tags", {}).get("name", "")})
    src["nodes"] += added
    src["bbox_swen"] = [42.05, -85.78, 42.74, -85.12]
    src["counts"] = {"nodes": len(src["nodes"]),
                     "by_kind": dict(collections.Counter(n["kind"] for n in src["nodes"]))}
    json.dump(src, open(src_path, "w"), indent=1)
    KINDS = ["highway=traffic_signals", "highway=stop", "railway=level_crossing",
             "highway=crossing", "highway=bus_stop", "highway=street_lamp",
             "man_made=water_tower", "amenity=fountain"]
    nodes, counts = [], collections.Counter()
    for n in src["nodes"]:
        x = round((n["lon"] - ORIGIN_LON) * M_LON, 1)
        z = round((ORIGIN_LAT - n["lat"]) * M_LAT, 1)
        nodes.append([x, z, KINDS.index(n["kind"])])
        counts[n["kind"]] += 1
    out = {"source": "OpenStreetMap via Overpass (ODbL), measured nodes; era gates estimated",
           "kinds": KINDS, "counts": dict(counts), "total": len(nodes), "nodes": nodes}
    write_json(os.path.join(SITE_DATA, "signage.json"), out)
    print("signage added", len(added), "total", len(nodes), dict(counts))
    return {"signage_added": len(added), "signage_total": len(nodes),
            "signage_counts": dict(counts)}

TOWNS = {  # lat, lon, radius m, trees/house, tree cap
    "Hastings": (42.6498, -85.2886, 3500, 2, 3600),
    "Middleville": (42.7133, -85.4699, 2800, 3, 2200),
    "Woodland": (42.7268, -85.1344, 2000, 3, 900),
    "Nashville": (42.6032, -85.0941, 2200, 3, 700),  # western fringe in bbox
    "Freeport": (42.705, -85.335, 2000, 3, 900),
}
PROFILES = {
    "Hastings": dict(profile="hastings-urban-traditional", material="painted wood / brick / vinyl siding",
        walls=[0xe0d4ba,0xcbb59a,0xb98d76,0xa4745c,0xd8d2c4,0xc4cdbd], roofs=[0x403a36,0x55443a,0x363c40],
        trim=0xf6f1e2, porch=0.66, deck=0.24, crown=(8.0,13.0)),
    "Middleville": dict(profile="middleville-traditional", material="painted wood / vinyl siding",
        walls=[0xe3dcc8,0xd7dfd2,0xc9d2dc,0xe8e2d2,0xd2c4ae], roofs=[0x403a36,0x55443a,0x363c40],
        trim=0xf6f1e2, porch=0.68, deck=0.30, crown=(8.0,13.0)),
    "Woodland": dict(profile="woodland-farmhouse", material="vinyl siding",
        walls=[0xe6e1d2,0xd9d2bd,0xcac0aa,0xf0ead8], roofs=[0x4b443e,0x6a7378,0x7a3f32],
        trim=0xf7f2e4, porch=0.60, deck=0.30, crown=(6.0,12.0)),
    "Nashville": dict(profile="nashville-traditional", material="painted wood / vinyl siding",
        walls=[0xe3dcc8,0xd7dfd2,0xe8e2d2,0xd2c4ae], roofs=[0x403a36,0x55443a,0x363c40],
        trim=0xf6f1e2, porch=0.66, deck=0.28, crown=(8.0,13.0)),
    "Freeport": dict(profile="freeport-farmhouse", material="vinyl siding",
        walls=[0xe6e1d2,0xd9d2bd,0xcac0aa,0xf0ead8], roofs=[0x4b443e,0x6a7378,0x7a3f32],
        trim=0xf7f2e4, porch=0.60, deck=0.30, crown=(6.0,12.0)),
}

def xy(lat, lon): return ((lon-ORIGIN_LON)*M_LON, (ORIGIN_LAT-lat)*M_LAT)
def cent(p): return (sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p))
def h01(s): return int(hashlib.sha256(s.encode()).hexdigest()[:12], 16)/float(0xffffffffffff)
def pick(seq, u): return seq[min(len(seq)-1, int(u*len(seq)))]
def dist_seg(px, pz, a, b):
    ax, az = a; bx, bz = b; dx, dz = bx-ax, bz-az; L = dx*dx+dz*dz
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(pz-az)*dz)/L))
    return math.hypot(px-(ax+t*dx), pz-(az+t*dz))
def in_poly(px, pz, p):
    inside = False
    for i in range(len(p)):
        x1, z1 = p[i]; x2, z2 = p[(i+1) % len(p)]
        if (z1 > pz) != (z2 > pz) and px < (x2-x1)*(pz-z1)/(z2-z1)+x1:
            inside = not inside
    return inside

class Grid:
    def __init__(self, cell=100): self.cell = cell; self.d = collections.defaultdict(list)
    def add_bbox(self, item, minx, minz, maxx, maxz):
        for gx in range(int(minx//self.cell), int(maxx//self.cell)+1):
            for gz in range(int(minz//self.cell), int(maxz//self.cell)+1):
                self.d[(gx, gz)].append(item)
    def near(self, x, z): return self.d.get((int(x//self.cell), int(z//self.cell)), [])

def facades():
    load = lambda n: json.load(open(os.path.join(SITE_DATA, n)))
    buildings, roads, water = load("buildings.json"), load("roads.json"), load("water.json")
    trees_listing = load("trees_listing.json")
    town_xy = {n: xy(lat, lon) for n, (lat, lon, _, _, _) in TOWNS.items()}
    bgrid, rgrid, wgrid = Grid(), Grid(), Grid()
    for b in buildings:
        xs = [q[0] for q in b["p"]]; zs = [q[1] for q in b["p"]]
        bgrid.add_bbox(b, min(xs)-3, min(zs)-3, max(xs)+3, max(zs)+3)
    for r in roads:
        p = r["p"]; half = (r.get("width") or 6)/2 + 2.45
        for a, b in zip(p, p[1:]):
            rgrid.add_bbox((a, b, half), min(a[0], b[0])-half-2, min(a[1], b[1])-half-2,
                           max(a[0], b[0])+half+2, max(a[1], b[1])+half+2)
    for w in water:
        p = w["p"]; xs = [q[0] for q in p]; zs = [q[1] for q in p]
        wgrid.add_bbox(w, min(xs)-5, min(zs)-5, max(xs)+5, max(zs)+5)
    def clear(x, z):
        for b in bgrid.near(x, z):
            if in_poly(x, z, b["p"]): return False
            if min(dist_seg(x, z, a, b2) for a, b2 in zip(b["p"], b["p"][1:]+b["p"][:1])) < 2.25:
                return False
        seen = set()
        for a, b, half in rgrid.near(x, z):
            k = (a[0], a[1], b[0], b[1])
            if k in seen: continue
            seen.add(k)
            if dist_seg(x, z, a, b) < half: return False
        for w in wgrid.near(x, z):
            if not w.get("line") and in_poly(x, z, w["p"]): return False
            if min(dist_seg(x, z, a, b) for a, b in zip(w["p"], w["p"][1:])) < 3.75:
                return False
        return True
    def front_edge(b):
        cx, cz = cent(b["p"]); best = None; segs = []
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                segs += rgrid.d.get((int(cx//100)+dx, int(cz//100)+dz), [])
        for a, bb, half in segs:
            d = dist_seg(cx, cz, a, bb)
            if best is None or d < best[0]: best = (d, a, bb)
        chosen = None
        for a, bb in zip(b["p"], b["p"][1:]+b["p"][:1]):
            length = math.hypot(bb[0]-a[0], bb[1]-a[1])
            if length < 3: continue
            mx, mz = (a[0]+bb[0])/2, (a[1]+bb[1])/2
            score = dist_seg(mx, mz, best[1], best[2]) if best else math.hypot(mx-cx, mz-cz)
            if chosen is None or score < chosen[0]: chosen = (score, a, bb, mx, mz, length)
        if not chosen: return [round(cx, 1), round(cz, 1), 0, -1, 6]
        _, a, bb, mx, mz, length = chosen
        tx, tz = (bb[0]-a[0])/length, (bb[1]-a[1])/length
        nx, nz = -tz, tx
        if (mx-cx)*nx + (mz-cz)*nz < 0: nx, nz = -nx, -nz
        return [round(mx, 1), round(mz, 1), round(nx, 3), round(nz, 3), round(length, 1)]

    z_old_edge = (ORIGIN_LAT - 42.58) * M_LAT  # z south; new area z < this
    counts = collections.Counter(); added = []; added_grid = Grid(20)
    for t in trees_listing:
        added_grid.add_bbox(t, t[0]-8, t[1]-8, t[0]+8, t[1]+8)
    def spaced(x, z, min_d):
        return all(math.hypot(x-t[0], z-t[1]) >= min_d for t in added_grid.near(x, z))
    fac_before = sum(1 for b in buildings if b.get("facade"))
    for b in buildings:
        if b.get("facade"):
            continue  # existing records untouched
        cx, cz = cent(b["p"])
        if cz > z_old_edge:
            continue  # only north-strip buildings
        town = min(TOWNS, key=lambda n: math.hypot(cx-town_xy[n][0], cz-town_xy[n][1]))
        if math.hypot(cx-town_xy[town][0], cz-town_xy[town][1]) > TOWNS[town][2]:
            continue
        kind = (b.get("kind") or "yes").lower(); area = b.get("area") or 0; height = b.get("h") or 0
        house = 55 <= area <= 450 and 2.8 <= height <= 11 and kind in ("yes", "house", "detached", "residential", "farm", "farmhouse", "bungalow")
        outbuilding = 20 <= area < 180 and height <= 8 and kind in ("yes", "garage", "garages", "barn", "shed", "service", "roof")
        if not (house or outbuilding):
            continue
        seed = f"{town}|{b.get('src_id')}|{cx:.1f}|{cz:.1f}"
        u = [h01(seed+str(i)) for i in range(8)]; prof = PROFILES[town]
        if outbuilding and not house:
            facade = dict(profile="rural-outbuilding", material="metal / vinyl siding",
                wall=pick([0xb9bcb8, 0x9aa19d, 0x8f4a3c, 0xd8d2c2], u[0]),
                roof=pick([0x6d7478, 0x596066, 0x7a4a3a], u[1]), trim=0xece8da,
                porch=False, deck=False, front=front_edge(b), confidence="estimated",
                src="estimated-urban-archetype-2026-12-28")
            counts[town+"_outbuildings"] += 1
        else:
            facade = dict(profile=prof["profile"], material=prof["material"],
                wall=pick(prof["walls"], u[0]), roof=pick(prof["roofs"], u[1]), trim=prof["trim"],
                porch=u[2] < prof["porch"], deck=u[3] < prof["deck"], front=front_edge(b),
                confidence="estimated", src="estimated-urban-archetype-2026-12-28")
            counts[town+"_houses"] += 1
        b["facade"] = facade
        if not house:
            continue
        desired, cap = TOWNS[town][3], TOWNS[town][4]
        xs = [q[0] for q in b["p"]]; zs = [q[1] for q in b["p"]]
        half_diag = math.hypot(max(xs)-min(xs), max(zs)-min(zs))/2
        fx, fz, fnx, fnz, _ = facade["front"]
        placed = 0
        for attempt in range(48):
            if placed >= desired or counts[town+"_trees"] >= cap: break
            a = h01(seed+"tree"+str(attempt))*math.tau
            rad = half_diag + 5 + h01(seed+"rad"+str(attempt))*13
            x = cx + math.cos(a)*rad; z = cz + math.sin(a)*rad
            if ((x-cx)*fnx + (z-cz)*fnz)/max(rad, 1) > 0.45: continue
            if not clear(x, z): continue
            if not spaced(x, z, 7): continue
            lo, hi = prof["crown"]
            crown = lo + h01(seed+"crown"+str(attempt))*(hi-lo)
            tree = [round(x, 1), round(z, 1), round(crown, 1)]
            added.append(tree); added_grid.add_bbox(tree, x-8, z-8, x+8, z+8)
            placed += 1; counts[town+"_trees"] += 1
        counts[town+"_houses_with_trees"] += 1 if placed else 0
    write_json(os.path.join(SITE_DATA, "buildings.json"), buildings)
    write_json(os.path.join(SITE_DATA, "trees_listing.json"), trees_listing + added)
    out = {"facades_before": fac_before,
           "facades_added": sum(1 for b in buildings if b.get("facade")) - fac_before,
           "facades_total": sum(1 for b in buildings if b.get("facade")),
           "trees_listing_added": len(added),
           "trees_listing_total": len(trees_listing) + len(added),
           "by_town": dict(counts)}
    print(json.dumps(out, indent=1))
    return out

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    res = {}
    if which in ("all", "signage"): res.update(signage())
    if which in ("all", "facades"): res.update(facades())
    cp = os.path.join(RAW, "hastings_parity_counts.json")
    prior = json.load(open(cp)) if os.path.exists(cp) else {}
    prior.update(res)
    write_json(cp, prior, compact=False)

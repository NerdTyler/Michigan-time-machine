#!/usr/bin/env python3
"""Validate site/data (tiled format v0.3.0) + personal-data ship gate."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BBOX, RAW, SITE_DATA, M_LAT, M_LON, ORIGIN_LAT, ORIGIN_LON

def load(n): return json.load(open(os.path.join(SITE_DATA, n)))
fails = []
def check(cond, msg):
    print(("OK  " if cond else "FAIL"), msg)
    if not cond: fails.append(msg)

man = load("manifest.json")
check(man["bbox"] == list(BBOX), f"manifest bbox {man['bbox']}")
check(man["origin"] == {"lat": ORIGIN_LAT, "lon": ORIGIN_LON}, "manifest origin unchanged")
check("port_huron" in man["regions"] and man["regions"]["port_huron"].get("bbox"),
      f"port_huron region referenced bbox={man['regions'].get('port_huron',{}).get('bbox')}")

xmax = (BBOX[2] - ORIGIN_LON) * M_LON + 1500; xmin = (BBOX[0] - ORIGIN_LON) * M_LON - 1500
zmax = (ORIGIN_LAT - BBOX[1]) * M_LAT + 1500; zmin = (ORIGIN_LAT - BBOX[3]) * M_LAT - 1500
def inb(x, z): return xmin <= x <= xmax and zmin <= z <= zmax

ti = load("tiles/index.json")
def layer_recs(layer):
    recs = []
    for key in ti["layers"][layer]["tiles"]:
        recs += json.load(open(os.path.join(SITE_DATA, "tiles", f"{layer}_{key}.json")))
    return recs

b = layer_recs("buildings")
check(len(b) == ti["layers"]["buildings"]["count"], f"buildings tiles total n={len(b)}")
check(all(len(x["p"]) >= 4 and x["h"] > 0 and "year" in x and "kind" in x and "addr" in x for x in b),
      "buildings schema (all tiles)")
check(all(inb(p[0], p[1]) for x in b[::37] for p in x["p"]), "buildings coords in extent (sampled)")
r = layer_recs("roads")
r_uniq = {(x.get("src_id"), tuple(x["p"][0]), len(x["p"])) for x in r}
check(len(r_uniq) == ti["layers"]["roads"]["count"],
      f"roads tiles deduped n={len(r_uniq)} (tile records {len(r)})")
check(all(len(x["p"]) >= 2 and x["cls"] and x["width"] > 0 for x in r), "roads schema (all tiles)")
w = layer_recs("water")
w_uniq = {(x.get("src_id"), tuple(x["p"][0]), len(x["p"])) for x in w}
check(len(w_uniq) == ti["layers"]["water"]["count"],
      f"water tiles deduped n={len(w_uniq)} (tile records {len(w)})")
check(all(len(x["p"]) >= 2 for x in w), "water schema (all tiles)")
a = load("addresses.json")
check(all(x["a"] and inb(x["x"], x["z"]) for x in a), f"addresses schema n={len(a)}")
p = load("pois.json")
check(all(x["kind"] and inb(x["x"], x["z"]) for x in p), f"pois schema n={len(p)}")
t = layer_recs("trees")
check(len(t) == ti["layers"]["trees"]["count"] and all(len(x) == 3 and x[2] > 0 for x in t),
      f"trees tiles schema n={len(t)}")
lt = layer_recs("trees_listing")
check(len(lt) == ti["layers"]["trees_listing"]["count"] and all(len(x) == 3 and x[2] > 0 for x in lt),
      f"trees_listing tiles schema n={len(lt)}")
fac = [x["facade"] for x in b if x.get("facade")]
check(all(f.get("confidence") == "estimated" and
          f.get("src") in ("aggregate-listing-reference-2026-12-27",
                           "estimated-urban-archetype-2026-12-28") and
          not ({"addr","address","photo","price","agent","owner","interior","floorplan"} & set(f))
          for f in fac), f"facade tier/no-address-data n={len(fac)}")
lm = load("landmarks.json")
check(all(x["name"] and x["confidence"] in ("documented","bracketed","estimated")
          and x["basis"] and len(x["p"]) >= 4 and x["h"] > 0
          and (x["year_from"] is None or 1700 <= x["year_from"] <= 2026)
          and not ({"owner","phone","email","interior","floorplan"} & set(x)) for x in lm),
      f"landmarks schema/tiers n={len(lm)} (doc {sum(1 for x in lm if x['confidence']=='documented')}/"
      f"brack {sum(1 for x in lm if x['confidence']=='bracketed')}/"
      f"est {sum(1 for x in lm if x['confidence']=='estimated')})")
rg = load("address_ranges.json")
check(all(x["name"] and len(x["p"]) >= 2 and x["src"] == "tiger2026-addrfeat" and (x["l"] or x["r"])
          for x in rg), f"address_ranges schema n={len(rg)}")
dw = load("dem_web.json")
check(os.path.getsize(os.path.join(SITE_DATA, "dem_web.bin")) == dw["nx"] * dw["nz"] * 2,
      f"dem_web.bin size == {dw['nx']}x{dw['nz']}x2")
check(man.get("version") == "0.3.0" and man.get("era_model", {}).get("cdf"),
      f"manifest version/era_model {man.get('version')}")
_idx = open(os.path.join(os.path.dirname(SITE_DATA), "index.html")).read()
check("v0.3.0" in _idx and "separate client" not in _idx and "innerHTML" not in _idx
      and "aerial-index.json" in _idx and "address_ranges.json" in _idx
      and "landmarks.json" in _idx and "data/tiles/" in _idx
      and "Kalamazoo" in _idx and "Battle Creek" in _idx,
      "index version/honesty/wiring (tiles, landmarks, ranges, aerial)")
tours = load("tours.json"); labels = load("labels.json")
check(len(tours["tours"]) == 4 and all(t["stops"] for t in tours["tours"])
      and all(st["confidence"] in ("documented","bracketed","estimated") and st["sources"]
              and inb(st["x"], st["z"]) for t in tours["tours"] for st in t["stops"]),
      f"museum tours n={len(tours['tours'])} stops={[len(t['stops']) for t in tours['tours']]}")
check(len(labels["labels"]) == len(lm)
      and all(l["confidence"] in ("documented","bracketed","estimated") and l["sources"]
              for l in labels["labels"]),
      f"museum labels n={len(labels['labels'])}")
check(os.path.exists(os.path.join(os.path.dirname(SITE_DATA), "museum.js"))
      and "museum.js" in _idx and "PHTMMuseum.init" in _idx
      and "kiosk=1" in _idx and "Nothing has been sent to any museum" in _idx,
      "museum module wired (kiosk/tours/labels, no museum contact claim)")
pl = {x["n"] for x in load("places.json")}
need = {"Delton","Prairieville","Banfield","Plainwell","Kalamazoo","Portage","Battle Creek"}
check(need <= pl, f"anchor places present {sorted(pl & need)}")
dem = load("dem.json")
size = os.path.getsize(os.path.join(SITE_DATA, "dem.bin"))
check(size == dem["nx"] * dem["nz"] * 2, f"dem.bin size {size} == {dem['nx']}x{dem['nz']}x2")
ai = load("aerial-index.json")
missing = [c["file"] for c in ai["chunks"] if not os.path.exists(os.path.join(SITE_DATA, c["file"]))]
check(not missing and ai["count"] == ai["planned"],
      f"aerial chunks present {ai['count']}/{ai['planned']} missing={len(missing)}")
from PIL import Image
sample = ai["chunks"][::max(1, len(ai["chunks"]) // 12)][:12]
check(all(Image.open(os.path.join(SITE_DATA, c["file"])).size == (1024, 1024) for c in sample),
      "aerial sample dims 1024x1024")
base_path = os.path.join(RAW, "baseline_v014.json")
if os.path.exists(base_path):
    base = json.load(open(base_path)); smp = base["sample"]
    check(smp["building_0"] in b and smp["building_mid"] in b and smp["road_0"] in r
          and a[0] == smp["address_0"],
          "v0.1.4 baseline sample records unchanged in tiles")
pat = re.compile(r'"(owner|phone|email|mobile|fax|contact:[^"]*|ref_name|addr:owner)"\s*:', re.I)
hits = []
for root, _, names in os.walk(os.path.dirname(SITE_DATA)):
    if "download" in root.split(os.sep):
        continue
    for nm in names:
        if nm.endswith((".json", ".md", ".txt", ".html")):
            txt = open(os.path.join(root, nm), errors="ignore").read()
            hits += [(nm, m.group(0)) for m in pat.finditer(txt)]
check(not hits, f"personal-key scan of site/ clean (hits={hits[:5]})")
for key, n in [("buildings", len(b)), ("roads", len(r_uniq)), ("water", len(w_uniq)),
               ("addresses", len(a)), ("pois", len(p)), ("trees", len(t)),
               ("trees_listing_estimated", len(lt)), ("trees_total", len(t) + len(lt)),
               ("facades_estimated", len(fac)), ("landmarks", len(lm)),
               ("address_ranges_tiger", len(rg)), ("aerial_chunks", ai["count"])]:
    check(man["counts"].get(key) == n, f"manifest count {key}={man['counts'].get(key)} == file {n}")
print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)

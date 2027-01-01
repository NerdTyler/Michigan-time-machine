#!/usr/bin/env python3
"""Validate site/data (tiled format v0.5.0) + personal-data ship gate."""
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
check(man.get("version") in ("0.5.0","0.6.0","0.7.0","0.8.0","0.8.1","0.8.2","0.8.3","0.8.4","0.9.0","1.0.0") and man.get("era_model", {}).get("cdf"),
      f"manifest version/era_model {man.get('version')}")
_idx = open(os.path.join(os.path.dirname(SITE_DATA), "index.html")).read()
check(("v"+man["version"]) in _idx and "separate client" not in _idx and "innerHTML" not in _idx
      and "aerial-index.json" in _idx and "address_ranges.json" in _idx
      and "landmarks.json" in _idx and "data/tiles/" in _idx
      and "Kalamazoo" in _idx and "Battle Creek" in _idx and "Hastings" in _idx and "Middleville" in _idx,
      "index version/honesty/wiring (tiles, landmarks, ranges, aerial)")
check('id="phwalk"' in _idx and "switchRegion" in _idx
      and "/PortHuron/data/manifest.json" in _idx
      and "extension of the Port Huron Time Machine" in _idx
      and "flagship" in _idx
      and "pos.x+=(Math.sin(yaw)*f-Math.cos(yaw)*s)*sp" in _idx
      and "180-yaw*180/Math.PI" in _idx,
      "region transport + controls fix + extension identity wired")
tours = load("tours.json"); labels = load("labels.json")
check(len(tours["tours"]) == 5 and all(t["stops"] for t in tours["tours"])
      and all(st["confidence"] in ("documented","bracketed","estimated") and st["sources"]
              and inb(st["x"], st["z"]) for t in tours["tours"] for st in t["stops"]),
      f"museum tours n={len(tours['tours'])} stops={[len(t['stops']) for t in tours['tours']]}")
_cats = {}
for _l in labels["labels"]: _cats[_l.get("category","landmark")] = _cats.get(_l.get("category","landmark"),0)+1
_content = [l for l in labels["labels"] if l.get("category") in ("interior","statue","event")]
_gated_names = ("State Theatre interior","Bernard Historical Museum interior","Kimball House interior",
                "C.W. Post statue","Stone History Tower",
                "Delton first postmaster","Kellogg factory fire")
check(len(labels["labels"]) == len(lm) + 39 and _cats == {"landmark":64,"interior":9,"statue":10,"event":18}
      and man["counts"].get("exhibit_labels") == 101 and man["counts"].get("content_labels") == 37
      and all(l["confidence"] in ("documented","bracketed","estimated") and l["sources"]
              for l in labels["labels"])
      and all(l["placementConfidence"] == "estimated" and l["coordNote"] and inb(l["x"], l["z"])
              and 1830 <= l["eraFrom"] <= l["year"] <= l["eraTo"] <= 2026
              and any("http" in src or "landmarks.json" in src for src in l["sources"])
              and not ({"photo","plan","geometry","owner","phone","email"} & set(l))
              for l in _content)
      and len({l["id"] for l in labels["labels"]}) == 101
      and not any(g in l["title"] for g in _gated_names for l in _content),
      f"museum labels n={len(labels['labels'])} cats={_cats} gated-7 absent ugrr shipped")
check('id="improveBtn"' in _idx and 'id="createBtn"' in _idx
      and 'id="wikpanel"' in _idx and "WIKI_KIND=1837" in _idx
      and "oral-history tier" in _idx and "never paste an nsec" in _idx
      and "whitelist-gated" in _idx and "publish gate" in _idx
      and "github.com/NerdTyler/Michigan-time-machine/issues/new" in _idx
      and "nsec1" not in _idx.replace("nsec1[0-9a-z]",""),
      "wiki contribute UI wired (improve/create/kind1837/honest relay gate)")
_contrib = open(os.path.join(os.path.dirname(SITE_DATA), "contributing.md")).read()
check("Rules version: 1.3.0" in _contrib and "## 15. Wikipedia-style" in _contrib
      and "kind 1837" in _contrib,
      "contributing rules v1.3.0 wiki section synced to site")
check(os.path.exists(os.path.join(os.path.dirname(SITE_DATA), "museum.js"))
      and "museum.js" in _idx and "PHTMMuseum.init" in _idx
      and "kiosk=1" in _idx and "Nothing has been sent to any museum" in _idx,
      "museum module wired (kiosk/tours/labels, no museum contact claim)")

# parity systems (v0.6.0+)
_par = open(os.path.join(os.path.dirname(SITE_DATA), "parity.js")).read()
check("initParity" in _idx and "parity.js" in _idx and "parity.tick" in _idx
      and "KeyG" in _idx and "KeyE" in _idx and "KeyI" in _idx
      and "edge(13)" in _idx,
      "parity module wired (tick, G/E/I keys, D-pad down ghosts)")
_sign = load("signage.json")
check(_sign["total"] == 13933 and sum(_sign["counts"].values()) == 13933
      and man["counts"].get("signage_nodes") == 13933,
      f"signage measured nodes n={_sign['total']} counts={_sign['counts']}")
_wx = load("weather.json")
check(len(_wx["stations"]) == 7 and _wx["tier"] == "documented"
      and all(s.get("source_url") and s.get("span") for s in _wx["stations"]),
      "weather GHCN pack 7 stations documented spans/sources")
check("estimated climate fallback" in _par and "never blended" in _par
      and "fictional aggregate" in _par and "private-home boundary" in _par
      and "off by default" in _par and "no autoplay" in _par,
      "parity honesty labels (weather/traffic/interiors/sound)")
_heroes = load("heroes.json")
check(len(_heroes["placements"]) == len(lm),
      f"hero placements n={len(_heroes['placements'])} builders={_heroes['builders']}")


_tr = load("transit.json")
check(_tr["counts"] == {"stops": 1051, "routes": 26, "shape_points": 5612}
      and man["counts"].get("transit_stops") == 1051,
      f"transit GTFS stops/routes {_tr['counts']}")
check("AERIAL_EPOCHS" in _idx and "imagery.michigan.gov" in _idx
      and "ground condition 1997" in _idx and "modelled ground" in _idx,
      "era aerial epochs streamed + pre-1998 honesty")
check(os.path.exists(os.path.join(os.path.dirname(SITE_DATA), "manifest.webmanifest"))
      and os.path.exists(os.path.join(os.path.dirname(SITE_DATA), "sw.js"))
      and "serviceWorker" in _idx and "installable web app" in _idx,
      "standalone PWA manifest + service worker wired")


_ph = load("photo-spots.json")
check(_ph["counts"]["spots"] == 14 and all(
      s["rights_status"] == "cleared" and s["rights_advisory_verbatim"]
      and os.path.exists(os.path.join(SITE_DATA, s["image"].replace("data/","")))
      for s in _ph["spots"]),
      "photo spots 14 rights-cleared, images present")

pl = {x["n"] for x in load("places.json")}
need = {"Delton","Prairieville","Banfield","Plainwell","Kalamazoo","Portage","Battle Creek","Hastings","Middleville","Woodland"}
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

# bottom-up band 1: 10 new counties cap (the maintainer 2026-12-29)
_band_path=os.path.join(SITE_DATA,"bands","band1","manifest.json")
if os.path.exists(_band_path):
    _band=json.load(open(_band_path))
    check(_band.get("counties")==["Berrien","Cass","St Joseph","Branch","Hillsdale","Lenawee","Monroe","Van Buren","Jackson","Washtenaw"],
          f"band1 exactly 10 new counties {_band.get('counties')}")
    check("Wayne" not in str(_band.get("counties")),
          "band1 cap: Wayne not in band1")
    for _layer,_info in _band.get("layers",{}).items():
        _tiles=_info.get("tiles") or []
        _keys=_tiles if isinstance(_tiles,list) else list(_tiles)
        _missing=[k for k in _keys if not os.path.exists(
            os.path.join(SITE_DATA,"bands","band1",f"{_layer}_{k}.json"))]
        check(not _missing,f"band1 {_layer} tiles present n={len(_keys)} missing={len(_missing)}")
    _blm=load("bands/band1/landmarks.json")["landmarks"]
    check(len(_blm)==35 and all(x["confidence"] in ("documented","bracketed","estimated")
          and x["sources"] and x["lat"] and x["lon"] for x in _blm),
          f"band1 landmarks n={len(_blm)} tiers/sources")
    _can=load("canopy.json")
    check(len(_can["tiles"])>100,f"detail canopy TCC tiles n={len(_can['tiles'])}")
    _w_elev=[r for r in w if r.get("elev_m") is not None]
    check(len(_w_elev)==len(w),f"detail water elev_m on all records {len(_w_elev)}/{len(w)}")

# bottom-up band 2: next 10 counties (the maintainer 2026-12-29)
_band2_path=os.path.join(SITE_DATA,"bands","band2","manifest.json")
if os.path.exists(_band2_path):
    _b2=json.load(open(_band2_path))
    check(_b2.get("counties")==["Wayne","Ottawa","Kent","Ionia","Eaton","Ingham","Livingston","Oakland","Macomb","St Clair"],
          f"band2 exactly next 10 counties {_b2.get('counties')}")
    check("Wayne" in str(_b2.get("counties")),"band2 contains Wayne")
    check(_b2.get("water_elev_missing")==0,
          f"band2 water elev missing={_b2.get('water_elev_missing')}")
    check(_b2.get("counts",{}).get("landmarks")==40,
          f"band2 landmarks={_b2.get('counts',{}).get('landmarks')}")

# bottom-up band 3: next 10 counties (the maintainer 2026-12-30)
_band3_path=os.path.join(SITE_DATA,"bands","band3","manifest.json")
if os.path.exists(_band3_path):
    _b3=json.load(open(_band3_path))
    check(_b3.get("counties")==["Clinton","Shiawassee","Genesee","Lapeer","Muskegon","Montcalm","Gratiot","Sanilac","Saginaw","Newaygo"],
          f"band3 exactly next 10 counties {_b3.get('counties')}")
    check(not any(c in str(_b3.get("counties")) for c in ["Mecosta","Isabella","Midland","Bay","Tuscola","Huron"]),
          "county 31 not started")
    check(_b3.get("water_elev_missing")==0,
          f"band3 water elev missing={_b3.get('water_elev_missing')}")
    check(_b3.get("counts",{}).get("landmarks")==40,
          f"band3 landmarks={_b3.get('counts',{}).get('landmarks')}")
    _b3addr=load("bands/band3/addresses.json")
    check(len(_b3addr)==_b3.get("counts",{}).get("addresses"),
          f"band3 addresses searchable file n={len(_b3addr)}")

print("\nRESULT:", "ALL OK" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)

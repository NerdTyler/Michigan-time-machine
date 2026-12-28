# Michigan Time Machine — add Kalamazoo County + Battle Creek, 2026-12-28

the maintainer orders (2026-12-28 12:33 ET): "add kalamazoo county", then seconds
later "i want kalamazoo and battle creek added" (right after v0.1.4
 audit/gaps ship). Kalamazoo County fully contained + City of Battle
Creek fully contained.

## Scope / bounds
- Expand the existing region extent to fully contain Kalamazoo County.
  Keep origin/frame constants unchanged so every existing coordinate
  stays put; new bbox = union(current bbox, county boundary bbox +
  small margin), county boundary verified from an open source
  (Census TIGER), exact numbers recorded here.
- All layers extended into the new area: OSM buildings/roads/water/
  POIs/places/trees, Microsoft fill, addresses (Barry/Allegan GIS +
  OSM + TIGER ranges; Kalamazoo county address points remain
  licence-gated — do NOT ship), DEM + dem_web, aerial chunks for the
  new area only (existing 308 kept), facades/trees estimated tiers,
  Kalamazoo landmarks ranked by attention.
- Destination ~/workspace/delton-time-machine only; free ~48G at
  start; new output cap 4G; check free space before aerial wave;
  never auto-delete the maintainer's files; old zips retained.
- Open/free data only; no paid source, no accounts, no museum
  contact; personal data stripped at bake + scanned; confidence
  tiers never blended; Street View not viewed unless actually viewed
  (generic lane: say so); Port Huron synced never rebaked.
- One editor lane; update this checkpoint at each phase.
- Finish: v0.2.0 validated, packaged, deployed, live-verified by
  content/hash/counts, siblings unchanged — or exact blocker named.

## Baseline v0.1.4 (live-verified 12:32 ET)
46,907 buildings / 19,384 addresses + 1,230 TIGER ranges / 20
landmarks / 35,848 trees / 6,161 facades / 308 aerial chunks;
bbox lon -85.72..-85.20, lat 42.35..42.58; initial load 24.21 MB raw.

## Phase log
- 2026-12-28 12:33 ET: order received, lane dispatched.

- 2026-12-28 ~12:40 ET: extents verified from Census TIGERweb REST
  (TIGER/Line Jan 1 2026 vintage, CC0, queried today, raw cache
  raw/tiger2026/county_city_extents.json): Kalamazoo County GEOID
  26077 bbox lon -85.766066..-85.293623, lat 42.069327..42.421522;
  Battle Creek city place bbox lon -85.298024..-85.131825, lat
  42.246071..42.359396. New region bbox = union(current, county+0.01,
  city+0.01) rounded outward: lon -85.78..-85.12, lat 42.05..42.58
  (~54.3 x 58.9 km; rectangle includes neighbouring-county fringes,
  labelled honestly). Origin/frame constants unchanged. Baseline
  v0.1.4 hashes/counts/sample records snapshotted raw/baseline_v014.json
  for unchanged-coordinate proof. Free space 48G. Next gate: OSM
  expansion-strip fetch + merge (existing records untouched, dedupe
  by src_id), then MS fill, addresses/TIGER (26077+26025), DEM, aerial.
- ~12:45 ET: landmark research lane done (research-kalamazoo-battlecreek.md:
  32 candidates, documented 28 / estimated 4; Street View not viewed).
  Calhoun County: OpenAddresses registry has centerlines only, no
  address points, no licence stated -> county points do not ship
  (same gate as Kalamazoo); TIGER ranges 26077+26025 + OSM carry it.
  Aerial: 868 chunks planned (+560 new), fallback-first fetch running,
  existing 308 cached/untouched. OSM expansion fetch running (14 tiles;
  buildings 51,284 elements in expansion tiles). MS quadkeys unchanged
  (cached tiles cover new rectangle). Service restart killed first
  OSM/aerial runs mid-flight; both resumed from cache, no data loss.
- ~12:55 ET: aerial DONE 868/868 (308 old cached untouched + 560 new;
  sources USGSImageryOnly 848 / USGSNAIPPlus 20, 270.6 MB). OSM merge
  DONE append-only, baseline sample unchanged=true: buildings_osm
  2,922 -> 51,446 (+48,524; named 1,522; year-known 29), roads 13,272
  -> 75,216 (rail 576), water 1,375 -> 3,769, OSM addresses +5,747,
  POIs 1,060 -> 13,199, places 33 -> 114 (Kalamazoo/Portage/Battle
  Creek present), base trees 26,619 -> 126,168 (nodes +8,100, wood
  scatter +91,449 estimated). Personal keys dropped at bake: phone
  1,965 / owner 145 / fax 103 / email 110 / mobile 15 / contact:* 12.
  MS fill DONE: 152,349 candidates in new area, +108,273 fill,
  44,076 dup of existing; buildings total 203,704. TIGER ranges DONE:
  20,168 (Kalamazoo 14,288 + Calhoun 5,880). County address fringes
  DONE: +2,097 (Barry 977 / Allegan 1,120); addresses total 27,228.
  Perf: buildings.json 58 MB raw -> lazy 4 km tile split planned
  (pipeline/tile_layers.py, records unchanged, merge-back lossless).
  Next: DEM (5428x5895), facades/trees, tree-violation filter,
  landmarks (18 Kzoo/Portage + 10 Battle Creek anchored; cut named),
  renderer tiles+culling, manifest/validate/docs, v0.2.0 ship.
- ~13:05 ET COMPLETION: v0.2.0 packaged, deployed, live-verified.
  Final counts: buildings 203,704 / roads 75,216 / water 3,769 /
  addresses 27,228 + 20,168 TIGER ranges / POIs 13,199 / places 114 /
  trees 148,814 (violations 0) / facades 62,024 / landmarks 48
  (31/3/14) / aerial 868/868 / DEM 5428x5895. validate.py ALL OK,
  scans clean, zip 323,187,853 B sha256 7d6e3b4a..., live version
  0.2.0 + index hash == local + manifest/tile/anchor counts match +
  zip range 206 + siblings unchanged. Initial load 17.25 MB raw /
  4.74 MB gzip excl. aerial. Failures: first OSM/aerial runs killed
  by service restart (resumed from cache); first rsync quoting error
  (no transfer, retried). Gated: county address licences, Regrid,
  Sanborn digitising, interiors/standalone/tours, the maintainer QA.

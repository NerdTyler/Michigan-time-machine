# Statewide Michigan Time Machine — scale math + sources (phase 1 design)

Date: 2026-12-28. Lane: scale-math + sources only; no site/index edits.
Rules version: CONTRIBUTING.md 1.3.0 (per AGENTS.md). All web sources
accessed 2026-12-28; URLs cited inline. Counts below are either
**measured** (current manifest / local files / published dataset
counts) or **estimate (method stated)** — never blended.

## Verdict up front

Statewide is feasible as a **streaming** product and absurd as a
bundled zip. The whole state at current detail-region fidelity is
roughly: **~40k aerial chunks / 12.4 GB modern aerial, ~5–6M
buildings, 183 MB DEM at 40 m (2.9 GB at 10 m, land only), and
well under 1 GB of gzipped vector tiles.** A modern-only statewide
zip would be ~16 GB (≈48× the current 330 MB detail zip); with
7 era aerial epochs baked it would be ~90 GB. Era aerial must
stream from Michigan's imagery services (as parity already does),
modern aerial should stream from our own static tiles with a hot
cache, and the offline zip stays detail-regions + a labelled
statewide-streaming requirement. The current equirectangular
region frame **cannot** stretch statewide (up to ~9–10% east–west
scale error in the UP); adopt Argutus Flight's transverse Mercator
frame + floating origin as the statewide truth frame.

## 1. Inputs (verified)

| Input | Value | Source |
|---|---|---|
| Michigan land area | 56,539 sq mi = 146,435 km² (2020 Census vintage); Census 2025 GEOINFO says 56,612.6 sq mi land / 40,100.7 water — use 146,435 km², difference <0.2% | Census via https://en.wikipedia.org/wiki/List_of_U.S._states_and_territories_by_area and https://data.census.gov/table/GEOINFO2025.GEOINFO?g=040XX00US25%2C26%2C27%2C28%2C29%2C30%2C31%2C32%2C33%2C34 |
| Total area incl. Great Lakes water | 96,714 sq mi = 250,487 km² (water 104,052 km²) | same as above |
| Task/mainland bbox | lon −90.42..−82.12, lat 41.70..47.46 → spherical area **420,857 km²**, ~658×639 km. Land is only **34.8%** of this box — bbox math overstates land work ~2.9× | computed; extremes cross-checked below |
| Full legal bbox (incl. Isle Royale) | Michigan Geographic Framework extent lon −90.557..−82.065, lat 41.632..48.284 → **493,961 km²**. The task bbox and Flight's bbox (lat ≤47.3) both **cut Isle Royale; Flight also clips the Keweenaw tip (47.46)** — statewide S1 must decide Isle Royale in/out explicitly, not by bbox accident | https://www.mcgi.state.mi.us/AGOopendata/metadata/framework/framework.WEBMERC.TRN_LN_CGI_FRAMEWORK.html ; local `argutus-flight/tools/state-sources.md` |
| Current detail region | bbox 0.66°×0.53° = 54.28×58.87 km = **3,196 km²**; 203,704 buildings; 868 aerial chunks, 270,644,351 B (**311,802 B/chunk avg**, 2 km/1024 px JPEG); DEM web 1357×1474 @40 m = 4,000,436 B (uint16, 2 B/sample); zip v0.8.4 = 329,881,530 B | measured: `site/data/manifest.json`, `site/download/` |
| Region tile bytes (measured) | 4 km tiles: buildings 74.05 MB / 224 files (363 B/building), roads 20.87 MB / 328 (277 B/segment), water 7.60 MB / 312, trees 2.78 MB / 136. Gzip ratios measured on 20 largest tiles each: buildings 0.13, roads 0.20, water 0.35, trees 0.33. DEM uint16 gzip ≈0.11 (20 MB sample) | measured locally 2026-12-28 |
| Flight prior art | 471 chunks of 32×32 km, 2.4 MB gz total, TM frame lon0 −85.5 / lat0 44 / k0 1, floating origin snapped 16 km; 410/471 chunks contain some land (incl. neighbours — measured from chunk cover grids) | `argutus-flight/DESIGN.md`, `tools/state-sources.md`, chunk files |
| Housing units (cross-check) | 4,694,141 (Census, July 1 2025 estimate) | https://www.census.gov/quickfacts/fact/table/mi,pa,us/PST045224 |

## 2. Tile / chunk counts statewide

"Ideal" = area ÷ tile area (lower bound). "Planning" = estimate
adding coastline/shape fragmentation (Michigan shoreline ≈3,288 mi
= 5,292 km; anchored by the current region, where 868 actual 2 km
aerial chunks vs 799 ideal = **+8.6%** edge overhead, measured).

| Grid | Land-only ideal | Land planning est. | Task-bbox grid | Notes |
|---|---|---|---|---|
| 32 km | 143 | ~180–230 intersecting land | 21×20 = 420 | Flight ships 471 incl. lakes + neighbour land (Tier C). Reuse as S1 base grid. |
| 8 km | 2,288 | ~2,600–2,900 | 83×80 = 6,640 | Good mid-LOD / DEM-tile size candidate. |
| 4 km | 9,152 | ~10,000–10,800 | 165×160 = 26,400 | Current vector tile size; keep for buildings/roads/water. |
| 2 km | 36,609 | ~39,000–40,500 | 330×320 = 105,600 | Current aerial chunk size. Sparse-store land tiles only; 404 = empty/water. |

Storage consequence of sparse land-only storage: bbox-grid storage
would waste ~2.9× on lake/neighbour tiles at every layer. Never
materialise the full bbox grid except the 32 km Flight base (where
lakes + Tier C neighbours are the point).

## 3. DEM storage (uint16, 2 B/sample, raw)

| Posting | Land only (146,435 km²) | Total incl. water (250,487 km²) | Task bbox (420,857 km²) | Full legal bbox (493,961 km²) |
|---|---|---|---|---|
| 40 m | 91.5M samples, **0.18 GB** | 0.31 GB | 0.53 GB | 0.62 GB |
| 10 m | 1.46B samples, **2.93 GB** | 5.01 GB | 8.42 GB | 9.88 GB |

Gzipped at the measured ~0.11 ratio: 40 m land ≈20 MB, 10 m land
≈0.32 GB (estimate; ratio varies with terrain roughness).
Per 4 km tile: 40 m = 20 KB raw, 10 m = 320 KB raw.
**Recommendation:** 40 m statewide base baked + shipped in index
load (matches current `dem_web`), 10 m as streamed detail tiles
(land-only, sparse). 1 m lidar statewide is not a phase-1 option:
100× the 10 m sample count = ~293 GB raw land-only (computed).

## 4. Aerial storage (2 km / 1024 px JPEG @ measured 311,802 B/chunk)

| Coverage | Chunks (ideal) | Modern epoch | ×7 era epochs |
|---|---|---|---|
| Land only | 36,609 | **11.4 GB** (12.4 GB at +8.6% edge overhead, ~39.9k chunks) | **79.9 GB** (87.1 GB with overhead) |
| Total incl. water | 62,622 | 19.5 GB | 136.7 GB |
| Task bbox | 105,214 | 32.8 GB | 229.6 GB |

Per-km² aerial cost: 77,951 B/km². Era epochs in current parity:
1998/2005/06/09/10/12/14 streamed live from Michigan imagery
services — keep it that way; baking 7 epochs (87 GB) onto the
ThinkPad/Elements (storage-constrained, per brief) is the single
worst storage decision available. Modern epoch: bake land-only
tiles once (12.4 GB), serve static, cache hot.

## 5. Buildings / roads / water / places statewide (order of magnitude)

| Layer | Statewide figure | Basis |
|---|---|---|
| Buildings | **4,982,783** published for Michigan in Microsoft US Building Footprints (1.24 GiB unzipped GeoJSON); planning range **5.0–6.0M** after OSM merge + newer Global ML tiles | published count: https://github.com/Microsoft/USBuildingFootprints . Naive density extrapolation from current region (63.7/km² × land) gives 9.3M — **biased high**, region contains Kalamazoo + Battle Creek; do not use. Cross-check: 4.69M housing units vs ~5M footprints is coherent (multi-unit buildings vs garages/barns/sheds roughly offset). |
| Building tile bytes | At measured 363 B/building JSON: 5M = 1.81 GB raw, **~0.24–0.36 GB gzipped** (measured ratio 0.13 urban; rural tiles assumed worse) | computed from measured region tiles |
| Roads | 122,056 public road-miles (FHWA 2024 via secondary) / 120,256 paved route-miles (MDOT); MDOT Roads & Highways layer = 708,231 records (published). OSM/TIGER segment count estimate **0.7–3.5M** (naive region density 23.5 seg/km² → 3.45M, urban-biased; MDOT record count is the floor). Bytes at 277 B/seg: 0.2–0.96 GB raw, ~40–190 MB gz | https://www.michigan.gov/mdot/about/history/road-and-highway-facts ; https://data.michigan.gov/datasets/0f78f5348dea4852bd4ba4f95919e1dd/about ; region measured |
| Water | TIGER areawater inland polygons kept by Flight: **11,779** (measured, simplified 75 m, Great Lakes excluded). OSM water features naive extrapolation 173k — urban/pond-biased, treat as ceiling. Planning: 12k polygons + stream centrelines from OSM/TIGER | Flight `state-sources.md`; region measured |
| Places | Census places ≈692 (533 incorporated + 159 CDP, 2010 profile; counts drift), 1,240 townships, 83 counties. GNIS Michigan ≈21k records (third-party slice, **unverified** — count from the actual GNIS state file at bake time) | https://www2.census.gov/geo/pdfs/reference/guidestloc/26_Michigan.pdf |
| POIs / addresses | Naive region extrapolation: POIs ~605k, addresses ~1.25M — both urban-biased ceilings. Address truth is ~4.7M housing units, but address **points** are county-licence-gated (current manifest already gates Kalamazoo/Calhoun); statewide S4 = TIGER addrfeat ranges (public domain) + county points only where licence is stated | region measured; manifest |
| Trees | Naive scatter extrapolation 6.8M is meaningless statewide (UP forest is billions of real trees). Trees must stay a **density/LOD model** (estimated tier), generated per-tile near camera from landcover, never baked statewide | region measured; honesty tier per CONTRIBUTING |

## 6. Bandwidth per session (estimate, method stated)

Assumptions: aerial chunk 311,802 B; DEM 40 m = 1.25 KB/km² raw
(10 m = 20 KB/km²); vector gzipped ≈5.6 KB/km² urban-biased
(region measured 33.1 KB/km² raw × ~0.17 blended gzip), rural
1–2 KB/km². Travelling streams a strip 2r wide (r = load radius),
so new area per km travelled = 2r km²/km before cache reuse.

| Scenario | Aerial | DEM + vector | Total-ish |
|---|---|---|---|
| Initial load, phone (3×3 aerial chunks = 6×6 km) | 2.81 MB | index/manifest ~30 KB + first vector tiles ~0.1–0.4 MB gz | **~3–3.5 MB** |
| Initial load, Deck (5×5 = 10×10 km) | 7.80 MB | ~0.3–0.8 MB | **~8–9 MB** |
| Initial load, desktop (7×7 = 14×14 km) | 15.28 MB | ~0.5–1.2 MB | **~16 MB** |
| Per km travelled, r=1 km (phone) | 0.156 MB/km | ~14 KB/km | **~0.17 MB/km** |
| Per km travelled, r=2 km (Deck) | 0.312 MB/km | ~27 KB/km (DEM40) / ~102 KB/km (DEM10) | **~0.34 MB/km** |
| Per km travelled, r=4 km (desktop/fly) | 0.624 MB/km | ~55 KB/km | **~0.68 MB/km** |
| 1 h walk (5 km, r=2) | 1.6 MB | — | trivial |
| 1 h drive (60 km, r=2) | 18.7 MB | — | fine on home Wi-Fi, noticeable on metered mobile |
| Cross-state flight/teleport tour (300 km new ground, r=2) | 93.6 MB | — | cache reuse on return leg ≈ free |

Budgets: phone initial ≤5 MB and ≤0.2 MB/km keeps a session under
~25 MB/h even driving; Deck/desktop on LAN/Wi-Fi can afford r=4.
Aerial is >90% of bandwidth in every scenario — LOD aerial
(512 px far ring, 1024 px near) is the biggest lever, worth ~4×
on the far ring (estimate). Era-epoch switching re-streams aerial
for the visible area only (~3–15 MB per switch at above radii) if
streamed from Michigan services; never prefetch other epochs.

## 7. Sources, licences, access routes, rate limits

All accessed 2026-12-28. "Rate limit: not stated" means the
publisher states none found — self-throttle and prefer bulk
download over per-tile scraping regardless.

| Layer | Source + access route | Licence | Rate limit / notes |
|---|---|---|---|
| DEM | USGS 3DEP seamless 1/3 arc-second (~10 m) GeoTIFF tiles via National Map staged products; dynamic ImageServer for bake-time sampling (current pipeline route) https://www.usgs.gov/3d-elevation-program/about-3dep-products-services , https://data.usgs.gov/datacatalog/data/USGS:3a81321b-c153-416f-98b7-cc8e5f0e17c3 | **Public domain** ("All 3DEP products are public domain") | Not stated for staged downloads. Bulk-tile download preferred; ImageServer export size limits apply per request (verify at bake). |
| Aerial modern + era | Michigan imagery services (ArcGIS ImageServer): `Michigan_NAPP_1998`, `Michigan_NAIP_2005/2006/2009/2010/2012/2014/2016/2018/2020/2022` + public mosaic https://imagery.michigan.gov/server/rest/services , e.g. https://imagery.michigan.gov/server/rest/services/Michigan_NAIP_2022/ImageServer (0.6 m px, max image 15000×4100, max download count 20). NAIP also via USDA/GeoPlatform https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP_plus/ImageServer | NAIP/NAPP are USDA/USGS federal imagery, **public domain** (current manifest treats as such); Michigan service itself states no separate licence found — record provenance per epoch, credit USDA-FSA + State of Michigan | Service caps per request (above); no published req/s limit found. Stream era epochs live; bake modern epoch land-only with polite concurrency + cache. 2024 statewide NAIP exists per secondary source — verify on the service list before claiming. |
| Vector base (roads/buildings/POI/water/places) | OSM statewide extract: Geofabrik `michigan-latest.osm.pbf`, **306 MB** (published size, daily) https://download.geofabrik.de/north-america/us/michigan/ . Do **not** Overpass-scrape statewide. | **ODbL 1.0** — attribution "© OpenStreetMap contributors", share-alike for derivative databases https://osmfoundation.org/w/index.php?title=Licence/Licence_and_Legal_FAQ&direction=next&oldid=5393&mobileaction=toggle_view_mobile | Geofabrik: daily extract, no stated limit; download once per bake, keep the PBF as the reproducible input. |
| Buildings fill | Microsoft footprints. **Licence conflict to resolve at bake:** old USBuildingFootprints = ODbL, Michigan 4,982,783 / 1.24 GiB https://github.com/Microsoft/USBuildingFootprints ; current GlobalMLBuildingFootprints (the 2026-02-03 tiles the manifest cites) states **CDLA Permissive 2.0** https://github.com/microsoft/GlobalMLBuildingFootprints . Manifest currently says ODbL — record which release was actually downloaded and licence accordingly; do not assume. | ODbL (old US) / CDLA-Permissive-2.0 (global) | Quadkey CSV.gz tiles via dataset-links.csv; bulk download, no stated limit. |
| Roads / addrfeat / areawater / places | Census TIGER/Line (83 county files per layer; state files for prisecroads/places) via https://www2.census.gov/geo/ (tech doc: https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2026/TGRSHP2026_TechDoc_Ch6.pdf ) | **Not copyrighted / CC0**, acknowledge Census Bureau; addrfeat = potential ranges, not individual addresses https://catalog.data.gov/dataset/tiger-line-shapefile-2024-county-canadian-county-ok-all-lines | Bulk FTP/HTTPS, no stated limit. Positional accuracy caveat is in the licence text — OSM geometry preferred where both exist, TIGER for coverage/names/ranges. |
| Place/feature names | USGS GNIS Domestic Names, state file via National Map staged products, refreshed bi-monthly https://www.usgs.gov/us-board-on-geographic-names/download-gnis-data | **U.S. public domain** | Bulk zip; search UI caps at 2,000 records/query — use the state file. Includes historical features (era value). |
| Far LOD / neighbours / lakes | Natural Earth 10m (lakes, rivers, rail, roads, populated places, urban) — already Flight Tier B/C | **Public domain**, no attribution required (credit anyway) https://en.wikipedia.org/wiki/Natural_Earth (terms: naturalearthdata.com/about/terms-of-use) | Static downloads. |
| State roads / framework | Michigan GIS Open Data / MGF / MDOT Roads & Highways v26 (708,231 records) https://www.michigan.gov/dtmb/services/maps , https://data.michigan.gov/datasets/0f78f5348dea4852bd4ba4f95919e1dd/about | **Custom licence, per-layer** — read each layer's terms before shipping; framework metadata states access constraints none + no-warranty use constraint. Address points: NG911 repository exists but no open bulk download verified — county-by-county licence gate stands. | ArcGIS FeatureServer paging (record caps per service); prefer GDB/shapefile bulk download where offered. Portal migration to data.michigan.gov noted Dec 2026 — pin dataset IDs, not URLs, in pipeline. |
| Weather | NOAA GHCN-Daily: NCEI direct download + AWS Open Data (`noaa-ghcn-pds`, CC0) https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt , https://github.com/awslabs/open-data-registry/blob/main/datasets/noaa-ghcn.yaml . Station list `ghcnd-stations.txt`; filter state=MI at bake (count from file, not memory). Current region uses 6 stations; statewide nearest-station needs the full MI list (order 100s of stations incl. precip-only — count at bake). | **CC0-1.0** via NODD | No key, no stated limit on S3/NCEI bulk. Ship per-station daily series only for stations actually used; do not mirror the global tarball. |

## 8. ThinkPad serving plan

Storage tiers (ThinkPad internal first; Elements is
storage-constrained per brief and Docker-law says internal-only
for service data):

- **Hot (internal SSD, always):** app + indexes (~MBs), DEM 40 m
  statewide (0.18 GB raw / ~20 MB gz), gzipped vector tiles
  (buildings ~0.3 GB + roads/water/places ~0.2 GB est.), places/
  GNIS/weather series (tens of MB), Flight 32 km base (2.4 MB).
  Total hot ≈ **<1 GB**. This alone is a working statewide map
  with landcover ground.
- **Warm (internal if space, else Elements):** modern aerial
  land-only tiles **12.4 GB**, DEM 10 m land tiles 2.93 GB raw
  (~0.32 GB gz). Total warm ≈ 15 GB.
- **Never bulk-store:** era aerial epochs (87 GB — stream from
  Michigan services), bbox-grid anything (2.9× waste), NAIP county
  mosaics/source GeoTIFFs (re-downloadable), GHCN global tarball,
  OSM planet/US PBF (Michigan 306 MB PBF is the keep-copy), MS
  footprints beyond one Michigan copy (1.24 GiB), per-epoch DEM
  (terrain doesn't change by era at this fidelity; label modern
  DEM honestly in era views).

Serving: static files only, no tile server process to babysit.
Immutable versioned paths (`/state/v{n}/aerial/{tx}_{tz}.jpg`)
with `Cache-Control: public, max-age=31536000, immutable`;
index/manifest `no-cache` (or 60 s) so deploys are instant;
precompressed `.gz` (and `.br` if the server supports it) for
vector/DEM with `Content-Encoding`, JPEG as-is; `ETag`/`Range`
from the static server; sparse tiles — missing file = water/empty,
client treats 404 as empty tile (must be designed in, not an
error path). Put the existing tunnel/CDN cache in front for
public traffic so repeat aerial tiles never touch home upload;
home egress math: 1,000 sessions × 20 MB = 20 GB — fine
occasionally, not as a public CDN. Tile manifest with per-tile
hash + counts, same honesty pattern as current manifest.

Zip honesty: statewide modern zip ≈ aerial 12.4 + DEM10 2.9 +
vector gz ~0.5 = **~16 GB**; with 7 era epochs **~90 GB** — both
absurd as a download and unbuildable as a single artifact on
current storage. Offline zip = detail regions (current 330 MB
class) + hot-tier statewide base (<1 GB: DEM40 + vector + places,
landcover ground, **labelled** "statewide base offline; aerial +
era imagery stream when online"). No fake offline claim.

## 9. Frame math — verdict: adopt Flight TM + floating origin

Current region frame: equirectangular about 42.465,−85.46 with
constant m_per_deg_lon = 82,244.91 (exact at origin). True
WGS84 m/deg-lon shrinks with cos(lat); holding it constant
stretches east–west scale and displaces positions statewide:

| Place | Lat | True m/°lon | E–W scale error | Position error vs origin |
|---|---|---|---|---|
| Detroit 42.331,−83.046 | 42.33 | 82,420 | −0.21% | −0.42 km |
| Port Huron 42.97,−82.45 | 42.97 | 81,581 | +0.81% | +2.0 km |
| Marquette 46.547,−87.396 | 46.55 | 76,696 | **+7.23%** | **−10.7 km** |
| Copper Harbor 47.469,−87.888 | 47.47 | 75,388 | **+9.10%** | **−16.7 km** |
| Isle Royale ~48.0,−88.9 | 48.00 | 74,625 | **+10.21%** | **−26.2 km** |

A 7–10% E–W stretch breaks the 1:1 law outright (a 100 m block
renders 107–110 m; aerial drape, building footprints and road
geometry would disagree with each other by metres within a single
tile). North–south is fine (m/°lat error ≤0.1%). **The region
frame stays valid inside detail packs only**, anchored by lat/lon
— which the manifest already states ("never merge two regions'
local coordinates directly").

Flight TM frame (lon0 −85.5, lat0 44, k0 1): scale error computed
≈ +0.03% Marquette, +0.04% Keweenaw, +0.05% Detroit, +0.08% Port
Huron, +0.17% far-west UP (−90.4), +0.09% east edge (−82.12) —
i.e. ≤1.7 m per km worst-case, ~50× better than equirectangular
in the UP, and Flight already self-tests roundtrip <1 mm and
frame-vs-haversine ≤0.4% over long baselines. Michigan GeoRef
(EPSG:3078, manifest's other suggestion) is also defensible, but
Flight TM wins on reuse: one frame across Flight + Time Machine,
chunks already aligned to it.

Float32: ULP (spacing) at world offsets — 16 km: ~1 mm;
100 km: 7.8 mm; 200 km: 15.6 mm; **300–500 km: 31.25 mm**.
Rendering statewide coordinates directly in float32 gives
~3 cm vertex jitter — visible as swimming/shimmer on buildings,
signage and shadows at street level. Floating origin is
**required**, not optional: world state in float64 (JS numbers),
render origin snapped to a 16 km grid near camera (Flight's
proven scheme; max render offset ~11 km → ULP ~1 mm), tile
geometry stored relative to tile origin (4 km tiles → sub-mm).

## 10. Recommended phase-1 shape (for the architecture lane)

S1: Flight 32 km base (reuse, + Isle Royale/Keweenaw-tip bbox
decision) + DEM 40 m statewide + modern aerial 2 km land tiles
streamed (12.4 GB warm store) + teleport anywhere by lat/lon in
TM frame. S2: 4 km vector tiles roads/rail/water/places from
Geofabrik PBF + TIGER + GNIS (~10k tiles, <0.5 GB gz). S3:
buildings 4 km tiles, 5–6M footprints (~0.3 GB gz). S4:
addrfeat ranges, POI, signage, weather stations statewide;
trees as LOD density model. Era aerial streams from Michigan
services at every stage; detail regions keep their local frames
behind lat/lon anchors.

Open items flagged, not resolved here: Isle Royale in/out;
Microsoft licence release pinning (ODbL vs CDLA); Michigan GIS
per-layer licence reads (MDOT R&H custom licence); 2024 NAIP
service verification; GNIS/GHCN Michigan counts from actual
files at bake; home upload bandwidth (unknown — egress math
above is per-session, not a capacity claim).

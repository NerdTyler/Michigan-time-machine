# Statewide data proofs — phase 1 (2026-12-28)

Representative-point proofs for an accurate entire-Michigan base.
Script: `pipeline/statewide_proof.py` (sequential, UA header, cached in
`statewide-proof/cache/`; rerun verified exit 0, only the previously
failed NAIPPlus metadata refetched). Raw output: `results.json`,
first-run log `run.log`. Fresh downloads first run: **1,165,897 B**
(cap 100 MB). Points as ordered; ~2 km local square per point
(EPSG:3857 bbox = 2000/cos(lat) mercator metres, same convention as
`fetch_dem.py` / `fetch_naip.py`).

**Verdict: all four source families work statewide at every test point,
including the UP. Two honest warnings: (1) a 40 m DEM posting draped at
50 m vertex spacing facets up to ~4 m off the DEM surface at midpoints —
statewide drape needs finer DEM posting and/or vertex spacing at or
below the DEM posting, as the detail region already does (10 m DEM,
~42 m segments); (2) USGSNAIPPlus is flaky (HTTP 502 on first metadata
fetch, 200 on rerun; 504s already documented in `fetch_naip.py`) —
USGSImageryOnly is the reliable modern-aerial route, NAIPPlus the
fallback, exactly as the existing pipeline already orders it with
`--fallback-first`.**

## 1. DEM — USGS 3DEP ImageServer exportImage, F32 TIFF, EPSG:3857

50×50 px over ~2 km local = ~40 m local posting. Registration asserted
per tile: TIFF tiepoint within 1 px of requested NW corner, pixel scale
within 1% of requested (all exact to 3 decimals). 66,700 B per tile.

| Point | HTTP | Latency | Valid | Min | Max | Mean (m NAVD88) | Scale merc m/px |
|---|---|---|---|---|---|---|---|
| Marquette 46.543,-87.395 | 200 | 6.4 s | 100% | 182.91 | 258.61 | 206.34 | 58.156 |
| Detroit 42.331,-83.046 | 200 | 1.8 s | 100% | 173.69 | 186.20 | 180.48 | 54.108 |
| Grand Rapids 42.963,-85.668 | 200 | 2.0 s | 100% | 180.20 | 228.40 | 200.15 | 54.660 |
| Traverse City 44.763,-85.620 | 200 | 2.1 s | 100% | 176.20 | 187.82 | 180.89 | 56.336 |
| Port Huron 42.977,-82.427 | 200 | 15.0 s | 100% | 175.37 | 185.58 | 180.24 | 54.673 |
| Delton 42.508,-85.489 | 200 | 15.0 s | 100% | 267.30 | 306.59 | 284.03 | 54.261 |

Service metadata copyright: "USGS National Map 3D Elevation Program
(3DEP). December 22, 2026." Bare-earth multi-resolution DEM.

### Drape proof (vertices 50 m local spacing, 41×41, Y = bilinear DEM + 0.18 m)

Two independent bilinear implementations agree exactly (max deviation
0.0 m < 0.01 m assert) at all 6 points; 0 NaN vertices anywhere
(including shoreline points — 3DEP fills water at lake level).

| Point | Max adjacent slope | Mean slope | Max midpoint facet deviation |
|---|---|---|---|
| Marquette | 32.9% | 3.27% | **3.98 m** |
| Detroit | 13.0% | 1.00% | 2.58 m |
| Grand Rapids | 24.2% | 2.30% | 3.29 m |
| Traverse City | 14.3% | 0.70% | 1.87 m |
| Port Huron | 10.3% | 0.79% | 0.97 m |
| Delton | 22.4% | 3.16% | 1.80 m |

Facet deviation = |bilinear DEM at edge midpoint − linear interpolation
of the two drape vertices|. At 40 m posting / 50 m vertices this is
metres, not centimetres, even in flat Detroit (2.58 m — riverbank /
embankment cells). **Conclusion: 40 m DEM is a valid statewide base for
terrain shape and teleport-anywhere, but the aerial drape will visibly
cut/float on slopes unless vertex spacing ≤ DEM posting and posting is
finer (detail region: 10 m). Budget accordingly: Michigan land
146,435 km² (Census) ⇒ ~91.5M px at 40 m (~183 MB as uint16 dm),
~1.46B px at 10 m (~2.9 GB uint16) before compression/tiling — tiled
streaming, not a bundle, as the checkpoint already states.**

## 2. Aerial

USGSImageryOnly MapServer export, 512×512 JPEG, ~2 km chunk
(3.91 m/px local at this proof size; production chunks are 1024 px =
1.95 m/px, NAIP native ~0.6 m/px per `fetch_naip.py`).

| Point | HTTP | Bytes | Latency |
|---|---|---|---|
| Marquette | 200 | 113,457 | 65.6 s |
| Detroit | 200 | 100,824 | 2.5 s |
| Grand Rapids | 200 | 113,654 | 9.2 s |
| Traverse City | 200 | 94,980 | 2.3 s |
| Port Huron | 200 | 105,459 | 7.3 s |
| Delton | 200 | 83,945 | 14.1 s |

Michigan epoch service `Michigan_NAIP_2014` (imagery.michigan.gov,
same family as site `AERIAL_EPOCHS`), 512×512 JPEG:
Detroit 200 / 53,624 B / 3.4 s; Delton 200 / 58,117 B / 4.2 s.
Service description (fetched): "Image service containing 2014 NAIP
data for the state of Michigan." — vintage documented at service level.

Vintage evidence, not invented: USGSImageryOnly metadata copyright
"USDA, USGS The National Map: Orthoimagery. Data refreshed June,
2024.v1.2" — refresh date only, **per-chunk acquisition date is not in
the metadata** (prior pipeline sampled MI NAIP 2022-08-24 at the Delton
centre chunk via NAIPPlus catalog identify, 2026-12-27; that does not
transfer to other chunks/points). USGSNAIPPlus metadata: copyright
"USGS, USDA, The National Map: Orthoimagery. March 12, 2025", NAIP+HRO,
6 in–1 m resolution; first metadata fetch HTTP 502 (122 B), rerun 200.
Marquette ImageryOnly latency 65.6 s is the outlier to design around
(cache/stream, never block on a chunk).

Scaling estimate (labelled estimate): ~36,600 land-only 2 km chunks
statewide; at the observed ~84–114 KB per 512 px chunk that is roughly
3–4 GB at 512 px, ~4× the pixels at production 1024 px. Streaming
tiles required; offline zip cannot carry statewide aerial.

## 3. Vector counts — Overpass count-only, 2×2 km bbox

One combined query per point, four `out count;` statements, no bulk
download. All 6 points HTTP 200 first try (1.4–4.3 s). Buildings =
way+relation `building`; water = way `waterway` + way/relation
`natural=water`; places = node `place`.

| Point | Buildings | Highway ways | Water | Place nodes | TIGER incorp. places |
|---|---|---|---|---|---|
| Marquette | 2,467 | 835 | 14 | 1 | 1 |
| Detroit | 643 | 4,017 | 12 | 3 | 1 |
| Grand Rapids | 1,358 | 3,047 | 7 | 2 | 1 |
| Traverse City | 2,495 | 1,714 | 28 | 4 | 1 |
| Port Huron | 147 | 1,036 | 7 | 1 | 1 |
| Delton (ordered point) | 0 | 27 | 2 | 0 | 0 |

Caveats, named: the ordered Delton point (42.508,-85.489) is ~7 km
west of Delton village (42.4917,-85.4053 seed in `common.py`) — rural
Barry County, hence 0 buildings/places; it proves rural coverage
thinness, not Delton village. Port Huron point sits on the St. Clair
riverfront, half the bbox is water/Canada. Detroit point is downtown
(road-dense, building-relation-heavy). OSM building coverage is
uneven statewide — exactly why Microsoft fill exists (detail region:
2,922 OSM vs 42,338 Microsoft buildings, REFERENCES.md).

TIGERweb: `Places_CouSub_ConCity_SubMCD` MapServer metadata fetched;
"Incorporated Places" = layer 4 (current vintage group); count-only
envelope query per bbox, all HTTP 200 (1.6–4.6 s), counts in table.
Delton 0 is correct (unincorporated; CDP layer 5 not queried).
GNIS (not queried live): USGS federal names standard, public domain
(USGS Science Data Catalog licence label usa.gov/publicdomain; Michigan
full-model GeoPackage exists) — the statewide place-name source to pair
with TIGER places. Flight prior art (`argutus-flight/tools/state-sources.md`,
read-only): Natural Earth populated places + TIGER 2024 roads/areawater,
all public domain, already proven statewide at base tier.

## 4. Microsoft Global ML Building Footprints — availability, no bulk download

Route proven from the cached index (`raw/ms_dataset_links.csv`,
30,344 rows, 2026-02-03 release URLs, pulled 2026-12-27): z9 quadkeys
covering the Michigan bbox (-90.6..-82.0, 41.6..47.3) = **156**;
**126** have a `UnitedStates` tile in the index; 30 missing quadkeys
are bbox corners over water/Canada/neighbouring states with no US tile
(list in `results.json`). Summed `Size` column for the 126 tiles:
**≈1.12 GB compressed** GeoJSONL (`.csv.gz`) — that is the statewide
footprint download size, and it includes tile spill into WI/IN/OH/
Ontario-edge quadkeys. UploadDate on matched rows: 2026-02-23.

**Michigan building count: unknown — not published.** The index has no
per-tile count column, and the repo README gives only global figures
(1.4B buildings, 30,108 tiles / 225 regions at 2026-11-12 update).
Sample method to get the count without bulk download in this lane:
download 3–5 representative quadkey tiles (UP rural, Detroit metro,
Grand Rapids, Thumb farm, northern LP), count lines, clip centroids to
the Michigan polygon, extrapolate by tile land area — or simply count
exactly during the S3 bake, since 1.12 GB is a feasible one-time pull
for the build machine (not for this proof lane's 100 MB cap).

Hosting moved: README (checked 2026-12-28) says dataset-links.csv
moved 2026-07-24 to bfppub.blob.core.windows.net; the cached index
still points at minedbuildings.z5.web.core.windows.net 2026-02-03
tiles. **Refresh the index URL before the S3 bake; do not assume the
cached tile URLs stay live.**

## Licences per source

| Source | Licence | Evidence |
|---|---|---|
| USGS 3DEP DEM | Public domain (acknowledgement requested) | Service copyright fetched; USGS: "All 3DEP products are public domain", National Map terms free/no restrictions |
| USDA NAIP via USGSImageryOnly / NAIPPlus | Public domain (credit USDA-FSA-APFO requested) | Service copyrights fetched; NAIP placed in public domain, use without permission/fee with credit |
| Michigan_NAIP_2014 (imagery.michigan.gov) | NAIP public domain imagery served by State of Michigan; service-level terms not stated in fetched metadata — **verify state service terms before shipping baked epoch chunks** (live-streaming use already in site) | Description fetched; no copyrightText in metadata |
| OpenStreetMap via Overpass | ODbL 1.0, © OpenStreetMap contributors, attribution + share-alike for derived databases | REFERENCES.md; OSM licence |
| Census TIGER/TIGERweb | Not copyrighted / public domain, acknowledgement to Census Bureau as source; trademarks reserved | TIGER/Line metadata use constraints |
| USGS GNIS | Public domain | USGS Science Data Catalog licence label |
| Natural Earth (Flight prior art) | Public domain | state-sources.md |
| Microsoft Building Footprints | **Conflict to resolve before S3:** current repo README (checked 2026-12-28) says **CDLA Permissive 2.0**; project REFERENCES.md records **ODbL 1.0** for the 2026-02-03 release tiles. Treat licence as release-specific; re-verify against the exact release baked and update REFERENCES.md | github.com/microsoft/GlobalMLBuildingFootprints README License section vs REFERENCES.md |

## Failures named

- USGSNAIPPlus metadata: HTTP 502 first fetch, HTTP 200 on rerun.
  Consistent with documented NAIPPlus 504s (`fetch_naip.py`). No
  NAIPPlus imagery was fetched in this lane (ImageryOnly used).
- No DEM, aerial, Overpass, or TIGERweb failures at any point.
- Michigan statewide building count and per-chunk modern aerial
  acquisition dates: unknown from available metadata (above), not
  estimated by invention.

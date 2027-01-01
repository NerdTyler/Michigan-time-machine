# Statewide Michigan Time Machine, 2026-12-28

the maintainer order 2026-12-28 20:55 ET: "no, make all of michigan
accurate, this is an entire map of the state"

Supersedes region-by-region-only growth: Michigan Time Machine is
an ENTIRE map of Michigan, accurate statewide. Detail regions
(Delton/Kalamazoo/Battle Creek/Hastings, Port Huron flagship) are
depth overlays on a statewide accurate base, not islands.
Contributor regions deepen anywhere; nobody waits for their town
to exist on the map.

Base accuracy statewide, same laws: 1:1, real terrain DEM with
aerial draped/molded to it, real roads/rail/water/places,
buildings true footprint, era slider honest tiers, open/free data,
personal data never shipped, museum-grade, both controls.
Streaming/tiled architecture (state cannot bundle in zip; offline
zip = detail regions + labelled statewide streaming requirement,
no fake offline claim). Argutus Flight statewide work is prior art
read-only (471 chunks, tiers) — reuse lessons, do not fork data
silently; single shared source per layer where feasible.

Sequencing: roofs lane owns index, Hastings next; statewide
architecture/data design in separate files now, integration after
claims clear, staged slices each live-verified:
S1 statewide terrain+aerial drape+teleport anywhere;
S2 statewide roads/rail/water/places vector tiles;
S3 statewide buildings tiled;
S4 addresses/POI/trees/signage/weather statewide services;
detail regions/landmarks/labels deepen continuously.

Phase log:
- 2026-12-28 20:55 ET order received, lane dispatched fenced.

Scale-math + sources lane (2026-12-28, `statewide-scale-sources.md`):
statewide is a streaming product, not a zip. Land 146,435 km2 is
34.8% of the mainland bbox (420,857 km2) — sparse land-only tiles
or 2.9x waste. Modern aerial 2km tiles: ~36.6k ideal / ~39.9k with
edge overhead = 12.4 GB; x7 era epochs = 87 GB, stream era from
Michigan imagery services (1998 NAPP + NAIP 2005-2022), never bake.
DEM uint16 land-only: 40m = 0.18 GB, 10m = 2.93 GB. Buildings
5.0-6.0M planning (MS published Michigan 4,982,783; naive region
density 9.3M is urban-biased, rejected); vector tiles <1 GB gz.
Statewide zip ~16 GB modern / ~90 GB with era aerial = absurd;
offline zip = detail regions + labelled <1 GB statewide base.
Frame verdict: region equirectangular breaks statewide (+7.2%
E-W scale Marquette, +9.1% Keweenaw, +10.2% Isle Royale); adopt
Flight TM (lon0 -85.5, lat0 44) + 16km floating origin (float32
ULP 31mm at 300-500km offsets). Flags: task/Flight bbox cuts Isle
Royale (Flight also Keweenaw tip) — decide explicitly; Microsoft
licence ODbL (old US) vs CDLA Permissive 2.0 (global, manifest
tiles) must be pinned to the actual download; Michigan GIS layers
are custom-licence per layer; Geofabrik Michigan PBF 306 MB.

## Data-proof lane results (2026-12-28, appended by proof lane)

Proofs only; full tables/licences in `statewide-proof/RESULTS.md`,
script `pipeline/statewide_proof.py` (rerunnable, cached), raw
`statewide-proof/results.json`. Fresh downloads 1.17 MB. Six points:
Marquette, Detroit, Grand Rapids, Traverse City, Port Huron, Delton
(ordered point is rural, ~7 km west of Delton village).

- DEM 3DEP F32 EPSG:3857 ~2 km/50px (~40 m posting): 6/6 HTTP 200,
  100% valid, tiepoint/scale registration PASS all points. Drape
  vertices 50 m, Y=bilinear+0.18 assert PASS (0.0 m deviation, 0 NaN).
  WARNING: midpoint facet deviation 0.97–3.98 m at 40 m posting/50 m
  vertices — statewide drape needs finer posting and/or vertex spacing
  ≤ posting (detail region 10 m DEM). Land-only scale: ~91.5M px/183 MB
  uint16 at 40 m, ~1.46B px/2.9 GB at 10 m, tiled streaming required.
- Aerial USGSImageryOnly 512px ~2 km: 6/6 HTTP 200, 84–114 KB,
  2.3–65.6 s (Marquette outlier). Michigan_NAIP_2014 epoch service:
  Detroit + Delton 200, service description confirms 2014 NAIP.
  ImageryOnly vintage = "Data refreshed June, 2024" only; per-chunk
  acquisition dates not in metadata. NAIPPlus metadata 502 then 200
  on rerun (flaky, as documented) — ImageryOnly primary route.
- Overpass count-only 2x2 km, 6/6 HTTP 200: buildings 0 (rural Delton
  point) to 2,495 (Traverse City); highway ways 27–4,017; water 2–28;
  place nodes 0–4. TIGERweb Incorporated Places (layer 4) count query
  6/6 HTTP 200: 1 per city point, 0 Delton (unincorporated, correct).
  GNIS public domain, Michigan full-model exists (not queried live).
- Microsoft footprints: 156 z9 quadkeys cover MI bbox, 126 US tiles in
  cached dataset-links index, summed Size ≈1.12 GB compressed.
  Michigan building count NOT published (no per-tile count) — count at
  S3 bake or sample tiles. Index hosting moved 2026-07-24
  (bfppub.blob.core.windows.net); refresh before bake.
- Licences: 3DEP/NAIP/TIGER/GNIS/Natural Earth public domain; OSM
  ODbL; Michigan epoch service terms not in metadata (verify before
  baking epoch chunks); Microsoft licence conflict — current README
  CDLA Permissive 2.0 vs REFERENCES.md ODbL for 2026-02-03 release,
  resolve per exact release baked.
- 2026-12-28 ~21:02 ET: PHASE 1 COMPLETE. Design:
  STATEWIDE-DESIGN-2026-12-28.md (TM frame + floating origin,
  nested tiles, streaming sources, tiers, S1-S4 gates). Scale:
  statewide-scale-sources.md (aerial 12.4GB land, DEM40 0.18GB,
  buildings ~5.0M, zip absurdity 16/90GB, frame errors to
  +10.21% Isle Royale). Proofs: statewide-proof/RESULTS.md PASS
  2 warnings (drape facet deviation, NAIPPlus flaky). Index
  claims still held: roofs (v0.8.4 packaged, no marker), Hastings
  staged behind it. S1 gated on both claims clearing + bbox
  decision incl. Isle Royale.

# Statewide Michigan Time Machine — architecture design

the maintainer order 2026-12-28 20:55 ET: "no, make all of michigan
accurate, this is an entire map of the state".
Rules: CONTRIBUTING.md v1.3.0. Checkpoint: STATEWIDE-2026-12-28.md.
Status: PHASE 1 DESIGN (no site/index edits; roofs + Hastings lanes
hold index claims ahead of this lane).

## 1. Meaning

One Time Machine, entire Michigan accurate base map. Nobody's town
is off-map. Detail regions (Delton/Kalamazoo/Battle Creek/Hastings,
Port Huron flagship) are depth overlays on the statewide base, not
islands. Port Huron keeps specific love (bespoke depth first);
contributor regions (wiki model, kind 1837 proposals) deepen
anywhere. Base accuracy statewide: 1:1, real DEM terrain with
aerial draped/molded to it, real roads/rail/water/places, buildings
true footprint, era slider honest tiers, both controls,
museum-grade.

## 2. Coordinate frame — decision

Current detail frame is equirectangular about origin
42.465,-85.46, constant 82244.91 m/deg-lon. That is honest inside
the current ~55x59 km rectangle (<0.15%) and dishonest statewide:
true m/deg-lon falls with cos(lat); at lat 47 the constant
overstates east-west distance by ~8%, at lat 41.7 understates by
~1.5%. A statewide 1:1 claim cannot ride that frame.

**Adopt Argutus Flight's statewide frame verbatim** (prior art,
read-only): ellipsoidal transverse Mercator WGS84, lon0=-85.5,
lat0=44.0, k0=1, x east metres, z south metres
(~/workspace/argutus-flight/DESIGN.md, tools/state-sources.md;
roundtrip <1 mm, in-frame distances within ~0.4% of haversine,
Detroit-Grand Rapids +0.25%). Single shared frame contract between
Flight and Time Machine; identical Snyder series both sides,
selftest at 8+ Michigan cities.

Detail regions keep their baked local frames (no rebake, share
links stable). Overlay transform per detail region: local (x,z) ->
lat/lon (region inverse) -> TM (x,z), applied at tile load in
float64 JS numbers, geometry emitted tile-local float32. Affine
shortcut (scale/rotation/translation per region) only if measured
error over the region rectangle stays <0.5 m; otherwise per-vertex
transform. Port Huron extension view likewise transforms from its
frame; flagship build itself untouched, synced never rebaked.

**Floating render origin** (Flight lesson): world state float64;
render origin snapped to a 4 km grid near camera; all geometry
tile-local. Float32 ULP at 400 km offset is ~3 cm and grows with
distance — visible jitter at eye level; tile-local coordinates
keep ULP sub-millimetre. Camera-relative rendering for parity
systems (traffic/drive/ghosts) via the same origin offset.

## 3. Tile scheme

One grid, TM-aligned, nested powers of two:

- **32 km super-tiles**: index/manifest, far LOD terrain+water+
  coastline, place labels. (Flight's 471 chunks prove the grid;
  Time Machine needs finer near tiers, not a different grid.)
- **8 km base tiles**: DEM posting 40 m (201x201 uint16 = ~80 KB
  raw), roads/rail/water vector, places. Stream radius ~12 km
  ground, grows with fly altitude.
- **4 km detail tiles**: buildings/trees/signage/POI (existing
  detail-region scheme, extended statewide in S3/S4).
- **2 km aerial chunks**: imagery streamed from public services
  (see s4), draped on DEM at ~40-50 m vertex spacing, +0.18 m
  skin. Era epochs same geometry, different service.

Tiles addressed `layer/z/x_z` in TM metres, immutable versioned
URLs, long cache headers; manifest carries vintage per layer.
Empty tiles (open lake) are absent from index, not zero-filled.

## 4. Streaming sources (open/free only)

- **DEM**: USGS 3DEP National Map ImageServer exportImage, F32,
  EPSG:3857 requests only (4326 silently expands an axis — caught
  2026-12-27), tiepoint/scale asserted per tile. Bake 8 km tiles
  at 40 m posting statewide once, serve static from ThinkPad;
  10 m posting only inside detail regions. Great Lakes surface
  clamped to lake level (surface model, not bathymetry, labelled).
- **Aerial modern**: USDA NAIP via USGS NAIPPlus / USGSImageryOnly
  (public domain), streamed per 2 km chunk. Prefer direct service
  streaming with ThinkPad cache-through; bulk-storing statewide
  aerial is rejected (math in scale doc).
- **Aerial era epochs**: Michigan imagery services
  Michigan_NAPP_1998, Michigan_NAIP_2005/06/09/10/12/14 (already
  wired in detail region), same chunk geometry statewide.
  Pre-1998: 1992-93 USGS DOQ/NAPP likely $0 behind free ERS
  account = the maintainer step; MSU $30/frame licence unpublished = do
  not ship. Nothing bought, no accounts created by agents.
- **Vector base**: Census TIGER (public domain) roads primary/
  secondary + local (addrfeat carries geometry+ranges), areawater,
  places; Natural Earth (public domain) coastline/Great Lakes/
  neighbouring land Tier C; GNIS place names. OSM (ODbL) statewide
  via Geofabrik Michigan extract for buildings/roads/water/POI
  detail tiers — attribution shipped, share-alike honoured.
- **Buildings**: OSM footprints + Microsoft building footprints
  fill (licence verified in scale doc), deduped as in detail
  region; heights measured where tagged, estimated archetype
  otherwise, labelled.
- **Weather**: NOAA GHCN-Daily stations statewide (documented
  where records exist, estimated fallback labelled, never blended).
- **Addresses/POI/trees/signage**: TIGER ranges statewide
  (interpolation estimated); county address points only where
  licence is explicit; trees canopy-scatter estimated + OSM nodes
  measured, violations audited; signage OSM measured nodes.

Licences, sizes, rate limits: statewide-scale-sources.md.
Sample proofs: statewide-proof/RESULTS.md.

## 5. Storage / serving (ThinkPad reality)

Streaming services first; static baked tiles second; bulk aerial
never. ThinkPad serves versioned static tiles + manifest behind
existing tunnel (home IP never exposed); cache headers immutable
per tile version; service-worker/PWA caches shell + visited tiles.
Offline zip honesty: zip = detail regions complete offline +
statewide base index/coastline/places + labelled streaming
requirement for statewide terrain/aerial/vector. No fake offline
claim; zip size math in scale doc.

## 6. Era model statewide

- Buildings: documented year where recorded (detail regions,
  Port Huron); elsewhere estimated-stock CDF (1830 0% / 1900 8% /
  1940 22% / 1980 70% / 2026 100%) labelled estimated — modern
  buildings never stand in 1830.
- Roads/rail: born-year estimated by class (Flight model) unless
  documented; motorway/trunk hidden pre-1961 as in detail region.
- Aerial: modern layer hidden before its epoch; era epochs
  1998+; before 1998 modelled ground, honestly labelled.
- Places: founding documented where sourced, else estimated
  bracket; labels/tours remain detail-region depth.
- Weather/sun/seasons: real date drives all, tiers labelled.

## 7. Accuracy tiers per layer (never blended)

| Layer | Documented | Estimated (labelled) |
|---|---|---|
| Terrain DEM | 3DEP measured posting | lake surface clamp, far LOD |
| Aerial | NAIP/NAPP photograph, vintage per service | per-chunk date where unsampled |
| Coastline/water | TIGER/Natural Earth geometry | simplification tolerance stated |
| Roads/rail | TIGER/OSM geometry | born-year by class |
| Buildings | footprint geometry; year where recorded | height archetype, CDF era share, roof form |
| Places | GNIS/TIGER name+position | founding year where unsourced |
| Addresses | county points where licensed | TIGER range interpolation |
| Trees | OSM nodes | canopy scatter |
| Weather | GHCN station-days | normals/reanalysis fallback |

## 8. Perf budgets

Initial load: shell + manifest + statewide index + home detail
region only (target <= current ~5 MB gzip excl. aerial).
Streaming: bounded concurrent fetches (<=4), prefetch along
velocity, unload behind; Deck 1280x800 and phone are QA gates,
not afterthoughts. Geometry tile-local float32; era changes via
visibility/uniform, not full rebuilds, where feasible.

## 9. Staged slices + ship gates

- **S1** Statewide terrain + aerial drape molded to DEM
  (~40-50 m drape spacing) + coastline/Great Lakes + teleport/
  search anywhere in Michigan (GNIS/TIGER places) + floating
  origin + TM frame; detail regions unchanged on top.
  Gate: drape registration test, frame roundtrip test, validate,
  wiring, controls/transport/wiki/labels/roofs regression, private
  scan, version/zip/deploy/live-verify, the maintainer QA Detroit/UP/TC.
- **S2** Statewide roads/rail/water/places vector tiles (8 km).
  Gate: counts vs TIGER source, era gating test, same ship gate.
- **S3** Statewide buildings tiled (4 km, OSM+MS dedupe, pitched
  roofs archetype, CDF era). Gate: dedupe audit, tile size/perf
  in Detroit + rural UP, same ship gate.
- **S4** Addresses/POI/trees/signage/weather statewide services.
  Gate: licence per county layer, weather station coverage count,
  same ship gate.
Detail regions/landmarks/labels/tours deepen continuously via
wiki contributor model; Port Huron flagship specific love first
for bespoke work.

## 10. Open decisions for the maintainer

1. Direct service streaming vs ThinkPad cache-through for aerial/
   DEM tiles (bandwidth vs home-uplink load).
2. USGS ERS free account (his step) for 1992-93 epoch.
3. Proposal relay (kind 1837) still gated — separate relay call.
4. S1 start waits roofs + Hastings index claims clear (queue).

## 11. Scale verdict (statewide-scale-sources.md, 2026-12-28)

Statewide is a streaming product, not a zip: modern aerial alone
12.4 GB land-only, 7 era epochs baked 87 GB; DEM 40 m land
0.18 GB, buildings ~5.0M (MS published Michigan 4,982,783) tiles
~0.3 GB gz, vector tens-hundreds MB gz. Land is 34.8% of mainland
bbox — sparse land-only tiles mandatory. Equirect frame error
Marquette +7.23%, Keweenaw +9.10%, Isle Royale +10.21% — TM frame
decision confirmed (<=0.17%). Float32 ULP 31 mm at state offsets —
floating origin required. Microsoft licence: pin to downloaded
release (old ODbL vs current CDLA Permissive 2.0 conflict flagged).
BBOX DECISION OWED: Flight bbox lat<=47.3 cuts Isle Royale and
clips Keweenaw tip; S1 bbox must include Isle Royale explicitly
(entire Michigan means entire) — full legal bbox 493,961 km2.

## 12. Proof verdict (statewide-proof/RESULTS.md, 2026-12-28)

PASS with two warnings, 6 points (Marquette/Detroit/Grand Rapids/
Traverse City/Port Huron/Delton), 1.17 MB downloaded:
- DEM 3DEP 6/6 200, 100% valid, registration tiepoint <1px;
  drape vertex assert PASS. Warning: facet midpoint deviation
  0.97-3.98 m at 40 m posting/50 m vertices — S1 drape spacing
  <= DEM posting, finer posting near detail/coast.
- Aerial USGSImageryOnly 6/6 200 (83-114 KB/512px chunk, one
  65.6 s outlier — never block on a chunk); Michigan_NAIP_2014
  epoch 2/2 200. NAIPPlus metadata 502-then-200: fallback only.
- Overpass count-only 6/6: buildings 643 Detroit downtown to
  2,495 Traverse City per 4 km2; TIGERweb places 6/6.
- Microsoft: 126 US quadkey tiles, ~1.12 GB compressed statewide
  download; Michigan count unpublished in current index (scale
  doc's 4,982,783 is prior-release figure — exact count at S3
  bake, licence pinned per release: CDLA 2.0 vs ODbL conflict).

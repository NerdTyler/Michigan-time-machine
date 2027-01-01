# Water accuracy — design (the maintainer 2026-12-28 21:12 ET)

"make sure the water is accurately represented"
Rules: CONTRIBUTING.md v1.3.0. Checkpoint: WATER-2026-12-28.md.
Audit: pipeline/water_audit.py -> water-proof/results.json.
Estimator proof: pipeline/water_surface.py + test_water_surface.py
ALL OK. Status: PHASE 1 AUDIT+DESIGN; integration queued behind
Hastings -> statewide S1 -> canopy index claims. No site files
touched by this lane.

## 1. The bug, measured

site/index.html buildWater() draws EVERY water record as flat
ShapeGeometry at constant scene y=1.2. Scene y = NAVD88 - 260, so
all water renders at **261.2 m NAVD88** whatever the lake. Lines
(streams/rivers) are filled as polygons of their centreline —
degenerate slivers. parity.js boat/swim pin y=1.0/1.55/2.6, the
same fiction. Water is modern geometry in every era, no wetlands
at all, lake/reservoir/pond subtype discarded at bake
(kind = natural/waterway only).

Audit vs 40 m DEM (3DEP hydro-flattened; interior-median surface
estimate, flatness median-p10 = 0.00-0.10 m on named lakes):
shipped 5,007 records (2,259 polygons, 2,748 lines, 1,491 named,
134.01 km2 polygon area) in bbox [-85.78,42.05,-85.12,42.74].

- Only **77 of 2,259 polygons (3.4%)** render within 0.5 m of
  their true surface; **973 float >2 m** above terrain,
  **1,037 buried >2 m** under it. Error range -41.5..+59.8 m,
  p10 -22.6 m, p90 +32.5 m. (Median -0.17 m is a bimodal
  accident, not accuracy.)
- >=1 ha bodies (825): 28 within 0.5 m, 406 floating, 330 buried.
- Named: Crooked Lake surface ~281.8 m, rendered 20.6 m UNDER
  terrain (invisible/buried); Wall Lake 282.2, -21.0 m;
  Fine Lake 280.0, -18.8 m; Goguac 277.4, -16.2 m; Gull Lake
  267.6, -6.4 m; Austin 260.1, +1.1 m; Gun Lake 226.2, **+35.0 m
  floating**; Morrow Lake 235.9, +25.3 m; Thornapple Lake 241.3,
  +19.9 m; Portage Lake 251.4, +9.8 m.
- Rivers fall tens of metres inside the bbox and render flat:
  Kalamazoo River DEM 200.4-291.4 m along named segments
  (139.4 km), Thornapple 214.5-284.6 (108.2 km), Battle Creek
  249.2-288.9, Gun River 212.7-227.5. Render error at the
  Kalamazoo's low end +60.8 m, at its head -30.2 m.

the maintainer's eye is right: Delton-area lakes are buried, Gun Lake
floats a 35 m slab, rivers are wrong everywhere except where
terrain crosses 261.2 m.

## 2. Completeness vs federal sources (live counts, same bbox)

| Source | Count | Shipped equivalent |
|---|---|---|
| NHD waterbody large-scale | 1,037 (124.04 km2) | 2,259 polys / 134.01 km2 OSM |
| NHD flowline large-scale | 3,068 (3,020.6 km) | 2,748 lines |
| NHD area (riverbank etc) | 36 | 0 distinguished |
| NHD point (springs/dams/gages) | 16 | 0 |
| TIGER areal hydro | 1,727 | — |
| TIGER linear hydro | 3,330 | — |
| **NWI wetlands** | **37,639 polys, 177,896 ac (719.9 km2)** | **0** |

NHD waterbody FTYPE: 390 lake/pond 1,022; 436 reservoir 13;
466 swamp/marsh 2. OSM polygons exceed NHD count/area (farm
ponds, retention) — keep OSM geometry, enrich from NHD, do not
replace wholesale. The glaring hole is wetlands: ~720 km2 of
mapped wetland in the bbox renders as dry ground. Also missing:
springs, dams as features, falls/rapids, stream order/width,
flow direction, GNIS ids (names exist for 1,491 records but are
not searchable as water; search indexes addresses/places/labels).

Licences: USGS NHD/3DEP/GNIS public domain; Census TIGER public
domain; USFWS NWI public (acknowledgement requested); OSM ODbL
(attribution + share-alike as already shipped); Michigan EGLE
hydrography/wetland layers state open data — verify terms at
bake, pin vintage. No paid source needed.

## 3. Fix design — per-body surface, honest tiers

Bake enrichment (pipeline/water_bake.py at integration), every
record gains:
- `elev_m` NAVD88 surface. Polygons one value; lines a
  per-vertex profile. Source priority: NHD ELEVATION field
  (documented, matched by GNIS name + overlap) -> DEM interior
  median (estimated, proven flat to 0.0-0.1 m on named lakes)
  -> shoreline p10 fallback (estimated, small ponds).
  `elev_src` records which; tiers never blended.
- `kind2`: lake/pond/reservoir/river/stream/canal/ditch/drain/
  wetland/marsh from OSM water=* subtag (stop discarding it) +
  NHD FTYPE + NWI WETLAND_TYPE.
- `width_m` lines: by kind (river 28, canal 10, stream 4,
  drain 2.5, ditch 2 — estimated) refined by NHDPlus stream
  order / upstream area where available; named rivers wider by
  measured aerial width at sample reaches (estimated).
- `flow`: downstream direction from NHD flowdir/reachcode;
  OSM digitised direction fallback (estimated).
- `era_from/era_to`: reservoirs/millponds from dam year
  (NID + research, documented/bracketed); drained wetlands
  era extent model (s5); natural lakes null = always present.
- `name` + `gnis_id` searchable; water joins search index.

Renderer: polygons triangulated once at elev_m-260 (+0.05 m
skin vs DEM z-fight at shoreline); lines as ribbons following
smoothed monotonic profile (water_surface.line_profile: median
smooth, never uphill downstream); wetlands as translucent
marsh tint + reed/sedge dressing hooks, surface at DEM
(groundwater, not open water — do not render as lake);
shoreline blend ring (alpha fade / wet-sand tint) where slope
allows; depth tint by class only where bathymetry/known depth
exists (Michigan DNR lake maps, documented per lake) else
uniform estimated tint — never fake bathymetry.
Boat/swim read surfaceAt(x,z) from the same records: boat
floats on elev_m, swim eye at elev_m+0.4, inWater test against
polygon/ribbon. Ice: weather-system hook, s5.
Perf: water is one merged geometry per tile like buildings;
wetland polys simplified (tolerance stated) + far-LOD tint only;
37.6k NWI polys bbox-wide must tile/stream like trees, never
all resident. Deck/phone budget measured at integration.

Great Lakes statewide (S1/S2): surfaces at documented levels,
IGLD85 chart datum Superior 183.2 / Michigan-Huron 176.0 /
St Clair 174.4 / Erie 173.5 m (Ontario 74.2, not Michigan
shoreline), converted IGLD85->NAVD88 with NOAA hydraulic
correction at bake (do not assume equal); era level = monthly
mean series 1918+ documented (CHS/NOAA), pre-1918 estimated
bracket; seasonal +/-0.3-0.5 m. DEM lake clamp uses same
values (statewide design s4 already says clamp; this pins it).

## 4. Era model

- Reservoirs appear at dam year: Morrow Lake 1939 construction /
  1941 NID completion (bracketed 1939-41, conflict preserved;
  normal pool 776.0 ft = 236.5 m documented, DEM estimate
  235.9 m — 0.6 m agreement), drawn down Oct 2019-Jan 2021
  (documented event; era slider year granularity shows normal
  pool, label notes drawdown). 13 NHD reservoirs in bbox get
  NID year lookup at bake; unknown = bracketed by aerial epochs
  (absent 1998 / present 2005 style), never invented exact.
- Millponds: 19th-c. mill dams (Hastings/Thornapple, Battle
  Creek, Kalamazoo) researched per site; pond present
  dam-year..removal-year, stream before/after. Nashville Dam
  removed Sep 2009 (documented) is the type example.
  Thornapple Lake is natural, no dam (DNR) — always present,
  level follows river.
- Wetland loss: Michigan 10.7M ac pre-settlement -> 6.51M ac
  1978 -> 6.47M ac 2005 (EGLE Status & Trends 2014, documented
  anchors); ~50% coastal wetland loss, Detroit River ~90%.
  Era rendering: modern NWI extent documented; pre-drainage
  extent estimated from hydric soils + presettlement vegetation
  (Michigan Natural Features Inventory / GLO), labelled
  estimated, fraction by era interpolated between anchors —
  1830 marsh where 2026 is farm, in the right places, honestly
  tiered. Drain/ditch lines appear with drainage era
  (estimated by county drain history where unsourced).
- Channel change: documented cases only (e.g. Thornapple mouth
  moved ~500 ft 1957, outside bbox — type example); elsewhere
  modern channel labelled modern geometry in era note.
- Ice/season: freeze/ice-out estimated from weather system
  (GHCN freezing degree-days); Gun Lake median freeze Dec 18,
  ice-out Mar 29 (modelled 1980-2015, estimated tier); UP lakes
  weeks earlier. Ice renders as surface material swap + boat
  disabled/swim warning state, never as safety claim.

## 5. Integration slices (after index queue clears)

W1 elevation fix only: elev_m bake + renderer + boat/swim
   surface; audit rerun gate: >=95% polygons within 0.5 m of
   DEM estimate, named lakes within 0.3 m, no line uphill.
W2 completeness: NHD enrichment (reservoir/spring/dam/falls,
   flowdir, GNIS search), stream ribbons+width, subtype bake.
W3 wetlands: NWI tiled layer + marsh rendering + era extent.
W4 era: dam/millpond years, drawdown labels, ice hook,
   Great Lakes levels with statewide S1/S2.
Each: validate/wiring/regression (controls/transport/wiki/
roofs/drape/canopy)/private scan/version/zip/deploy/live-verify.

## 6. Honest cuts

- DEM surface estimate is estimated tier even where flat;
  NHD ELEVATION validation query timed out on the service
  2026-12-28 — field existence verified in schema, values
  validate at bake, not claimed here.
- No bathymetry shipped until per-lake documented source.
- Wetland era extent is a model, not a survey.
- Screenshots not taken (VM renderer blocked, not faked).

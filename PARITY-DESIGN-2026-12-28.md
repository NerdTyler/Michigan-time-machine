# Michigan <- Port Huron feature parity: inventory + design (phase 1)

the maintainer order 2026-12-28 14:11 ET. Systems parity, not bespoke-content
parity: Port Huron flagship keeps specific love; Michigan regions get
the same capabilities, content depth follows attention. No dead
buttons. Rules: CONTRIBUTING v1.2.0. Phase 2 gated: REGION-CONTROLS
owns site/index.html (no completion marker at phase-1 writing);
WIKI-REGIONS phase 2 also needs index. One editor at a time.

Sources read: PH site/ (62 JS modules + 286K index.html, read-only),
MI site/ (index + museum.js), MI manifest counts, UI-PARITY inventory
(17 ported / 11 adapted / 9 omitted). MI data: 203,704 buildings
(year-known 29), 75,216 roads (576 rail), 148,814 trees, 48 landmarks
(31 documented/3 bracketed/14 estimated), 27,228 addresses + 20,168
TIGER ranges, 13,199 POIs, 114 places, 868 aerial chunks, 4km tiles.

## Inventory (38 systems: 13 have / 11 partial / 14 missing)

HAVE: shell/HUD/help/share/update-banner; era slider + estimated CDF;
time-of-day sun/sky; trees toggle (T); modern aerial streaming
era-gated 2015+; search (address/place/POI/landmark/TIGER ranges);
chips + floating labels; museum tours/labels/kiosk/accessibility;
download zip/self-host honesty; keyboard/gamepad/touch both-controls;
DEM terrain + water/roads/buildings tiled; regions card + PH sync;
contribute/rules link.

PARTIAL (system exists, depth/data gap):
| System | PH | Michigan gap |
|---|---|---|
| Address teleport | 89,611 addr, tolerant parser (address-search.js) | 27,228 + ranges; parser tolerance unproven; Kalamazoo/Calhoun licence gate |
| Building lookup by name | building-lookup.js named index | 1,522 named OSM + 3,135 named POIs, no dedicated lookup |
| Era labels/name timelines | era-labels.js curated timelines | landmark tier/year only, no name-by-year |
| Era homes/facades | homes-era + facade-overrides + victorian | 62,024 archetype facades, estimated only |
| Aerial by era | aerial-era.js + 1998/2005/06/10/14 epochs | 2015+ stream only, vintage sampled 2022 |
| Landmarks/heroes | heroes models + placement manifests | 48 landmark records, no hero-model system |
| Churches/schools/public/hospitals | bespoke reference modules | POI points only (164 worship, 227 school) |
| Storefronts/fast-food/bars/restaurants | era storefront dressing + signs | POI points only (223 fast_food, 223 restaurant) |
| Parks/pools/playgrounds | parks.json + pools evidence layer | POI points (219 park, 650 pool, 362 playground) |
| Bridges/structures/utility | bridges/structures/utility.json | roads only; 27 water towers in signage extract |
| Construction states | construction.js build states | CDF stock share only, no per-building state |
| Census people | census-people.js fictional residents | place populations only, no residents |
| Transit | GTFS stops + era hiatus (transit-stops.js) | 250 OSM bus_stop nodes (extracted), no GTFS |
| Standalone client | dl-client in download panel | queued, honestly labelled not built |

MISSING (14): traffic/people+density; drive; boat/swim; moving rail
trains; demolished ghosts; weather/seasons + real daily weather;
soundscape; then/now photo spots; enter-home interiors/basements +
style persistence; landmark building interiors; street signage/lights
rendered; flags/utility poles/yard-life/animals dressing; statues
bespoke; event layers (PH tornado-1953 pattern). NOT APPLICABLE as
content (system may adapt): docked ships/ferry/tunnels/trump-rally/
KOA — flagship content, Michigan gets lake boats/event system only
where documented locally.

## Adaptation design per missing system
Common: lazy 4km-tile loading, instanced meshes, era-gated, both
controls (PH keys: I enter, G/D-pad-down ghosts, T trees stays,
traffic checkbox+density in sliders), kiosk: attract loop may enable
traffic/weather/soundscape-off-by-default, lock hides host panels;
museum labels cite tier. Perf budget: no slice may raise initial
load >2MB gzip excl. aerial; per-slice tile payload measured.

1. Signage/lights/street furniture — DATA READY (phase 1):
   parity-data/signage.json 12,146 OSM nodes (564 signals, 381 stop,
   10,196 crossings, 352 lamps, 250 bus stops, 335 level crossings,
   27 water towers, 41 fountains). Render measured nodes; derived
   blades/speeds/lamps along named roads labelled derived (PH tiers).
   Era gates: signals/lamps modern-era weighted, labelled estimated.
2. Weather/seasons + real daily — stations inventoried: 37 GHCN
   inside bbox, 188 near (parity-data/weather-stations.json);
   anchors USW00094815 Kalamazoo/Battle Creek Intl, USW00014815
   Battle Creek Kellogg, USC00204239 Kalamazoo, USC00206630
   Plainwell Dam, US1MIBR0020 Delton. Phase 2 verifies record spans
   per station, packs daily like PH weather-daily.js; pre-record
   years = estimated fallback labelled, never blended.
3. Soundscape — port procedural WebAudio design (no samples/data);
   era + place-density driven (town vs rural vs lake), off default,
   museum kiosk muted unless host enables.
4. Traffic/people+density — road graph from 75,216 roads (class
   speeds, PH traffic.json pattern), era vehicle/pedestrian sets,
   census-weighted fictional residents from place populations
   (aggregate only, no real persons). Density slider + checkbox.
   Spawn near camera only; Michigan scale forbids global sim.
5. Drive — enter nearest traffic vehicle (PH pattern), road-follow
   assist + free drive, collision-lite vs building tiles; boat/swim
   later slice on lakes (Gull Lake etc.), water polygons exist.
6. Ghosts/demolished — G toggle: unknown-year stock translucent in
   past eras (estimated CDF, labelled estimate not evidence, PH
   ghosts.js law); documented demolished only where sourced
   (Sanborn/landmark research), never invented inventory.
7. Photo spots — 137 LOC candidates captured with rights verbatim
   (parity-data/photo-candidates.json; Kalamazoo 40, Battle Creek
   40, Otsego 40, Portage 16, Delton 1, Plainwell 0 returned);
   ALL 137 rights_status=check (LOC API returned no rights text) —
   per-item rights verification before any image ships; viewpoint
   estimated labelled.
8. Era aerial epochs — USGS/NAIP historic + Michigan SWOOP open
   epochs; aerial fades to modelled ground where no epoch exists
   (PH aerial-era law); pay-once frames = the maintainer decision.
9. Interiors/basements/style — archetype plans by era/type labelled
   estimated, style persistence (some keep old style), I key +
   gamepad A/B; private-home boundary: no address-identifiable
   interior, anonymized variants; landmark interiors documented
   only where sourced, PH-first for bespoke depth.
10. Hero-landmark system — placement manifest + builder registry
    (PH heroes-placement pattern) so Michigan landmarks can gain
    models by attention; system parity now, models follow.
11. Transit — Kalamazoo Metro + Battle Creek Transit GTFS if open
    feeds exist (verify licence); else OSM stops only, labelled.
12. Rail — trains on 576 rail segments, era-gated lines, 335 level
    crossings from signage extract; generic paint, no logos.
13. Dressing — flags (public buildings, era flags), utility poles
    derived along roads (labelled derived), yard-life/animals
    instanced near camera, statues only documented.
14. Standalone client — same packaging pattern as PH dl-client;
    PH region in Michigan build requires live source, labelled.

## Ranked slices (value/effort/risk; each shippable + live-verified)
1 Signage/lights (data ready, visible everywhere, low risk)
2 Weather/seasons real daily (stations ready, museum value)
3 Soundscape (no data dependency, self-contained module)
4 Traffic/people+density + census residents (biggest life gap)
5 Drive (depends on 4)
6 Ghosts (honesty-labelled, small)
7 Photo spots (rights checks gate content, system small)
8 Era aerial epochs (fetch-heavy)
9 Interiors/style (large, archetype system)
10 Hero-landmark system + first Michigan placements
11 Transit GTFS / rail trains
12 Boat/swim, dressing, event layers, standalone client

## Phase 1 data prep (done, new files only, no deploy)
- pipeline/parity_weather_stations.py -> parity-data/weather-stations.json (188 near / 37 in bbox)
- pipeline/parity_photo_candidates.py -> parity-data/photo-candidates.json (137, all rights=check)
- pipeline/parity_signage_extract.py -> parity-data/signage.json (12,146 nodes)
- pipeline/test_parity_prep.py validates outputs + bbox containment.

## Phase 2 queue / gate
Gated on REGION-CONTROLS completion marker + index claim clear vs
WIKI-REGIONS phase 2 (claim/release in checkpoints). Then slices in
ranked order: checkpoint each, validate.py extended, wiring audit,
private scan, package, deploy rsync route, live-verify
version/hash/counts/siblings. A system that cannot honestly work on
Michigan data stays control-absent with blocker named.
the maintainer QA owed per shipped slice (eye-level feel, Deck/phone, kiosk).

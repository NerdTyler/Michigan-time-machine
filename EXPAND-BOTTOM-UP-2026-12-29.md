# Expand bottom-up, 2026-12-29

the maintainer order 2026-12-29 10:59 ET: "expand the map, start from
the bottom and work up"

Statewide accurate Michigan built south-to-north in bands:
southern tier first (Ohio/Indiana border counties), then
mid-Michigan, northern LP, UP last. Each band full layer parity
(terrain/aerial drape, roads/rail/water incl. accurate water
elevations, buildings+roofs, addresses, POIs/places, canopy
trees matching satellite + aging, signage/weather, landmarks/
labels where researched), contiguous with existing detail
region, append-only, ship live per band. Canopy + water
integration folds into band work (existing region upgraded in
first band touching it) rather than separate passes.
Port Huron flagship live-synced, never rebaked. Museum-grade,
tiers labelled, estimate allowed accuracy required.
Band boundaries from county lines stated per slice; counts
before/after; Nashville fringe completed when its band lands.

Phase log:
- 2026-12-29 10:59 ET order, lane dispatched.
- 2026-12-29 ~11:00 ET coordinator claims site/index.html (Hastings
  released). Bands are latitude strips full state width, sparse
  land tiles, TM frame (lon0 -85.5 lat0 44 k0 1) for band data,
  detail region overlay unchanged in its baked frame, PH flagship
  live-synced never rebaked:
  B1 lat 41.69-42.05 (southern border strip: Berrien/Cass/St Joseph/
  Branch/Hillsdale/Lenawee/Monroe + southern Kalamazoo/Calhoun/
  Jackson/Washtenaw/Wayne fringe as geography dictates), lon
  -86.85..-83.00 sparse (Lake Michigan/Erie water tiles labelled).
  B2 lat 42.05-42.74 east/west completion (Van Buren/Allegan west;
  Calhoun east/Jackson/Washtenaw/Wayne/Oakland south/Macomb south),
  Nashville completed. B3 42.74-43.40, B4 43.40-44.10,
  B5 44.10-44.90, B6 44.90-45.90 northern LP, B7 UP west/central,
  B8 UP east + Keweenaw + Isle Royale. Each band ships live before
  next; counts/audits per band in this file.
  Band tile schema: site/data/bands/band<N>/manifest.json +
  {layer}_{tx}_{tz}.json 4km TM tiles, records p=[[lon,lat]...]
  (engine projects TM, floating origin), buildings h/h_src/year/
  name/kind/addr/src/src_id, roads cls/width/name, water kind/line/
  elev_m/elev_src, addresses a/lon/lat, pois/places/signage points,
  dem tiles uint16, canopy TCC grid, weather stations.
  Existing-region canopy+water renderer upgrade folds into B1 ship.
- 2026-12-29 11:00 ET MAINTAINER LIMIT: "do 10 counties for right now
  only". Cap = 10 NEW counties, existing detail counties excluded.
  THE 10: southern tier Berrien, Cass, St Joseph, Branch,
  Hillsdale, Lenawee, Monroe (7) + next row west-to-east
  Van Buren, Jackson, Washtenaw (3). Wayne is county 11: NOT
  started. Full county extents (not just lat strip), bbox approx
  lon -86.85..-83.45 lat 41.69..42.55 sparse, overlap with detail
  region rendered as band overlay tiles. Ship live, then STOP
  expansion, release index claim.
- 2026-12-29 build complete for the capped 10-county band; packaging
  and live deploy are the remaining ship steps in this run. Counts
  before (v0.9.0 detail region): buildings 246,152; roads 89,509;
  water 5,007; addresses 53,553; TIGER ranges 20,168; POIs 14,816;
  places 135; trees 166,046; facades 70,502; landmarks 62; labels
  101; tours 5; aerial chunks 1,120. Band additions are a separate
  county-clipped overlay (not summed as unique statewide records
  where fringes overlap): buildings 686,527 (OSM 170,071, named
  5,485, documented year 502; Microsoft fill 516,456, MS height
  457,968); roads 239,610 (rail 1,399, named 45,834); water 23,285
  (polygons 9,025, lines 14,260, named 6,449); wetlands 107,241 /
  379,553 acres; addresses 28,337; TIGER ranges 93,853; POIs 33,940
  (named 12,426); places 534; signage 25,527; DEM tiles 320;
  canopy tiles 1,134; weather stations 8; landmarks/labels 35/35
  (30 documented / 4 bracketed / 1 estimated).
  Canopy audit ratios modelled/satellite: Benton Harbor 0.981,
  South Haven 0.953, Adrian 0.983, Monroe 0.969, Hillsdale 0.988,
  Jackson 0.964, Ann Arbor 0.990, Ypsilanti 1.012, forest-max
  0.992, farm-low 0.951 — all inside 0.9-1.1. Water: 26,292 tile
  records carry elev_m, 466 lack it; 16,569 line profiles. Detail
  region canopy TCC (280 tiles, mean 29.3%) and per-body water
  elevation upgraded in same ship.
  Honest cuts: band drive/interiors/boat/transit/photo spots/hero
  bespoke depth queued; proposed Southern Tier tour not wired;
  building years documented for 502 band buildings only; address
  points OSM-only plus estimated TIGER interpolation; Microsoft
  licence conflict flagged in manifest/REFERENCES. Wayne/county 11
  not started.
- 2026-12-29 SHIPPED LIVE v1.0.0. Zip 509,116,497 bytes, sha256
  36c0b0677deb29c2bb0bab1f2c6ab2172ebade32dc70e34dc878d9fd7209a313.
  Live verification: version.json 1.0.0; live index sha256
  f55e18ed10a79d1746d95435c8cfae2960203fd1f0409f939663ff9edf541931
  equals local; live band manifest sha256
  108bcd3eb7ab404f9989c9d8114c725c1eed5288f06548c5476413498a8d09e5
  equals local with exact 10 counties and counts above; building
  tile 20_50 served 418 records; DEM tile -10_21 served 80,802
  bytes; zip range request returned 206 bytes 0-1023/509116497;
  /games/ and /PortHuron/ returned 200; /michigan returned 301 to
  the Michigan Time Machine game page. Validate/wiring/bands/
  roofs/drape/controls/transport/wiki/canopy/water/parity-runtime
  tests ALL OK before packaging.
  Index claim RELEASED. Expansion STOPPED at the maintainer's 10-county cap.
  Wayne/county 11 was not started.

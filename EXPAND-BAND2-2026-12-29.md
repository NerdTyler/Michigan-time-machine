# Expand next 10 counties, 2026-12-29

the maintainer order 2026-12-29 12:59 ET: "Do the next 10"

Bottom-up continuation after v1.0.0 southern 10 (Berrien, Cass,
St Joseph, Branch, Hillsdale, Lenawee, Monroe, Van Buren,
Jackson, Washtenaw). Next 10 new counties, contiguous north:
Wayne first (county 11), then next row west-to-east. Candidate
set to verify against existing detail coverage: Wayne, Ottawa,
Kent, Ionia, Eaton, Ingham, Livingston, Oakland, Macomb,
St Clair = 10. Lane confirms exact set from coverage map
(existing detail counties Allegan/Barry/Kalamazoo/Calhoun do
not count; partial fringe counties counted only if completed
as new). St Clair contains Port Huron: flagship live-synced
never rebaked, band overlay must not duplicate/shadow PH depth.
Full parity per band-1 standard, ship live, STOP at 10.

Phase log:
- 2026-12-29 12:59 ET order, lane dispatched.
- 2026-12-29 coordinator claims site/index.html + site/bands.js.
  EXACT 10 (verified vs coverage: detail Allegan/Barry/Kalamazoo/
  Calhoun + band1 ten excluded; Kent/Ionia/Eaton southern fringe
  in detail bbox only, completed as new): Wayne 26163, Ottawa
  26139, Kent 26081, Ionia 26067, Eaton 26045, Ingham 26065,
  Livingston 26093, Oakland 26125, Macomb 26099, St Clair 26147.
  Bbox approx lon -86.25..-82.35 lat 42.10..43.20 sparse.
  County 21 (next row: Muskegon/Newaygo/Montcalm/Gratiot/Clinton/
  Shiawassee/Genesee/Lapeer/Sanilac) NOT started.
  St Clair: PH flagship bbox excluded from band landmark/hero
  depth; band tiles are base overlay, Walk regression required.
- 2026-12-29 SHIPPED LIVE v1.1.0. Exact 10: Wayne, Ottawa, Kent,
  Ionia, Eaton, Ingham, Livingston, Oakland, Macomb, St Clair.
  County 21 NOT started. Bbox widened -86.25,42.05,-82.35,43.32
  (Wayne south + Kent north land; terrain DEM/canopy rerun on
  widened bbox: DEM 332 tiles, canopy 1,229 tiles).
  Counts band2: buildings 2,676,278 (OSM 1,541,242 named 23,244
  year 1,188; MS fill 1,135,036 height 1,003,505); roads 998,064
  rail 5,936; water 58,583 (23,630 poly/34,953 line, elev merged
  64,326 tile records missing 0, profiles 38,741); wetlands
  116,106 / 369,450 acres; addresses 206,888; TIGER ranges
  282,037; POIs 160,308; places 1,041; signage 188,974;
  landmarks/labels 40/40 (35 documented/3 bracketed/2 estimated,
  no PH flagship duplicates); weather 10 GHCN stations
  (Detroit 1948-, Holland 1905-, GR 1963-, Ionia 1896-2013,
  Charlotte 1902-, Lansing 1948-, Howell 1891-2014, Pontiac
  1894-, Mt Clemens 1896-, Port Huron 1933-).
  Canopy audit ratios: Detroit .980, GR .978, Lansing .975,
  Holland .987, Pontiac .971, PH-outskirts .957, forest .993,
  farm .955 — all 0.9-1.1.
  Loader: bands.js generalized band1+band2 merged manifests/DEM/
  canopy/weather/landmarks; search data (addresses/ranges/POIs)
  lazy on first search (band2 search files ~105MB raw avoided at
  load; eager band files 11.6MB raw both bands, weather bulk).
  Detroit tile set buildings 1.26MB roads 2.78MB signage 0.41MB;
  largest buildings tile 7.6MB/24,472 (Warren/Sterling Heights).
  Terrain lane errored on service restart during water step;
  coordinator finished DEM/canopy widened + water enrichment
  (58,473 elevations, missing 0; NHD sample rerun timed out,
  lake samples recovered from prior run log, documented in
  water-elev.json estimator note).
  Tests: validate ALL OK (band2 checks added), wiring 162,
  bands/roofs/drape/parity-runtime/controls/transport/wiki/
  canopy/water ALL OK, private scan clean.
  Zip 750,601,707 B sha256 57a7bc78..., old zips retained.
  Live: version 1.1.0, index sha 621fa77e == local, bands.js
  c97fb7d4 == local, band2 manifest 228041be == local, Detroit
  tile 200 1,257,155 B, zip HEAD 200 length 750,601,707,
  /michigan 301, /games/ 200, /PortHuron/ 200.
  Honest cuts: band drive/interiors/boat/transit/photo/hero
  depth queued; tour proposals not wired; building years 1,188
  documented only; address points OSM-only + TIGER estimated;
  MS licence conflict flagged; landmark coords estimated
  anchors p:null; Street View not viewed.
  Index claim RELEASED. STOP at 10.

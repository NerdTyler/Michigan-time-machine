# Michigan Time Machine — Delton region: sources & licenses

Extent (v0.2.0): lon −85.78..−85.12, lat 42.05..42.58 (Delton /
Prairieville / Banfield / Plainwell + Kalamazoo County + City of
Battle Creek, MI, plus neighbouring-county fringes in the rectangle;
slice-1 extent was lon −85.72..−85.20, lat 42.35..42.58). Origin lon −85.46, lat 42.465; local metres, x east, z south.
Banfield verified 42.4636, −85.2886, Johnstown Twp, Barry Co (post office
1880–1904); OSM hamlet node agrees (42.4636483, −85.2886137).

| Layer | Source | License | Notes |
|---|---|---|---|
| Buildings (primary), roads+rail, water, addresses, POIs, places, trees/woods | OpenStreetMap via Overpass API, pulled 2026-12-27, bbox tiled 2×2, deduped by element id | ODbL 1.0 — © OpenStreetMap contributors; attribution + share-alike for derived databases | Full tags retained in `full_fidelity/osm_full_tags.json` (personal keys stripped); shipped JSON is a curated subset |
| Building gap-fill + heights | Microsoft Global ML Building Footprints, dataset-links.csv tiles quadkey 030222310 + 030222312 (2026-02-03 release), pulled 2026-12-27 | ODbL 1.0 — © Microsoft | Centroid-in-polygon dedupe vs OSM; height/confidence retained in `full_fidelity/ms_buildings.json` |
| DEM 10 m | USGS 3DEP, National Map `3DEPElevation` ImageServer exportImage (F32 TIFF, EPSG:3857), pulled 2026-12-27; service copyright dated 2026-12-22 | Public domain (USGS) | Tiepoint/scale asserted per tile; see registration note in `dem.json` |
| Aerial chunks ~2 km / 1024 px | USDA NAIP programme via USGS `USGSNAIPPlus` ImageServer exportImage (EPSG:3857 JPEG), pulled 2026-12-27 | Public domain (USDA/USGS) | USDA APFO direct hosts unreachable through this VM's egress proxy 2026-12-27; NAIPPlus vintage as served, not pinned to a flight year — pin before era work; slice 1 partial 5/308 chunks (504s, retries capped) — see CHECKPOINT.md |

## Personal data
None shipped. Owner/contact/phone/email/mobile/fax/ref_name keys are stripped
at bake in every layer (counts in manifest `dropped_personal_keys`), including
the full-fidelity sidecars. `full_fidelity/` and `raw/` live outside `site/`
and must never be deployed. `pipeline/validate.py` scans `site/data` for
personal keys as a ship gate.

## Port Huron region
Referenced/synced, not rebaked: `manifest.json → regions.port_huron` snapshots
the Port Huron Time Machine package manifest (bbox, origin, counts, built
date) at build time. Rerun `pipeline/build_manifest.py` to refresh. Statewide
placement truth is each region's lat/lon anchor + bbox (EPSG:3078 Michigan
GeoRef recommended for a statewide frame); per-region local metre frames must
never be merged directly.

## Honest cuts / known gaps
- OSM rural coverage is thin: 2,922 OSM buildings vs 42,338 Microsoft
  footprints in extent; only 631 addresses and 1 building with a year tag.
  Era/year work needs county parcel/year-built data, Sanborn/directories,
  historic aerials — none pulled yet.
- Building heights: Microsoft height where present, else class default
  (`h_src` labels every record). Road widths: tag/lanes where present, else
  class default (`w_src`). Tree scatter in wood polygons is estimated
  (labelled in counts), OSM tree nodes are measured.
- Aerial ~1.95 m/px (NAIP native ~0.6 m/px): refetch at 2048 px/chunk for a
  detail pass. DEM is bare-earth 3DEP dynamic service, ~10 m.
- No interiors, no era layers, no Street View reference pass yet.

## Expanded search 2026-12-27 (the maintainer: "Expand your search i guess?")
- Addresses 631 -> 19,384: Barry County AddressPoints (8,796 in bbox,
  Barry County Open Data licence: non-exclusive limited revocable
  use/reproduce/distribute) + Allegan County address points (10,390,
  county GIS licence by download/use) + OSM, deduped, extent-filtered.
  Kalamazoo County Parcels_2025 situs fields are null/redacted in the
  public layer (0 usable); southern-strip (Richland/Gull Lake) address
  gap remains named. No owner/mailing fields requested or shipped.
  County services discovered via OpenAddresses source registry
  (sources/us/mi/{barry,allegan,kalamazoo}.json).
- Buildings 42,740 -> 46,907: +4,167 Barry County BuildingOutlines
  (2019 aerial deep-learning, county-refined) with no polygon overlap
  vs OSM/Microsoft and area >= 20 m2; height estimated by area,
  h_src=estimated-area.
- Year-built: no free bulk route found. County parcel layers carry no
  year field; Regrid $300/$500/$150 per county, 56-75% coverage,
  derivative use allowed, raw redistribution forbidden — paid decision
  for the maintainer. Sanborn LOC public domain: Plainwell 6 editions/14 sheets,
  Otsego 6/23, Richland 3/3 (1884-1931); Delton/Martin/Hickory Corners/
  Prairieville/Banfield no LOC edition found. Historic aerial free
  backbone USGS EarthExplorer (1937+ frames, NAPP/DOQQ 1992+1998 MI);
  MSU archive $30/image, redistribution licence unstated.
  Full inventory: research-expanded-sources.md.
- No Michigan statewide open address/structure layer: MGF parcels
  internal-only, NG911 restricted, Michigan not in USDOT NAD.

## Realtor / listing exterior reference 2026-12-27
the maintainer order: realtor pages may be used especially for outside images and
tree placement. Aggregate town-level look-notes only (Delton, Plainwell,
Prairieville, Banfield/Johnstown; ~20 deduped listing observations,
current-market/for-sale biased): style, siding/roof material, porch/deck/
outbuilding presence, lot/canopy character. No listing photo, copy,
address, price, agent, owner, interior, or floorplan data shipped or
stored in shipped data. Result is estimated archetype priors only:
6,161 facade assignments + 9,229 yard/street/lake/farm trees
(`pipeline/listing_reference.py`, `research-listing-reference.md`,
rules v1.2.0 in CONTRIBUTING.md section 1.7).

## Audit + known-gaps fix 2026-12-28 (v0.1.4)
- Census TIGER/Line 2026 addrfeat, Kalamazoo County (26077):
  tl_2026_26077_addrfeat.zip, 1,378,908 B, sha256
  72203b6432db0e39ee1b5f71d6ea9f4fe18a21550cff42512fe937b51f888eae,
  CC0 / not copyrighted, acknowledge U.S. Census Bureau. Potential
  address ranges only; 1,230 ranges intersecting the southern strip
  (lat < 42.42) shipped in address_ranges.json, search interpolates
  and labels the position estimated. Kalamazoo County Address_Points
  service (via OpenAddresses us/mi/kalamazoo) states no licence in
  its metadata and disconnected this VM on query — not shipped
  (CONTRIBUTING s5); licence clarification is the gate.
- Landmarks: 20 curated in pipeline/build_landmarks.py from
  research-history.md + named OSM buildings/POIs; tiers documented
  6 / bracketed 3 / estimated 11. Street View was not viewed.
- Era model: unknown-year stock (46,906/46,907) shown by stated
  estimated-stock CDF in manifest era_model; aerial NAIP vintage
  sampled 2022 centre chunk, per-chunk dates unverified, shown
  2015+ and streamed near camera; dem_web.bin is dem.bin x4
  downsampled for browser, full DEM retained.
- Trees: 165 base trees removed for standing in buildings (4),
  water polygons (120), or road width (41); removed records kept
  in raw/trees_removed_2026-12-28.json, never deployed.

## Kalamazoo County + Battle Creek expansion 2026-12-28 (v0.2.0)
the maintainer: "add kalamazoo county" / "i want kalamazoo and battle creek
added". Extent lon -85.78..-85.12, lat 42.05..42.58 (union of slice-1
bbox, Kalamazoo County bbox + 0.01, Battle Creek city bbox + 0.01,
rounded outward; rectangle includes neighbouring-county fringes).
Origin/frame unchanged; existing records append-only, baseline sample
verified unchanged.
- County/city extents: Census TIGERweb REST, TIGER/Line Jan 1 2026
  vintage layers (State_County Counties; Places Incorporated Places),
  queried 2026-12-28, CC0/not copyrighted, acknowledge U.S. Census
  Bureau. Kalamazoo County GEOID 26077 bbox lon -85.766066..-85.293623,
  lat 42.069327..42.421522; Battle Creek city place bbox lon
  -85.298024..-85.131825, lat 42.246071..42.359396. Raw cache
  raw/tiger2026/county_city_extents.json.
- OSM expansion tiles pulled 2026-12-28 via Overpass (ODbL), append-only
  merge (pipeline/expand_osm.py); personal keys dropped at bake
  (phone 1,965 / owner 145 / fax 103 / email 110 / mobile 15 /
  contact:* 12 in new elements).
- Microsoft ML fill from cached quadkey tiles 030222310/030222312
  (ODbL), new-area candidates only (pipeline/expand_ms.py).
- Addresses: OSM + Barry/Allegan county points over new bbox
  (+2,097). Kalamazoo County address points still licence-gated
  (unstated); Calhoun County has no address-point layer in the
  OpenAddresses registry (centerlines only, no licence stated,
  checked 2026-12-28) — neither ships. Census TIGER/Line 2026
  addrfeat ranges for Kalamazoo 26077 + Calhoun 26025 (CC0):
  20,168 ranges intersecting bbox, search interpolation estimated.
- DEM: USGS 3DEP EPSG:3857 export over new bbox, tiepoint/scale
  asserted, 5428x5895 @ ~10 m, 100% valid; dem_web x4 for browser.
- Aerial: +560 chunks (868 total, existing 308 untouched),
  USGSImageryOnly primary / USGSNAIPPlus fallback, both public
  domain USDA NAIP programme; per-chunk src in aerial-index.json,
  acquisition dates not verified per chunk (centre sampled 2022).
- Landmarks: +28 (Kalamazoo/Portage 18, Battle Creek 10) from
  research-kalamazoo-battlecreek.md; Street View was not viewed.
  Cut named in pipeline/build_landmarks.py (no anchor in shipped
  data: Federal Center/Sanitarium, Old Post Office, historic depot,
  Post plant; Sojourner Truth Monument is a point feature).
- Facades/trees: Kalamazoo/Portage/Battle Creek estimated urban
  archetypes by analogy 2026-12-28 (no new listing research; src
  label says so). Facades 62,024; trees total 148,814, violations
  vs buildings/roads/water 0/0/0 both tree files.
- Delivery: vector layers split into 4 km tiles (data/tiles/,
  pipeline/tile_layers.py, records unchanged, --merge reconstructs
  full layers). Initial load near Delton 17.25 MB raw / 4.74 MB
  gzip6 excl. aerial (v0.1.4: 24.21 MB / ~5.31 MB).

## Hastings expansion sources (v0.9.0, 2026-12-28)
- Census TIGERweb Places Jan 1 2026 extents (Hastings GEOID 2637120,
  Middleville 2653760, Nashville 2656680, Woodland 2688420), cached
  raw/tiger2026/hastings_extents.json; bbox north to 42.74 from those
  extents + margin, Nashville western fringe only (centre east of edge).
- Barry County Open Data BuildingOutlines (non-exclusive limited
  revocable use/reproduce/distribute) north-strip append +4,394;
  Barry/Allegan address points as prior licences; Kent/Ionia/Eaton
  TIGER ranges 0 in-bbox fringe slivers (checked, not claimed).
- Hastings landmarks/labels/tour: research-hastings.md, primary
  sources + Michigan markers + NRHP, accessed 2026-12-28; Street View
  not viewed. Barry County Transit demand-response, no bus stops
  (agency FAQ + FTA NTD 2023) - no GTFS layer invented.
- GHCN station USC00203661 HASTINGS added (1893-2026 documented).

## Bottom-up southern counties sources (v1.0.0, 2026-12-29)
the maintainer cap: exactly 10 NEW counties this run — Berrien, Cass,
St Joseph, Branch, Hillsdale, Lenawee, Monroe, Van Buren,
Jackson, Washtenaw. Wayne/Detroit is county 11 and was not
started. Full county extents clipped to Census TIGERweb county
polygons; sparse TM-frame tiles, bbox lon -86.85..-83.30,
lat 41.69..42.55 (east edge includes Monroe Lake Erie shoreline;
records county-clipped).
- OpenStreetMap via Geofabrik Michigan extract, replication
  timestamp 2026-12-28T21:21:02Z, ODbL-1.0, (c) OpenStreetMap
  contributors. Personal keys dropped at bake; shipped manifest
  carries only the dropped-record count.
- Microsoft Global ML Building Footprints 2026-02-03 quadkeys.
  Licence conflict flagged, not blended: fetched repo LICENSE
  says CLDA Permissive 2.0; CONTRIBUTING records ODbL. Download
  metadata followed for this bake; licence file hash in band
  manifest.
- U.S. Census Bureau TIGER 2026 ADDRFEAT address ranges for the
  10 counties (93,853 ranges; potential ranges, interpolation
  estimated) and TIGERweb county polygons for clipping; public
  domain, acknowledge Census Bureau.
- USGS 3DEP DEM, public domain: 320 shipped 8 km TM tiles,
  40 m posting, bilinear resample labelled estimated step.
- USDA Forest Service NLCD Tree Canopy Cover 2021 via
  GeoPlatform, public data: 1,134 canopy tiles, 200 m cells;
  placement estimated, audited modelled/satellite ratios
  0.951-1.012 across 10 samples.
- USFWS National Wetlands Inventory, public with acknowledgement:
  107,241 wetland records, 379,553 acres, 1,068 tiles; open-water
  classes excluded from wetland layer.
- NOAA NCEI GHCN-Daily, public data: 8 documented stations
  (Benton Harbor, South Haven, Three Rivers, Coldwater, Adrian,
  Monroe, Jackson, Ann Arbor); missing/pre-record days absent,
  fallback labelled estimated.
- Landmarks/labels: research-band1-southern-tier.md, 35 landmarks
  (30 documented / 4 bracketed / 1 estimated), 35 labels, gated
  items preserved; Street View was not viewed. Proposed Southern
  Tier tour is not wired into museum tours UI yet.
- Water elevation: DEM-estimated per body/line profile for
  22,825 unique src_ids; 466 tile records lack elev_m and use
  renderer fallback. Detail-region water/canopy upgraded in the
  same ship.

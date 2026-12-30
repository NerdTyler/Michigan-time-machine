# Michigan Time Machine — Delton region data lane CHECKPOINT

Date: 2026-12-27. Status: slice-1 data package baked + validated. **Not deployed.**
Tyler order: second time machine Delton/Prairieville/Banfield/Plainwell MI,
called **Michigan Time Machine**; Port Huron map included in proper location,
kept up to date based on the Port Huron one (referenced/synced, not rebaked).

## Extent / frame
- Bbox lon −85.72..−85.20, lat 42.35..42.58 (~42.8 × 25.5 km, ~1,090 km²).
  Also covers Otsego, Alamo, Martin, Richland, Gull Lake, Hickory Corners,
  Dowling, Battle Creek/Kalamazoo fringes.
- Origin lon −85.46, lat 42.465. Local metres, **x east, z south**,
  equirectangular (111,093 m/°lat, 82,245 m/°lon at origin).
- Anchors (OSM place nodes): Delton village 42.4998,−85.4081;
  Prairieville village 42.5048,−85.4550; **Banfield hamlet 42.46365,−85.28861**
  (matches verified 42.4636,−85.2886, Johnstown Twp, Barry Co, post office
  1880–1904); Plainwell town 42.4426,−85.6418. 33 places total in places.json.

## Counts (site/data, validate.py ALL OK)
| Layer | Count | Notes |
|---|---|---|
| buildings.json | **42,740** | 2,922 OSM primary (181 named, 1 with year) + 39,818 Microsoft fill; MS in bbox 42,338, 2,520 dup of OSM, 36,537 fill heights from MS; median footprint 152 m², median h 3.7 m |
| roads.json | **13,272** | 2,245 named; 41 rail (`cls=railway:*`); width tag/lanes else class default (`w_src`) |
| water.json | **1,375** | 595 polygons + 780 waterway lines; 381 named (Kalamazoo/Gun River, Gull Lake, Lake Doster…) |
| addresses.json | **631** | OSM rural coverage thin — honest gap |
| pois.json | **1,060** | ~410 named; 4 dropped (centroid outside extent, incl. Allegan/Barry State Game Area relations) |
| places.json | **33** | |
| trees.json | **26,784** | 1,442 OSM tree nodes (measured) + 25,342 wood/scrub-polygon scatter (estimated, ~40/60 m grid); 287 wood polygons |
| DEM | **4277×2564 @ ~10 m** | USGS 3DEP, 100% valid, 206.5–327.1 m NAVD88, mean 267.2; Delton 289.4, Prairieville 300.2, Banfield 295.4, Plainwell 221.1 m |
| Aerial | **5 / 308 chunks** | PARTIAL honest cut, see below |

## Engine format (site/data/)
- `manifest.json` {name, bbox, origin, frame, counts, dem, aerial, files,
  format, regions{delton, port_huron}, statewide_frame, sources}
- `buildings.json` [{p:[[x,z]…], h, year, name, kind, addr, src, src_id, area, h_src}]
- `roads.json` [{p, name, cls, width, surface, w_src, src_id}]
- `water.json` [{p, name, kind, line, area, src_id}]
- `addresses.json` [{a, x, z}] · `pois.json` [{n, x, z, kind, addr, src_id}]
- `places.json` [{n, x, z, kind, lat, lon, population, src_id}]
- `trees.json` [[x, z, s]…] s ≈ crown diameter m
- `dem.json` {nx, nz, x0, z0, dx, dz, encode, datum_m, nodata, …} + `dem.bin`
  uint16 LE decimetres above 150 m, row 0 = north edge, +dz south, +dx east
- `aerial-index.json` {chunks:[{cx, cz, file, x, z, w, h}], planned, failed[]}
  exact local rect per ~2 km / 1024 px JPEG in `aerial/`
- `buildings_osm.json` OSM-only subset kept for diffing

## Port Huron region (statewide frame)
`manifest.regions.port_huron`: referenced/synced from
`~/workspace/port-huron-diorama/site/data/manifest.json`, **not rebaked/copied**.
Snapshot at bake: bbox [−82.97, 42.775, −82.3, 43.295], origin lat 43.0
lon −82.45, source built 2026-12-26, 148,666 buildings / 89,611 addresses /
2,256 aerial chunks. Origin offset in Delton frame ≈ x +247,557 m, z −59,429 m
(indicative only at ~250 km). **Statewide truth = lat/lon anchor + bbox per
region; EPSG:3078 Michigan GeoRef recommended; never merge local frames.**
Sync = rerun `pipeline/build_manifest.py` (re-reads PH manifest, refreshes
snapshot; also writes raw/port_huron_ref.json).

## Sources / licenses / personal data
OSM Overpass (ODbL), Microsoft Global ML Building Footprints quadkeys
030222310+030222312, 2026-02-03 release (ODbL), USGS 3DEP DEM (public
domain), USDA NAIP via USGS NAIPPlus (public domain). Detail: REFERENCES.md.
Personal keys stripped at bake everywhere (223 records: phone/fax/email/
mobile/owner/contact:email); full tags retained in `full_fidelity/`
(osm_full_tags.json, ms_buildings.json) **outside site/, never deploy**;
`raw/` caches likewise. validate.py personal-key scan of site/data: clean.

## Registration catches (do not regress)
- ArcGIS exportImage in EPSG:4326 silently expands latitude to square-degree
  pixels (DEM tiepoint lat 42.590 vs 42.58 requested). DEM + aerial exports
  are EPSG:3857 with tiepoint/scale asserted (DEM) / square mercator chunks
  with exact local rects (aerial).
- DEM nz sized for exactly square mercator pixels (dz_local 9.964 vs dx 9.999).

## Aerial honest cut
USGS NAIPPlus 504s under load; retries capped per parent instruction
(2 attempts, concurrency 2 in fetch_naip.py). **5/308 chunks baked**
(north row cz=−7: cx −11,−10,−9,−7,−4; 0.84 MB, real imagery verified).
USDA APFO direct hosts unreachable via VM egress proxy. Fallback verified
single-chunk: `basemap.nationalmap.gov` USGSImageryOnly MapServer export
(200, 345 KB, ~26 s/chunk → 308 chunks ≈ 2+ h serial, parallelise gently).
Resume: rerun `pipeline/fetch_naip.py` (cached chunks skipped), then
build_manifest + validate. Engine terrain is modeled from DEM meanwhile;
aerial is texture, not geometry.

## Pipeline (pipeline/)
common.py · fetch_osm.py (Overpass 2×2 tiles/layer, cached raw/*.json.gz) ·
fetch_ms.py (quadkey tiles, centroid dedupe, merge) · fetch_dem.py ·
fetch_naip.py · build_manifest.py · validate.py · run_all.sh
Sizes: site/data 39 MB (dem.bin 21 MB, buildings 12 MB), raw 109 MB,
full_fidelity 20 MB.

## Next lanes (not done)
1. Finish aerial (fallback route above); pin NAIP flight year before era work.
2. Era data: county parcel/year-built (Barry/Allegan/Kalamazoo), Sanborn
   (Plainwell/Delton), directories, historic aerials — OSM year coverage is 1.
3. Address fill (county E911/address points, open?) — 631 is thin.
4. Engine/site build + Tyler/native QA; museum-grade rules carry over.
5. Deploy only on Tyler order (none given for this lane).

## Slice 1 published 2026-12-27
Michigan Time Machine v0.1.0 live https://argutus.party/games/michigan-time-machine/
(/Michigan hits Social SPA fallback; ingress rule queued, games path routed).
Engine site/index.html: statewide frame, Delton region walk/fly/search/teleport,
era slider 1830-2026, Port Huron region card proper bbox + live version sync
(fetch /PortHuron/version.json; sync_port_huron.py records v1.0.91).
Download zip + self-host README; standalone client queued (options panel present).
Games listing added + deployed; deploy.sh excludes michigan-time-machine/.
Honest cuts: aerial 5/308, addresses 631, year-built ~1, interiors/standalone/
bespoke landmarks/tours queued slices. Scope: entirety of Michigan eventually.

## Contributor instructions + academic standards 2026-12-27
Tyler: "instructions for other people's agents to contribute to the
Michigan map" + "use academic research standards so the museum can
use it". CONTRIBUTING.md (repo root + site/contributing.md, linked
from site panel "Contribute") and AGENTS.md agent brief written:
primary sources, citations, provenance/chain of custody, confidence
tiers never blended, reproducibility, peer review before publish,
research ethics (private homes, personal data, Indigenous sites,
image rights), museum exhibit/accessibility standards, map laws,
bounded-slice workflow, known gaps, licences. Maintainer named as
final approver by role (name stays off public pages per standing
hygiene). Version bumped 0.1.1 in package.py, zip repackaged
(15,516,521 B) including contributing.md.
Coordination note: concurrent expand-search lane was actively
rewriting addresses.json (631 -> 19,806) during packaging, so
validate.py shows 2 failures (manifest count/schema vs new file)
owned by that lane's manifest rebuild; do not deploy whole site
until it lands. Pre-existing leak found: site/data/manifest.json
contains an absolute /home/... source_manifest path — strip on
next manifest rebuild. This lane deploys contributing.md +
index.html only.

## Contributor rules expansion 2026-12-27 (rules v1.1.0)
Tyler: "Expand the rules so agents and humans can use it with room
for expansion later on and anything you think we should add".
CONTRIBUTING.md sections 6-14 added: rules versioning/extension
(patch/minor/major, regional supplements tighten-only), contributor
roles for humans and agents, governance/decision records/appeals/
emergency fixes, data schema/interoperability/export-ready source,
accessibility/safety/public use, corrections/disputes/takedown/
errata, archival/preservation/deprecation, expansion templates
(region/layer/source/label/review), conduct. AGENTS.md brief updated;
site/contributing.md synced. Publish: contributing.md only, so the
concurrent expand-search lane is not shipped half-landed.

## Expanded search 2026-12-27 (Tyler: "Expand your search i guess?")
- Addresses 631 -> 19,384 (Barry AddressPoints 8,796 + Allegan address
  points 10,390 + OSM, deduped/extent-filtered; Kalamazoo situs fields
  null/redacted public layer, southern-strip gap named).
  pipeline/fetch_addresses.py; owner/mailing never requested.
- Buildings 42,740 -> 46,907 (+4,167 Barry County BuildingOutlines
  no-overlap area>=20 m2, height estimated-area).
  pipeline/fetch_barry_buildings.py.
- Aerial 5/308 -> 308/308, zero failures (11 NAIPPlus + 297
  USGSImageryOnly fallback, both public domain; vintage MI NAIP 2022
  sampled centre chunk 2022-08-24, not per-chunk verified).
- Year-built/Sanborn/historic inventory: research-expanded-sources.md.
  Sanborn LOC PD Plainwell 6/14, Otsego 6/23, Richland 3/3; Delton etc
  none found. Year-built no free bulk route; Regrid $300/$500/$150 per
  county 56-75%, derivative OK raw redistribution forbidden (Tyler
  paid decision). No statewide open address layer (MGF internal,
  NG911 restricted, MI not in NAD).
- Manifest absolute-path leak stripped; counts from actual files.
  validate.py ALL OK, private scan clean. v0.1.2 packaged
  111,296,467 B sha256 112c0fa3... and deployed (see below).

## Realtor/listing exterior + tree reference 2026-12-27 (rules v1.2.0)
Tyler: "You can also use realtor pages especially for outside images and
tree placement". Aggregate town-level look-notes only (~20 deduped listing
observations: Delton 7, Plainwell 3, Prairieville 6, Banfield/Johnstown 4;
current-market/for-sale biased; listing/search text + structured fields
read, photo sets NOT visually inspected in this lane — named honestly).
No listing photo/copy/address/price/agent/owner/interior/floorplan data
shipped or stored in shipped data; private-home boundary holds.
Research: research-listing-reference.md. Pipeline:
pipeline/listing_reference.py (deterministic).
- Facades estimated: 6,161 (Plainwell traditional 2,415; Delton ranch
  928; Banfield farmhouse 868; Prairieville lake 412; rural outbuilding
  1,538), wall/roof/trim/porch/deck/road-facing front; renderer draws
  door/windows/porch slab 1880+/deck slab 1960+, pre-1945 colours muted.
- Trees estimated: +9,229 in site/data/trees_listing.json (Plainwell
  3,600; Delton 2,400; Prairieville 1,629; Banfield 1,600) beside 26,784
  existing = 36,013 total. Excluded from buildings/roads/water;
  listing-reference-selftest.py ALL PASS, violations 0.
- Contributor rules updated to v1.2.0 (CONTRIBUTING.md 1.7 + AGENTS.md +
  site/contributing.md): realtor/listing aggregate boundary, tertiary/
  estimated tier, placement priors not copied positions.
- validate.py ALL OK, JS syntax OK, private scan clean. Packaged and
  deployed v0.1.3 (zip 111,593,976 B sha256 e1525d5c...), live verified:
  version.json 0.1.3, live index sha256 == local, live trees_listing
  9,229, manifest counts match, contributing rule live, zip range 206,
  page 200. Tyler QA owed: eye-level Plainwell porch/street trees, Delton
  ranch/deck, Prairieville lake canopy, Banfield farmstead fruit trees;
  Deck/phone perf.

## Audit + known-gaps fix 2026-12-28 (Tyler: "Audit it and fix the known gaps") — v0.1.4 LIVE
Full audit: AUDIT-2026-12-28.md + pipeline/audit.py + raw/audit-2026-12-28.json.
Baseline live==local v0.1.3 verified by hash/counts; shipped scan clean
(personal/home-path/tailnet/LAN/token counts all 0).
Fixed (before -> after):
- Era honesty: 6,951 modern buildings shown in 1830 -> 0; stated
  estimated-stock CDF (1830 0% / 1900 8% / 1940 22% / 1980 70% /
  2026 100%, manifest era_model + UI label); motorway/trunk hidden
  pre-1961, abandoned rail gated 1888-1937; modern roads/water/
  canopy labelled. Year-known still 1/46,907 (Regrid paid = Tyler).
- Aerial: 308 chunks/96.4 MB shipped but never rendered -> streamed
  near camera (load <4.2 km, unload >6 km), era-gated 2015+,
  vintage labelled (2022 sampled centre, per-chunk unverified).
  Initial load 44,359,837 -> 24,205,962 B raw (~15.0 -> 5.31 MB
  gzip6) via dem_web.bin x4 (full dem.bin retained).
- Kalamazoo strip (south of 42.408: 15,206 buildings, 281 address
  points, 2.56% buildings addressed within 60 m vs 85.76% north):
  +1,230 Census TIGER 2026 addrfeat ranges (CC0) with search
  interpolation labelled estimated. County Address_Points service
  exists but states no licence + disconnects this VM: not shipped,
  licence-clarification gate.
- Trees: 165 base trees removed (4 building / 120 water / 41 road),
  kept in raw/trees_removed_2026-12-28.json; trees 26,784 -> 26,619,
  total 36,013 -> 35,848, violations 0/0/0 both files.
- Landmarks: +20 bespoke (documented 6 / bracketed 3 / estimated
  11) original massing/roof forms on matched footprints, searchable
  with tiers. Cut: Eesley Mill, Bridge St Elementary, Kellogg
  Manor (no anchor/match in shipped data), Otsego (next slice).
  Street View not viewed (no live browser in lane).
- Standalone/download honesty: panel/README/CONTRIBUTING now say
  standalone queued, browser+self-host built; real zip link/size/
  sha from version.json; self-host verified from the zip locally
  (index/version/manifest/landmarks/ranges/dem_web/aerial 200).
  package.py two-pass version.json (zip no longer carries stale
  version). Search innerHTML -> textContent; town teleport frame
  constants fixed (~18 m); manifest roads_rail 41 -> 38 actual.
- /Michigan: stale v0.1.0 static dir exists on ThinkPad but
  Cloudflare ingress does not route /Michigan to the static server
  (Social SPA answers); ingress change is the blocker, games path
  canonical. Not touched (sibling risk, outside deploy route).
validate.py ALL OK (extended: landmarks/ranges/dem_web/version/
wiring, site-wide personal scan). Packaged v0.1.4 zip 112,503,089 B
sha256 c7d1d124...; deployed rsync site/ (download excluded) + zip
to ThinkPad games/michigan-time-machine/ (old zips retained).
Live-verified: version.json 0.1.4, live index sha256 ec5fdc69...
== local, live manifest counts (46,907 / 19,384 / 1,230 ranges /
20 landmarks / 35,848 trees / rail 38), live trees 26,619, zip
range 206/112,503,089, siblings games/ + PortHuron + root hashes
unchanged. Tyler QA owed: era slider feel, aerial streaming on
Deck/phone, landmark look, TIGER search in Richland/Gull Lake.
Gated: Regrid year-built paid decision, Kalamazoo licence
clarification, Sanborn digitising, interiors/standalone/tours.

## Kalamazoo County + Battle Creek expansion 2026-12-28 — v0.2.0 LIVE
Tyler: "add kalamazoo county" / "i want kalamazoo and battle creek
added". Full record: KALAMAZOO-2026-12-28.md; landmark research:
research-kalamazoo-battlecreek.md (Street View was not viewed).
Extent lon -85.78..-85.12, lat 42.05..42.58 (Census TIGERweb Jan 1
2026 county/city bboxes + 0.01 margin, union with slice-1; rectangle
incl. neighbouring-county fringes). Origin/frame unchanged;
append-only merge, v0.1.4 baseline sample verified unchanged.
Counts before -> after: buildings 46,907 -> 203,704 (OSM 51,446,
Microsoft fill 148,091, Barry outlines 4,167; year-known 29), roads
13,272 -> 75,216 (rail 576), water 1,375 -> 3,769, addresses 19,384
-> 27,228 (OSM +5,747, Barry/Allegan fringe +2,097) + TIGER ranges
1,230 -> 20,168 (Kalamazoo 14,288 + Calhoun 5,880), POIs 1,060 ->
13,199, places 33 -> 114, trees 35,848 -> 148,814 (base 125,085
after removing 1,083 violations; listing/urban 23,729; violations
0/0/0 both files), facades 6,161 -> 62,024 (Kalamazoo/Portage/
Battle Creek estimated urban archetypes by analogy, labelled),
landmarks 20 -> 48 (documented 31 / bracketed 3 / estimated 14;
new Kalamazoo/Portage 18 + Battle Creek 10), aerial 308 -> 868
chunks (+560 new, existing untouched; USGSImageryOnly 848 /
NAIPPlus 20), DEM 5428x5895 @ ~10 m 100% valid + dem_web x4.
Delivery: vector layers split into 4 km tiles (data/tiles/,
pipeline/tile_layers.py --merge reconstructs full layers), renderer
streams tiles + aerial near camera, terrain sized from DEM extent.
Initial load near Delton 17.25 MB raw / 4.74 MB gzip6 excl. aerial
(v0.1.4 24.21 MB / ~5.31 MB); downtown Kalamazoo tile fetch
32.1 MB raw / 5.06 MB gzip one-time per area.
validate.py ALL OK (tiled format, baseline-unchanged, personal scan
clean); zip 323,187,853 B sha256 7d6e3b4a..., testzip clean,
self-host smoke-tested; deployed rsync site/ (--delete within dir,
download excluded) + zip to ThinkPad games/michigan-time-machine/
(old zips retained). Live-verified: version.json 0.2.0, live index
sha256 f7bf1d47... == local, live manifest/tiles/places/landmarks/
aerial counts match, Kalamazoo/Portage/Battle Creek anchors live,
zip range 206/323,187,853, siblings games/ + PortHuron + root
hashes unchanged.
Gated: Kalamazoo + Calhoun county address points (licence unstated /
no point layer), Regrid year-built paid decision, Sanborn
digitising, interiors/standalone/tours, Tyler native QA (Kalamazoo/
Battle Creek eye-level, tile streaming on Deck/phone, era feel).
Cut landmarks (no anchor): Federal Center/Sanitarium, Old Post
Office, historic depot, Post plant; Sojourner Truth Monument point
feature; Fort Custer dispersed.

## UI parity + museum-grade 2026-12-28 — v0.3.0
Tyler: "make the ui the same as the port huron time machine" +
"michigan time machine will be for museum also". Full record:
UI-PARITY-2026-12-28.md (inventory table ported/adapted/omitted).
PH shell ported verbatim (CSS, hud/where/bar/sliders/dlpanel/
loading/touchui/labels, mobile+Deck media queries, keyboard/
gamepad/touch patterns); Michigan engine preserved (4km tiles,
aerial 2015+, era estimated-stock CDF, search/TIGER estimated,
48 landmarks tiers, regions card + Port Huron sync, download/
contribute). Added real time-of-day, trees/aerial toggles,
compass/near/coords, landmark chips+labels, share view link.
Omitted honestly (no Michigan feature): traffic/people, ghosts,
weather/seasons, soundscape, photo spots, enter/drive/swim.
Museum built: museum.js adapted from PH module, tours.json
(4 tours 20/20/18/10 stops) + labels.json (48) generated from
landmarks verbatim tiers/basis (pipeline/build_museum_data.py),
kiosk ?kiosk=1 attract/idle-reset, &lock=1 host-panel lock,
large text/reduced motion/about-sources launcher, acknowledgment
+ credits. Museum queue: enterable era interiors/basements +
style persistence, hero Blender models, demolished ghosts,
traffic/weather/soundscape/photo-spots, standalone app, Sanborn
digitising. Nothing sent to any museum until Tyler says so.
Proof: JS syntax OK, wiring audit 84 checks ALL OK
(ui-proof/wiring-audit.txt), local serve smoke 200s, validate.py
ALL OK, private scan clean. Screenshots NOT taken: VM chromium
refuses startup without Hatch WebGL domain policy; Tyler eye QA
owed (desktop/Deck/phone look + feel, kiosk attract, tour stops).

## Port Huron in-map + controls fix 2026-12-28 — v0.4.0 LIVE
Tyler: "why does the port huron one open the port huron page instead
of transporting to port huron region of the map. also why are the
controls left and right backwards" + architecture ruling: Michigan
Time Machine is an EXTENSION of Port Huron Time Machine for people
outside Port Huron, Port Huron flagship getting specific love (one
Time Machine; bespoke/hero/interior depth defaults Port Huron first;
Michigan regions broader coverage, same engine/UI/laws). Recorded in
AGENTS.md, CONTRIBUTING.md + site copy, UI HUD/regions/about/download.
Full record: REGION-CONTROLS-2026-12-28.md.
Controls root cause: z-south frame strafe vector was left-hand
(A/D/arrows/joystick-x/gamepad-left-stick inverted) and compass
mirrored; mouse/drag/right-stick look and tour atan2 were already
correct vs Port Huron signs and were not flipped. Fixed strafe to
right-hand (-cos yaw, sin yaw), compass bearing 180-yaw_deg.
ui-proof/controls-test.py ALL OK (pre-fix 3 failures).
Walk now transports in-page to the Port Huron flagship region;
adapter fetches live /PortHuron/data/* on transport only (synced,
never rebaked/bundled; Michigan initial load unchanged): buildings
148,666 (51,437 documented-year gate, 97,229 unknown labelled
estimated share), streets 29,269 born-gated, water 1,461, trees
601,375 tile-streamed, modern aerial 2015+ chunk-streamed, search
89,611 addresses. Way back via Walk toggle/chips/town buttons;
museum tours switch back; share link carries region. Cuts named in
UI: flat extension ground (dem.bin 69.68MB uncompressed; relief in
full flagship build), interiors/traffic/weather/ghosts/heroes/
era-aerial/footways stay in full Port Huron build (secondary link).
Self-host zip: Port Huron needs live connection, not bundled.
Proof: wiring audit 88 checks, region-transport-test ALL OK,
validate.py ALL OK, private scan clean, zip 323,222,383 B sha256
926fd5ab..., deployed rsync, live version 0.4.0 + index hash ==
local + manifest counts + zip range 206 + PH endpoints 200 +
siblings unchanged. Screenshots not taken (renderer blocked).
Tyler QA owed: D/mouse feel, Walk there and back, Deck/phone.

## Wikipedia regions phase 2 2026-12-28 — v0.5.0 LIVE
Improve/Create-a-region UI in Port Huron shell (HUD, search-result
Improve, D-pad right), proposal builder mirroring validator,
kind 1837 append-only signed proposals via signer extension,
signed-event export + GitHub issue working today; relay publish
honestly gated (flat whitelist, no per-kind exemption in
nostr-rs-relay — separate proposal relay/proxy is the route).
Rules v1.3.0 s15, publish-gate region approval. Wiring 142,
validate ALL OK, zip 323,229,328 sha256 069ef138..., live index
hash == local, counts unchanged. Record: WIKI-REGIONS-2026-12-28.md.
Index released to parity lane. Tyler QA: forms + signing + Deck.

## Parity build slices 2026-12-28 — v0.6.0/v0.7.0/v0.8.0 LIVE
Port Huron systems parity in Michigan regions (parity.js): signage
12,146 measured OSM nodes; NOAA GHCN weather 6 stations/72,542
station-days documented + estimated fallback labelled; procedural
soundscape off-default; era traffic/people fictional aggregate +
density; drive E; ghosts G estimated; archetype interiors I
private-home boundary; hero system 48 placements; dressing
flags/poles/animals/storefronts/pools/playgrounds; boat/swim; rail
trains; era aerial epochs 1998-2014 streamed Michigan imagery
services; GTFS transit 1,051 stops/26 routes modern-only; PWA
standalone; photo spots 11 LOC rights-cleared (36/48 checked).
Scoreboard 27 have / 11 partial / 3 missing of 38. Validate ALL OK,
wiring 156, controls+transport ALL OK, runtime test ALL OK, live
hashes == local. Screenshots not taken (renderer blocked).
Record: PARITY-2026-12-28.md. Tyler QA: eye-level/Deck/phone/kiosk,
drive/ghost/interior keys, weather dates, photo fade, PWA install.

## Content gates 2026-12-28 — v0.8.1 LIVE
Photo rights complete: 137/137 LOC candidates checked, 96 cleared /
22 qualified / 19 not cleared; 14 spots shipped (+Kellogg HQ 1987,
Campus Talk, Federal Center lobby). Research files:
research-landmark-interiors-statues-events.md (44 candidates, 36
label-ready, 8 gated), research-pre1998-aerial-pricing.md (1992-93
USGS DOQ/NAPP likely free/public-domain, ERS account Tyler step;
MSU $30/frame licence unpublished; nothing bought). Validate ALL
OK, wiring 156, controls+transport ALL OK, live hash == local,
zip range 206. Record: PARITY-2026-12-28.md.

## Interiors/statues/events labels 2026-12-28 — v0.8.2 LIVE
Tyler approved shipping the 36 ship-ready labels: 9 interiors,
9 statues/monuments, 18 events appended to exhibit labels
(84 total with 48 landmark), documented tier, estimated placement
labelled, eraFrom/eraTo gating, search integration, text only —
no photo/plan/sculpture geometry (rights gated). S-grade sources
opened and checked before publish; conflicts preserved (Chenery
seats, City Hall 1931 vs marker 1933, Fountain controversy both
sides, founding labels carry Potawatomi presence). Gated 8 named
in PARITY-2026-12-28.md. Validate/wiring156/controls/transport/
wiki ALL OK, zip 329,877,676 sha256 1bb6d707..., live hash ==
local. Record: PARITY-2026-12-28.md, pipeline/build_content_labels.py.

## Underground Railroad Memorial label 2026-12-28 — v0.8.3 LIVE
Tyler: "Underground Railroad didnt happen?" Clarified: the gate was
the memorial dedication-date conflict (1993 vs 1994), never the
history. Plaque dated 1993 + installed Oct 1993 (WMU/Clio) wins era
start; 1994 catalogue claims preserved in label text. Labels 85,
gated 7 remain. Validate/wiring156/controls/transport/wiki ALL OK,
live hash == local. Record: PARITY-2026-12-28.md.

## Roofs + aerial drape 2026-12-28 — v0.8.4 LIVE
Tyler QA: "why no roofs on the buildings?" + satellite drape check.
Generic buildings had flat caps only; now pitched gable/hip
estimated-archetype roofs (93,653 gable / 98,418 hip / 11,633 flat
of 203,704 classified; flat retained commercial/industrial/school/
large; near pitched, far flat LOD), Michigan + Port Huron extension
view. Aerial chunks drape 48x48 (~41.7 m) on 40 m DEM +0.18 m,
terrain mesh ~150 m spacing. Tests ui-proof/roofs-test.mjs +
drape-test.mjs ALL OK; validate/wiring 159/controls/transport/wiki
ALL OK; zip 329,881,725 sha256 fac901f7...; live-verified hash ==
local, counts intact, siblings unchanged. Record PARITY-2026-12-28.md.

## v0.9.0 Hastings expansion (2026-12-28, Tyler "expand to hastings")
- Bbox lon -85.78..-85.12, lat 42.05..42.74 (Census extents + margin;
  Hastings/Middleville/Woodland/Wayland in, Nashville western fringe
  only labelled). Frame/origin unchanged, append-only, baseline
  sample unchanged.
- Buildings 203,704 -> 246,152 (OSM +10,383, Microsoft +27,671,
  Barry outlines +4,394); roads 89,509; water 5,007 (Thornapple);
  addresses 53,553; POIs 14,816; places 135; trees 166,046
  violations 0; facades 70,502 estimated; DEM 5428x7684 100% valid;
  aerial 1,120/1,120; signage 13,933; weather 7 stations incl
  Hastings GHCN; transit unchanged (Barry demand-response, no stops).
- Landmarks 62 (doc 40/brack 7/est 15, +14 Hastings), labels 101
  (+16 incl 2 Thornapple bridges), tours 5 (Hastings 10 stops),
  heroes 62. Street View not viewed. Detail HASTINGS-2026-12-28.md.

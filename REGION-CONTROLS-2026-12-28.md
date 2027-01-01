# Michigan Time Machine — Port Huron in-map + controls fix, 2026-12-28

the maintainer report (2026-12-28 14:04 ET): "why does the port huron one
open the port huron page instead of transporting to port huron
region of the map. also why are the controls left and right backwards"

## Diagnosis (parent, from source)
1. Port Huron: regions card Walk is a plain link href="/PortHuron/"
   (site/index.html:177); Port Huron data was never in the Michigan
   map — registry card + live version sync only. the maintainer's original
   order was Port Huron included in proper place, kept up to date
   from the Port Huron source. Fix = in-map region transport.
2. Controls: z-south frame sign error. At yaw=0 camera faces +z
   (south); D strafe adds +x (east) which is LEFT when facing
   south. Mouse/drag/gamepad look: yaw decreases on right input,
   turning left. All left/right inputs inverted; compass suspect.

## Scope / bounds
- Controls: fix every left/right input (A/D, arrows, joystick,
  gamepad sticks, mouse pointer-lock, drag look, tour facing,
  compass) with a written math test: facing N/E/S/W, D = right,
  look-right turns right. Compare Port Huron bindings; canonical
  keys unchanged.
- Port Huron region IN the Michigan map: Walk transports within
  the same page (region switch), no navigation to /PortHuron/.
  Data read live from the Port Huron source same-origin
  (/PortHuron/data/...) at transport time = synced, never rebaked,
  updates automatic. Adapter into Michigan renderer (buildings/
  streets/water/trees/DEM/aerial/search as feasible, lazy-loaded,
  Michigan tiles unloaded/parked, way back to Michigan towns,
  share link carries region). Era slider works in-region with
  Port Huron's own year data. Honest cuts named (features of the
  full Port Huron build not in the Michigan renderer stay in the
  full build; a secondary "open full Port Huron build" link may
  remain, clearly labelled, but Walk = transport).
- Self-host zip: Port Huron region needs the live source; label
  honestly in UI/README, never fake offline Port Huron.
- Destination delton-time-machine only; Port Huron read-only;
  output cap 500MB (do NOT bundle PH data into zip); old zips kept.
- Ship v0.4.0, validate ALL OK, private scan clean, deploy proven
  route, live-verify version/hash/counts/siblings + region data
  endpoints reachable live.

## Phase log
- 2026-12-28 14:04 ET: report received, diagnosis above, lane out.

## Architecture ruling (the maintainer, 2026-12-28 14:08 ET)
"i want the michigan timemachine to be an extension of the port
huron one. just meant for people outside of port huron with port
huron getting specific love"
Standing law: Michigan Time Machine is an EXTENSION of Port Huron
Time Machine — one Time Machine, Port Huron flagship/home region
getting specific love (bespoke depth, hero models, interiors, era
detail concentrate there first); Michigan regions are the extension
for people outside Port Huron (broader coverage, same engine/UI/
laws, detail follows attention). UI copy says this plainly; in-map
Port Huron transport is this model (one map, regions, flagship
depth in Port Huron, full-build link = flagship's deepest build).
Future slices: new bespoke/hero/interior work defaults to Port
Huron first; Michigan regions get coverage + landmarks + museum
surfaces, hero depth by attention.

## Phase log (continued)
- 2026-12-28 ~14:10 ET: controls math audited vs Port Huron source.
  Michigan yaw: camera.rotation.y=yaw+PI, facing F=(sin yaw, cos yaw)
  in x-east/z-south frame; bearing = 180deg - yaw. Strafe vector was
  (cos yaw,-sin yaw) = LEFT hand (inverted A/D, arrows, joystick x,
  gamepad left-stick x). Compass used yaw directly (mirrored, N shown
  facing south). Mouse/drag/right-stick look yaw-= on right input is
  CORRECT (bearing increases, same sign as Port Huron player.yaw-=)
  and tour facing atan2(dx,dz) is correct — not flipped. Fix =
  strafe sign + compass bearing formula, proven by math test.
- PH data inspected (read-only): buildings.json 19.4MB raw/~6.35MB
  gzip [h,kindIdx,year,side,flatPoly,stories,door] 148,666
  (51,437 year-known, 97,229 unknown); streets.json 14.9MB/~2.77MB
  segments 29,269 with born/timeline; water.json 1,461 polys;
  index.json addr 89,611/named 1,631/streets 4,256; trees-index
  389 tiles 2km, tile files absolute coords [x,z,crown,species,h];
  aerial 2,256 chunks 1km cx_cz.jpg; dem.bin 69.68MB and live edge
  serves it UNCOMPRESSED (Accept-Ranges yes) — adapter terrain =
  flat diorama ground + aerial, relief is a named cut (full build
  has DEM). Adapter fetches live /PortHuron/data/* on transport
  only; nothing bundled into Michigan zip.

## Completion 2026-12-28 ~14:21 ET — v0.4.0 LIVE
Controls: strafe sign + compass bearing fixed; look signs proven
already correct vs Port Huron (not flipped). ui-proof/controls-test.py
ALL OK (N/E/S/W forward/right/compass/look-right/tour-facing + shipped
sign checks; failed 3 checks pre-fix, passes post-fix).
Region transport: Walk switches in-page to Port Huron flagship region;
adapter fetches live /PortHuron/data/{manifest,buildings,streets,
water,index,trees-index}.json on transport only (~38.9MB raw /
~10.4MB gzip JSON; Michigan initial load unchanged), aerial 1km
chunks + tree 2km tiles streamed near camera. Layers in: buildings
148,666 (51,437 documented year gate; 97,229 unknown by labelled
estimated-stock share), street segments 29,269 (born gate), water
1,461 polys, trees 601,375 via tiles, modern aerial 2015+, search
89,611 addresses + 1,631 named + 4,256 streets. Near spawn: 28,327
buildings in vector buckets, era shown 1830:8 / 1900:1,509 /
1950:11,714 / 2026:28,327 (region-transport-test.py ALL OK).
Way back: phwalk toggles to Michigan towns, chips + data-town buttons
switch back, museum tours switch back (Michigan-region), share link
region=mi|ph + x/z/year/yaw roundtrips.
Honest cuts in UI + here: flat diorama ground in extension view
(dem.bin 69.68MB served uncompressed; relief in full flagship build),
footways/driveways/lots, interiors/traffic/weather/ghosts/heroes/
era-aerial epochs stay in full Port Huron build (secondary link
labelled flagship's deepest build). Self-host zip: Port Huron needs
live connection, not bundled, Michigan regions offline — UI/README.
Identity: extension/flagship copy in HUD, regions card, about,
download modal, AGENTS.md, CONTRIBUTING.md + site copy, zip README.
Ship: JS syntax OK, wiring audit 88 checks ALL OK
(ui-proof/wiring-audit.py -> .txt), validate.py ALL OK, private scan
clean, local serve smoke 200s (Michigan + PH endpoints same-origin
layout), zip 323,222,383 B sha256 926fd5ab... testzip clean, no PH
data bundled (only port-huron-sync.json registry). Deployed rsync
site/ (--delete, download excluded) + zip to ThinkPad
games/michigan-time-machine/ (old zips retained). Live-verified:
version.json 0.4.0, live index sha256 1439080e... == local, manifest
0.4.0 counts 203,704/868/48, zip range 206, PH data endpoints 200
(aerial range 206), siblings games/PortHuron/root hashes unchanged
from pre-deploy baseline. Screenshots NOT taken (renderer blocked,
same as v0.3.0); the maintainer QA owed: D key + mouse look feel, Walk to
Port Huron and back, Deck/phone.

# Delton Time Machine — expanded source inventory (research lane)

Extent: lon −85.72..−85.20, lat 42.35..42.58 — Delton / Prairieville /
Banfield / Plainwell / Otsego / Martin / Richland / Hickory Corners MI
(Barry, Allegan, Kalamazoo counties; Battle Creek/Kalamazoo fringes).
Researched 2026-12-27, open web only. **No paid/gated downloads were made,
no site/data files were edited.** This is an inventory: counts, years,
license, cost, access route. Where a count could not be verified without
an account/checkout, that is stated instead of guessed.

Existing state this expands (from `REFERENCES.md`): OSM + Microsoft
footprints + USGS 3DEP + USDA NAIP are in; era/year work is blocked on
exactly the sources below — only 631 OSM addresses and 1 building with a
year tag in extent. A separate lane already added county address points
(`pipeline/fetch_addresses.py`: Barry AddressPoints, Allegan
addresses_20240708, Kalamazoo Parcels_2025 situs centroids) — §4 covers
the statewide picture around that, not a duplicate of it.

## Verdict up front (ranked)

1. **Sanborn at LOC is free, public domain, and real for the two cities
   + Richland** — Plainwell 6 editions/14 sheets, Otsego 6/23, Richland
   3/3, all 1884–1931. Delton, Martin, Hickory Corners, Prairieville,
   Banfield, Dowling, Alamo: **no LOC Sanborn edition found** (see §1
   caveat). Era-gating for the small towns will not come from Sanborn.
2. **Historic aerials: USGS EarthExplorer is the free backbone**
   (single frames 1937+, NHAP 1980s, NAPP 1987–2007, DOQQ 1987–2006;
   Michigan DOQs from statewide NAPP flights initiated 1992 and 1998).
   MSU RS&GIS archive (1930s–early 2000s) is the paid gap-filler at
   **$30/image**, license for paid use not stated on its page — ask
   before shipping anything derived.
3. **Year-built at scale = Regrid or county bulk export; there is no
   free bulk route.** Regrid: $300 Standard / $500 Premium / $150
   CSV-only per county (verified on Allegan + Kalamazoo store pages),
   year-built coverage 65% Barry / 56% Allegan / 75% Kalamazoo of
   parcels. License allows derivative works, forbids raw redistribution
   — a baked era layer is the intended use, shipping the parcel file is
   not. BS&A Online explicitly bans scraping; do not bulk-harvest it.
4. **No Michigan statewide open address/structure-point layer exists.**
   State tax parcels are internal-only; NG911 structure points sit in a
   restricted repository; Michigan does not contribute to the National
   Address Database because its address data is not public domain.
   County services (already in pipeline) are the route.

---

## 1. Sanborn fire insurance maps — Library of Congress

License/access for everything in this section: LOC states "The content
of the Library of Congress online Sanborn Maps Collection is in the
public domain and is free to use and reuse"; sheets published before
1931 are public domain, later sheets are not scanned/online until
copyright expires. All public-domain Sanborn maps have been digitized
except some 1923–1930 sheets. Cost: **$0**, high-res TIFF/JPEG + IIIF
manifest per item. Access: LOC Sanborn collection + advanced search
(state/county/city dropdowns; each record gives edition date, sheet
count, secondary place names), or the loc.gov JSON API (`?fo=json` on
collection/item URLs) for programmatic enumeration — verify item IDs
against the API before baking, the counts below come from LOC records
as indexed by Once on This Block / LDS Genealogy and one LOC item page
opened directly.
- https://www.loc.gov/collections/sanborn-maps
- https://guides.loc.gov/fire-insurance-maps/sanborn-searching
- https://ask.loc.gov/map-geography/faq/305468

### In-bbox towns with LOC editions

| Town (county) | Editions | Sheets/pages | Years | Detail |
|---|---|---|---|---|
| Plainwell (Allegan) | 6 | 14 | 1884–1918 | Nov 1884 (1), Nov 1892 (2), Dec 1899 (2), Jun 1904 (2), Oct 1911 (3), Jul 1918 (4). 1918 item verified on LOC: https://www.loc.gov/item/sanborn04155_006/ (4 sheets, public domain). Index: https://onceonthisblock.com/maps/mi/plainwell |
| Otsego (Allegan) | 6 | 23 | 1884–1918 | Nov 1884 (1), Aug 1892 (2), Dec 1899 (2), Jun 1906 (4), Oct 1911 (7), Jul 1918 (7). Index: https://onceonthisblock.com/maps/mi/otsego |
| Richland (Kalamazoo) | 3 | 3 | 1895–1931 | Feb 1895, Jul 1918, Dec 1931 — 1 sheet each (3 scanned pages total). Note Dec 1931 sits right at the pre-1931 public-domain line; confirm rights on that item page before shipping. Index: https://onceonthisblock.com/maps/mi/richland |
| Augusta (Kalamazoo) — south fringe, ~42.34, just below bbox | 4 | 4 | 1884–1932 | Nov 1884, Nov 1892, Jun 1899, Jan 1932 — 1 sheet each. Same post-1930 rights check for 1932. Index: https://onceonthisblock.com/maps/mi/augusta |

### In-bbox towns with NO LOC Sanborn edition found

Delton, Martin, Hickory Corners, Prairieville, Banfield, Dowling,
Alamo, Cressey, Yorkville/Gull Lake: targeted searches returned no LOC
Sanborn record, no Once on This Block page, and no LDS Genealogy map
record for any of them (contrast Plainwell/Otsego/Richland, which
surface immediately). **This is "not found," not proof of absence** —
small places sometimes appear as secondary locations on a larger
town's sheets, and the LOC advanced-search checklist (which includes
non-digitized bound/microfilm holdings) is the authoritative check.
Next step before declaring absence: run each name through the LOC
Sanborn advanced search + check secondary-place fields on the
Plainwell/Otsego/Richland records. Expectation: Sanborn mapped
incorporated/industrial towns; unincorporated Delton (post office
1877) and village Martin may genuinely never have been surveyed.
- Fallback for post-1918 / non-digitized editions: ProQuest Sanborn
  collection (1867–1970, black-and-white, more comprehensive than LOC
  digitized) via university library subscription only (U-M, EMU, MSU
  FIMO) — gated, reference-only, do not ship scans from it.
  https://guides.lib.umich.edu/c.php?g=283053&p=1885902
- U-M Hatcher microfilm: all Michigan Sanborn in LOC Geography & Map
  Division, 1883–1970 (40 reels) + Sanborn archive set late-1800s–1992
  (24 reels) — in-person reference route for editions LOC hasn't put
  online. https://guides.lib.umich.edu/c.php?g=283053&p=1885901

Use in-world: georeference Plainwell/Otsego/Richland sheets as era
evidence (footprint, material, use, house numbers at 50 ft/inch);
label everything outside sheet coverage as estimate. Sanborn gives
*existence-by-year* brackets, not exact build years.

## 2. Historic aerial photography

### 2a. USGS EarthExplorer — free backbone

Access: https://earthexplorer.usgs.gov (search/preview open; free EROS
account to download). License: federal imagery, public domain in
practice (DOQ dataset license: USA.gov public domain label; cite USGS).
Counts *for this bbox* cannot be stated without running the
EarthExplorer query — frame counts below are collection sizes, and
the bbox query is the first implementation step.

| Collection | Years | What it is | Cost |
|---|---|---|---|
| Aerial Photo Single Frames | 1937–present (USGS frames 1937–2014) | 6.4M+ frames, federal agencies, scales 1:3,000–1:125,000, B/W/color/CIR. Medium-res 400 dpi and existing high-res 1,000 dpi TIFFs download free. On-demand film scan where film still at EROS: **$30/frame + $5/order** (secondary sources, Dec 2026; verify at order). Film transferred to NARA is no longer orderable from USGS. Not georeferenced — registration is on us. | $0 / $30+5 |
| NHAP (National High Altitude Photography) | 1980–1989 | 40,000 ft, 1:80,000 B/W + 1:58,000 CIR. Early-80s snapshot; houses small. | $0 |
| NAPP (National Aerial Photography Program) | 1987–2007 | 1.3M+ images, 20,000 ft, quarter-quad centers, B/W + CIR, 400/1,000 dpi TIFF free; on-demand scans as above. Not geocorrected. | $0 / scan fee |
| DOQ / DOQQ (Digital Orthophoto Quadrangle) | 1987–2006 | 1 m, quarter-quad (3.75′×3.75′), orthorectified, UTM NAD83, via EarthExplorer (.tgz). **Michigan DOQs come from two statewide NAPP flights initiated 1992 and 1998** (1998 series ground condition 1997–2000, access/use constraints: none) — two ready-made era layers for the whole bbox. Bbox ≈ 43×25.5 km ⇒ roughly **36 quarter-quads per epoch** (computed estimate, verify on coverage map). | $0 |
| NAIP | 2003–present | Already in pipeline via USGS NAIPPlus; pin flight year before era use (existing known gap). | $0 |

Sources:
- https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-aerial-photo-single-frames
- https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-national-aerial-photography-program-napp?qt-science_center_objects=0
- https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-digital-orthophoto-quadrangle-doqs
- http://lter.kbs.msu.edu/maps/air_photos/1998%20doq%20metadata.htm (Michigan 1992/1998 DOQ provenance; KBS = Kellogg Biological Station, in-bbox)

### 2b. MSU RS&GIS Historic Aerial Imagery Archive — paid gap-filler

- Holdings: "hundreds of thousands" of historic aerials, **1930s–early
  2000s**, primarily Michigan; USDA county datasets, large-scale
  leaf-off MDOT, shoreline, NASA high-altitude CIR. Roughly referenced
  for GIS use. This is the likely home of 1930s–50s Barry/Allegan/
  Kalamazoo county USDA flights that USGS single frames may only
  partially cover.
- Cost/access: online browse/preview/order app, **$30 per image**,
  immediate high-res download after payment. Bulk orders via Aerial
  Archive Manager (Nick Weil, weilnich@msu.edu — as published on the
  archive page). Free download exists only for the MSU community for
  MSU business, "images cannot be shared for any reason" — that tier
  is **not** usable for a shipped Time Machine.
- License: **not stated for paid purchases on the public page.** Before
  buying, get written terms on derivative use + redistribution in a
  public web app (era ground texture / traced footprints). Do not
  assume public domain just because source flights were federal.
- https://rsgis.msu.edu/imagery-archive/information
- https://rsgis.msu.edu/imagery-archive/samples

Budget shape: full-bbox single-epoch coverage at county-flight scale
(1:20,000, 9″ frames ≈ 4.6 km/frame) is on the order of 60–100 frames
⇒ $1,800–$3,000/epoch at MSU list — town-core subsets (Delton,
Plainwell, Otsego, Richland, Martin, Hickory Corners) are a small
fraction of that. USGS free frames first, MSU only for holes.

### 2c. Other federal routes (reference)

- USDA Farm Service Agency aerials: county film mid-1950s–present at
  APFO/Geospatial Enterprise Operations (secondary sources cite $13/
  scan, 2025 price list — verify); pre-1955 USDA film at National
  Archives RG 145 (index sheets free online, film copied in person).
- HistoricAerials.com (NETR): convenient viewer, paid downloads
  (secondary: pre-2000 JPG $10/$30/$90 by size, Nov 2026) — commercial
  license, reference/comparison only, not a ship source.

## 3. Year-built / parcel attributes — county, BS&A, Regrid

Michigan assessing is local: city/township assessors hold building
cards (year built lives there); counties (Equalization) aggregate the
roll and parcel geometry. There is no free statewide bulk file.

### 3a. Regrid (Loveland Technologies) — priced, licensed, ready

Store pages checked 2026-12-27. Per-county one-time export, formats
FileGDB/SHP/GeoPKG/GeoJSON/CSV:

| County | Parcels | Last refresh | Matched buildings | Structure Year Built coverage |
|---|---|---|---|---|
| Barry | 34,062 | 2026-09-30 | 56,506 | **65%** of parcels |
| Allegan | 69,415 | 2026-11-11 | 101,674 | **56%** |
| Kalamazoo | 100,559 | 2026-09-02 | 141,527 | **75%** |

- Price (verified Allegan + Kalamazoo pages; Barry page extract did
  not render price — confirm at checkout, expect same): **Standard
  $300, Premium $500, CSV-only Standard $150** per county; Premium
  add-ons listed at $100/$300/$700/$650 (matched buildings/addresses/
  zoning — which price is which add-on not extracted). Three counties
  Standard ≈ $900, Premium ≈ $1,500, CSV-only ≈ $450. No refunds.
  Year-built is a Standard-schema field, so CSV-only may suffice if
  geometry comes from county GIS — confirm schema tier before buying.
- Coverage honesty: % is of *parcels* (vacant/ag parcels have no year
  built), so coverage of actual structures is higher; still expect
  holes, and assessor year-built is itself often estimated/rounded
  for pre-war rural housing. Label in-world as assessor year, not fact.
- License (Data Store License Agreement): nonexclusive,
  non-transferable, one-time export, no updates. **Raw files cannot be
  resold/redistributed; derivative works are OK** — explicitly
  including using data to label other geometries (e.g. building
  footprints) with address/attributes. Must credit Loveland
  Technologies with link to regrid.com on each public page using the
  data. No competing product, no sublicensing, no AI training except
  internal models whose outputs don't reproduce the data. Owner/
  mailing fields are in the file — strip at bake, never ship (same
  personal-data rule as OSM lane).
- Access: https://app.regrid.com/store/us/mi/barry ·
  https://app.regrid.com/store/us/mi/allegan ·
  https://app.regrid.com/store/us/mi/kalamazoo ·
  license: https://app.regrid.com/orders/cart
- Researcher/academic terms exist (non-commercial, no public display
  of assessment info) — **not** compatible with a public shipped site;
  use the paid store license.

### 3b. County direct / BS&A — free lookups, no bulk harvest

- **BS&A Online** (Barry, Allegan PRD, Kalamazoo-area municipalities):
  per-parcel assessing/tax search, free or pay-per-lookup depending on
  municipality. Terms expressly prohibit scraping/automated collection
  and commercial use outside pay-per-lookup or municipality-paid
  access; data is the county/municipality's property. Route: spot
  verification of individual landmark parcels only.
  https://bsaonline.com/TermsOfUse
- **Barry County**: FetchGIS parcel viewer + Land Information Services
  open-data portal ("discover and download authoritative geospatial
  open data"; Open Data Policy linked). Parcel geometry/address points
  already flowing via pipeline. Year-built bulk: ask Land Information
  Services / Equalization for assessment-roll export pricing.
  https://www.barrycounty.org/departments_and_officials/departments/land_information_service.php
  https://www.barrycounty.org/property_search/index.php
- **Allegan County**: GIS parcel viewer + downloadable county/parcel/
  contour shapefiles (per county GIS descriptions; June 2026 parcel
  layer metadata: address/owner/parcel-number/acreage — no year-built
  in the geometry layer). Building detail sits with local assessors.
  Equalization 3283 122nd Ave, Allegan (address as published).
- **Kalamazoo County**: Equalization parcel search + GIS viewer,
  annual refresh aligned to tax roll; county aerials 2018–2023 in
  viewer. Municipal BS&A cards (Kalamazoo/Portage) carry building data.
- **Bulk roll via FOIA / Enhanced Access**: Michigan assessment rolls
  are public records; counties charge per-parcel or flat export fees
  that vary wildly (examples found elsewhere in MI: $0.50/parcel,
  $2,500/county roll — **not** quotes for these three counties).
  Assessor databases go to County Equalization annually, so one
  request per county can cover all local units. Ask each Equalization
  office for: existing electronic export, fields incl. year built,
  fee, and redistribution terms — in writing, before paying. This is
  the only route that could beat Regrid on license (public record vs
  derivative-only), and the only one where owner fields can be
  excluded at source.

## 4. Statewide address / structure points — the gap

- **Michigan GIS Open Data Portal / MGF Data Hub** (DTMB): boundaries,
  roads, hydrography, imagery free to download; per-layer terms.
  https://www.michigan.gov/dtmb/services/maps
  https://www.mcgi.state.mi.us/AGOOpenData/about.html
- **Tax parcels**: MGF stores a statewide parcel layer **for internal
  use only, not in the Open Data Portal**; county sites are the public
  route, fees may apply.
  https://www.michigan.gov/dtmb/services/maps/mgf-data-hub/boundaries-and-mgf/tax-parcels
- **NG911 structure/address points**: statewide repository exists
  (NENA schema: address number, street, municipality, county…) but is
  a public-safety contributor system (MiLogin, PSAP upload), not an
  open download. State gap-fill addressing is contracted (Sanborn/
  AppGeo, Geo-Comm) — not public data.
  https://www.michigan.gov/dtmb/services/maps/mgf-data-hub/boundaries-and-mgf
- **National Address Database (USDOT)**: quarterly, public, reuse
  without limitation (federal work) — **but Michigan does not
  contribute**: DTMB's 2023 coordination plan states Michigan cannot
  contribute because its address dataset is not in the public domain.
  Check current NAD Michigan coverage before relying on it; expect
  gaps/absent. https://catalog.data.gov/dataset/national-address-database-nad-text-file
- Practical route = county address-point services, already in
  pipeline (Barry structure-centre points under county open-data
  license; Allegan county GIS license; Kalamazoo parcel situs
  centroids, labelled). No statewide layer will replace those.

## 5. Recommended acquisition order (for the maintainer's call, nothing bought)

1. **Free now**: LOC Sanborn Plainwell/Otsego/Richland (+Augusta
   fringe) via loc.gov JSON/IIIF; verify Delton/Martin/etc. absence
   in LOC advanced search. EarthExplorer bbox queries: DOQQ 1992 +
   1998 epochs (~36 tiles each), NAPP/NHAP/single-frame frame list
   with dates/scales for the six town cores.
2. **Ask before buying**: MSU RS&GIS paid-use license in writing;
   Barry/Allegan/Kalamazoo Equalization bulk-roll fee + year-built
   field + redistribution terms.
3. **Buy only if county route fails**: Regrid CSV-only or Standard
   ×3 counties (~$450–$900), strip owner/mailing at bake, credit
   Loveland/Regrid on the site, ship only derived era attributes.
4. **Never**: BS&A scraping, ProQuest Sanborn scans, MSU free-tier
   imagery, HistoricAerials downloads in the shipped build.

## Caveats

- Sanborn counts are LOC-digitized editions as indexed Dec 2026;
  bound/microfilm-only later editions (esp. Plainwell/Otsego post-1918
  updates) may exist in the LOC checklist / ProQuest — not enumerated
  here.
- Regrid prices/coverage are store-page values at crawl time;
  refresh dates in 2026 are as published. Barry price unconfirmed.
- USGS on-demand scan and USDA scan prices come from secondary
  guides citing Dec 2026 price lists — verify in EarthExplorer/APFO
  before budgeting.
- Year-built, wherever sourced, is an assessor attribute: useful era
  gate, not a construction certificate. Cross-check landmarks against
  Sanborn/aerial brackets.

# Canopy + aging research (accessed 2026-12-28)

## Satellite canopy source
- USDA Forest Service, NLCD Tree Canopy Cover (TCC) products,
  v2023-5 suite, NLCD years 1985–2023, 30 m percent-canopy pixels
  0–100 (254 non-processing, 255 background), masked for water and
  non-tree agriculture, interannual noise smoothed. Science + NLCD
  versions. Catalog: USGS Science Data Catalog / data.gov;
  service: GeoPlatform ImageServer
  `Vegetation/USFS_EDW_NLCD_TCC_CONUS` (USFS-funded, public).
  Licence: federal public data, attribution to USFS; pin exact
  vintage baked (proof used time request for 2021).
- NAIP aerial (already shipped/streamed) is the visual reference
  the maintainer named; TCC is derived from Landsat-class imagery and is
  the auditable coverage fraction. NDVI from NAIP 4-band is a
  finer placement refinement, not the coverage authority.

## Michigan forest-cover history (era anchors)
- Early-mid 1800s: ~95% of Michigan vegetation estimated forest;
  northern LP types beech-sugar maple-hemlock ~40% of GLO cover
  area, white/red pine, jack pine barrens, conifer swamps.
  Michigan DNR, Northern Lower Peninsula Regional State Forest
  Management Plan §2 Forest History (dnr.state.mi.us PDF).
  Southern LP had prairie/oak savanna — detail-region 1830 anchor
  set lower (0.80, estimated).
- Lumber era: Michigan led US lumber production c.1860–1910;
  by 1900 nearly all virgin timber gone (DNR §2). Sparhawk (USDA
  forest economist, 1929): nearly 33M acres / 92% of original
  forest cut or destroyed in <100 years of statehood (Bentley
  Historical Library, "In Defense of Nature", Spring 2019).
  Fires: 1871 ~2.5M acres, Thumb 1881 >1M acres (DNR/MTU state
  forest history). Cutover + slash fires = 1920s canopy low.
- Recovery: 1893 tax-reversion law, first state forests 1903
  (34k acres Roscommon/Crawford), CCC 1933–42 planted 484M trees
  in Michigan (more than any other state; tertiary summary —
  verify against CCC/USFS primary before exhibit text), aspen/
  birch pioneer succession, modern northern-hardwood dominance.
- Modern: ~19.3M acres forest, a little over half the state
  (USFS/DNR; Dickmann & Leefers, The Forests of Michigan, U-M
  Press — forests cover about half of 36.3M acres). Commercial
  timberland mostly northern two-thirds; agriculture/urban
  dominate southern third (USFS Tree Planters' Notes 57-1, 2014).
  Regional split used in model (south 0.29 / UP 0.78 modern) is
  ESTIMATED from that distribution, labelled as such.

## Tree growth/aging priors (estimated archetype)
- Crown diameter shipped range 4.5–15 m retained; placement
  lognormal median 8 m. Height rendered 10 m at size 6 scaling
  linearly — integration should decouple height/crown by species
  archetype (oak broad, pine tall/narrow, aspen/birch pioneer).
- Lifespans: yard/street replant cycle ~45 y, forest hardwood
  80–120 y, pioneer aspen/birch 40–60 y, pine 80–100 y.
  Growth curve in pipeline/canopy_proof.py `tree_age_scale`.
- Species by region (estimated): southern LP oak/hickory/maple/
  elm/ash/pine; northern LP pine/aspen/birch/maple; UP spruce/
  fir/yellow birch/maple. Source: USFS TPN 57-1 forest types.

## Confidence
Documented: TCC fractions (dataset), forest-history anchors above.
Estimated: every individual tree placement/birth/species, era
interpolation, regional modern split. Never blended in UI copy:
"tree canopy estimated to match satellite coverage; forest cover
by era estimated from documented anchors".

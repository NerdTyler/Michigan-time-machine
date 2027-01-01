# Tree canopy coverage + aging — design

the maintainer orders 2026-12-28: "make sure trees create the same type of
coverage as the sat images", "and age the same [era slider]",
"you can estimate, but get the sat images accurate with the tree
coverage". Estimated model explicitly approved; priority is
coverage parity with satellite imagery, audited, labelled estimated.

## Problem measured
Current: 148,814 static cone instances region-wide, archetype
placement, identical every era. Rendered crown union over the whole
region bbox ≈ 9.36 km² of ≈3,195 km² bbox ≈ 0.3% — orders below
satellite canopy in wooded/residential ground (sample-tile audit in
`canopy-proof/results.json`, script `pipeline/canopy_proof.py`).

## Coverage model (estimated, audited)
- Target: USDA Forest Service NLCD Tree Canopy Cover (TCC),
  percent canopy per 30 m pixel, v2023-5 suite (1985–2023),
  GeoPlatform ImageServer
  `Vegetation/USFS_EDW_NLCD_TCC_CONUS` (USFS-funded, public;
  accessed 2026-12-28). NAIP NDVI is the finer alternative where
  1 m placement matters; TCC is the coverage-fraction authority.
- Placement: seeded sampling weighted by TCC pixel value per
  4 km detail tile (statewide tile scheme), crown diameter
  archetype lognormal median 8 m clamp 4–15 m (shipped size range),
  species/size archetype by region/land class. Add until modelled
  crown-union coverage per tile matches mean TCC within ±1
  percentage point (proof tolerance; production audit per tile +
  per land class, ratio reported).
- Exclusions are hard: no trees in buildings/roads/water
  (violations 0 law) — exclusion masks applied before placement;
  TCC already masks water/non-tree agriculture, buildings/roads
  come from shipped vector tiles. Yard/street listing-archetype
  trees retained as a subset; canopy scatter fills to target.
- Audit: coverage ratio modelled/satellite per tile and per land
  class (forest/residential/farm/urban/wetland), published in
  checkpoint; a tile outside 0.9–1.1 ratio is a bug with a count.

## Aging model (estimated, stated priors)
- Per-tree deterministic seeded birth year (age distribution skewed
  young; most canopy second/third growth), lifespan by archetype
  (yard/street ~45 y replant generations, forest 80–120 y).
- Scale curve `tree_age_scale`: sapling fast growth, mature plateau,
  senescent decline, removal at lifespan; height and crown scale
  together. Renderer recomputes instance matrices on era change
  (same trigger as buildings), T toggle/D-pad preserved.
- Era forest fraction anchors (documented anchors, estimated
  interpolation; full citations in research-canopy-aging.md):
  1830 ~95% statewide vegetation forest (DNR; southern LP lower,
  prairie/savanna), lumber/fire collapse to 1920s low (92% of
  original forest cut/destroyed by 1929, Sparhawk), CCC/reforestation
  recovery, modern ~55% state / ~29% southern LP / ~78% UP
  (estimated regional split from forest-land distribution).
  1830 must read as forest with clearings, 1920 as cutover/farm,
  2026 as satellite canopy — never the same trees every era.
- Era placement: modern TCC stand is the 2026 truth; earlier eras
  scale canopy fraction by era anchor relative to modern and age
  individual trees; pre-settlement forest fills non-prairie/water
  ground by landform archetype (estimated), lumber-era removal
  concentrated in pine/forest classes first.

## Perf / LOD
- Near (<~1.5 km): instanced individual trees (cone→crown+trunk
  archetypes, Sam background-nature split where hero trees apply).
- Mid: instanced simplified crowns. Far: canopy-mass surface
  (TCC-textured drape tint / merged crown blobs per tile) so
  coverage reads from altitude without millions of instances.
- Budget measured per Deck/phone: instance count near camera,
  era-rebuild ms, frame cost; tile streaming statewide-compatible.
- Seasonal colour hooks existing weather/seasons system; species
  mix by region (southern oak/hickory/maple, northern pine/
  aspen/birch, UP spruce/fir/maple) estimated archetype.

## Sequencing
Hastings → statewide S1 hold index queue. This lane: design +
proof + audit now (separate files); integration after index claim
clear, ship gate validate/wiring/regression/private scan/version/
zip/deploy/live-verify. Port Huron flagship read-only; extension
view tree note if its renderer changes.

# Realtor / listing exterior reference — aggregate sample, 2026-12-27

the maintainer order, 2026-12-27 16:58 EST: "You can also use realtor pages
especially for outside images and tree placement."

## Method and boundary

- Town-level listing/search samples were read as text on 2026-12-27 for
  Delton, Plainwell, Prairieville Township, and Banfield/Johnstown
  Township. Duplicate syndication of the same listing was treated as one
  observation. Approximate unique observations: Delton 7, Plainwell 3,
  Prairieville 6, Banfield/Johnstown 4 (20 total). This is a small,
  current-market, for-sale-biased sample, not a housing census.
- Only aggregate exterior traits were recorded: architectural style,
  siding/roof material, porch/deck presence, outbuildings, lot character,
  and tree setting. No listing photograph was downloaded or shipped, no
  listing copy is reproduced, and no address, price, agent, owner,
  interior, room layout, or floorplan data enters the map or this file.
- Honesty note: this lane read listing/search text and structured fields;
  it did not visually inspect listing photo sets in a live browser. A
  browser-capable lane may refine colour/bay details later, under the same
  aggregate boundary. Nothing here claims a photo pass that did not happen.
- Listing evidence is tertiary and current-condition. It can support an
  **estimated** modern archetype prior only. It never documents a specific
  house's historic exterior, year built, or exact tree positions. Aerial
  canopy, OSM geometry, Sanborn/directories, and dated photographs outrank
  it where they exist.

## Aggregate patterns observed

### Delton

- Ranch and manufactured/ranch forms recur, overwhelmingly vinyl siding
  with composition/shingle roofs.
- Wooded acreage lots, mature shade trees around the house rather than a
  formal street row, rear decks/patios, sheds and pole barns are common
  in the sample.
- Lake-edge examples keep mature trees at the sides/rear with a view and
  dock opening toward the water.
- Map prior: `delton-ranch-wooded`; muted vinyl palette, deck more likely
  than a deep front porch, side/rear yard-tree clusters, metal/vinyl
  outbuilding colours.

### Plainwell

- Older in-town sample is traditional two-storey stock, landscaped
  corner/sidewalk lots, front entry emphasis, enclosed/screened porches,
  decks, shrubs/hedges, and mature street/yard trees.
- Vinyl replacement siding appears even on early-1900s forms; current
  material must not be backdated as original fabric.
- Map prior: `plainwell-traditional`; painted-wood/vinyl palette, porch
  likely, one offset street/yard shade tree plus side/rear trees, front
  approach kept open.

### Prairieville Township

- Lake-house sample: ranch/traditional forms, vinyl siding with occasional
  stone accent, composition roofs, large decks, walkout lower levels,
  attached garages, and mature oak/deciduous canopy over side/rear yards.
- Trees frame the house and deck; the lake-view cone and dock approach
  stay comparatively open.
- Map prior: `prairieville-lake-house`; earth-tone vinyl/stone-accent
  palette, deck very likely, larger crowns, side/rear placement with a
  front/view gap.

### Banfield / Johnstown Township

- Farmhouse and rural ranch sample: vinyl siding, composition or metal
  roofs, porches, barns/pole barns/sheds, large lots mixing tillable or
  pasture openness with woodlot edges.
- Fruit trees near the house are explicitly present in the Johnstown
  farmhouse sample; shade trees cluster at the farmstead rather than
  filling fields.
- Map prior: `banfield-farmhouse`; light vinyl palette, porch likely,
  occasional metal roof, one small fruit-tree candidate plus farmstead
  shade trees, open work-yard/field gaps preserved by low density.

## Implementation

Pipeline: `pipeline/listing_reference.py` (deterministic, reproducible).

- Sample areas: 2.5 km around Delton; 3 km around Prairieville, Banfield,
  and Plainwell. Each eligible building is assigned to its nearest town.
- Facades: 6,161 estimated assignments — Delton 928 houses + 329
  outbuildings; Prairieville 412 + 146; Banfield 868 + 369; Plainwell
  2,415 + 694. Fields are profile/material/wall/roof/trim/porch/deck/
  road-facing front edge/confidence/source. No address-specific listing
  trait is attached to a building.
- Trees: 9,229 estimated additions in `site/data/trees_listing.json` —
  Delton 2,400; Prairieville 1,629; Banfield 1,600; Plainwell 3,600 —
  beside 26,784 existing OSM/wood-scatter trees (36,013 total). Placement
  excludes building footprints (2 m buffer), road carriageways
  (half-width + 2.2 m), and water (polygon interior / 3.5 m line buffer),
  with 5–7 m spacing from existing/added trees.
- Renderer: wall/roof colours, front door/windows, porch roof slab
  (1880+), and deck slab (1960+) on the road-facing edge. Pre-1945
  rendering darkens modern vinyl colours; this is an era approximation,
  not documented original material.
- Known cuts: listing sample is small and sale-biased; photo sets were not
  visually inspected in this lane; exact species, exact yard-tree
  positions, driveway-side choice, and per-house colours remain estimated;
  tree age/era growth is not yet modelled in the Michigan engine.

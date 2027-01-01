# Expand band 3 next 10, 2026-12-30

the maintainer order 2026-12-30 13:23 ET: "do it" (next 10 counties).
Exact 10: Clinton, Shiawassee, Genesee, Lapeer, Muskegon,
Montcalm, Gratiot, Sanilac, Saginaw, Newaygo. Verify against
coverage before bake; full parity band1/2 standard; ship live;
STOP at 10. Flint/Saginaw/Muskegon density perf measured.

Phase log:
- 2026-12-30 13:23 ET order, lane dispatched.
- 2026-12-30 coordinator claims site/index.html + site/bands.js.
  EXACT 10 verified vs coverage (detail Allegan/Barry/Kalamazoo/
  Calhoun + band1 ten + band2 ten excluded, no overlap): Clinton
  26037, Shiawassee 26155, Genesee 26049, Lapeer 26087, Muskegon
  26121, Montcalm 26117, Gratiot 26057, Sanilac 26151, Saginaw
  26145, Newaygo 26123. Bbox approx -86.40,42.78,-82.40,43.90.
  County 31 NOT started. Library of Michigan queued, not used.
- 2026-12-30 13:24 ET MAINTAINER: "make sure all addresses are
  searchable" folded into band3 ship. Baseline audit: detail
  53,553 + band1 28,337 + band2 206,888 address points, ranges
  20,168+93,853+282,037; current search is exact substring
  (abbreviation/city/zip variants fail), band hits can be buried
  under 30-hit slice, lazy search load does not re-run query.
  Fix: normalized token search + exact ranking + async re-run,
  audit script counts indexed/total per band, sample searches.
- 2026-12-30 SHIPPED LIVE v1.2.0. Exact 10: Clinton, Shiawassee,
  Genesee, Lapeer, Muskegon, Montcalm, Gratiot, Sanilac, Saginaw,
  Newaygo. County 31 NOT started. Bbox vector -86.55,42.74,
  -82.35,43.90 (land-touch widened); terrain south 42.74.
  Counts band3: buildings 732,672 (OSM 152,574 named 4,509 year
  48; MS fill 580,098 height 499,969); roads 237,012 rail 2,414;
  water 34,057 (9,981 poly/24,076 line, elev merged 38,757 tile
  records missing 0, profiles 27,385); wetlands 108,034/441,164ac;
  addresses 10,897; TIGER ranges 98,010; POIs 28,942; places 368;
  signage 38,795; DEM 353 tiles (15 lake dropped); canopy 1,274
  tiles audit Flint .959 Saginaw 1.090 Muskegon .975 St Johns .983
  Owosso .971 Lapeer .981 Sandusky .954 forest .937 farm .979;
  weather 11 GHCN stations (Alma 1887-, St Johns 1894-, Muskegon
  1896-, Owosso 1896-, Saginaw 1898-, Flint 1948-...);
  landmarks/labels 40/40 (29 documented/10 bracketed/1 estimated,
  22 gated flags, tour proposal not wired).
  ADDRESS SEARCH (the maintainer 13:24): normalized token search detail+
  bands (abbrev/directional/ZIP/city variants, PO Box + rural
  route tokens), exact ranking, lazy index async re-run.
  Audit ui-proof/address-search-test.mjs ALL OK: indexed/total
  detail 53,553/53,553, band1 28,337/28,337, band2
  206,888/206,888, band3 10,897/10,897 = 299,675/299,675 (100%);
  TIGER ranges 494,068 total sample-verified house-number search,
  interpolation labelled estimated; no PO-box records shipped
  (Boxwood Dr only), 1 rural-route record band2 searchable.
  Perf: Flint max tile buildings 4.09MB/13,307, Saginaw 3.51MB,
  Muskegon 1.97MB; search lazy-load preserved.
  Tests validate/wiring 163/bands/roofs/drape/controls/transport/
  wiki/canopy/water/parity-runtime/address-search ALL OK,
  private scan clean (stripped-key count names renamed in
  band2/band3 vector manifests).
  Zip 840,355,112 B sha256 a0aeef20..., old zips retained.
  Live: version 1.2.0, index 356ea465==local, bands.js
  9ae84da6==local, band3 manifest 1933a608==local, Flint tile
  200 4,089,030 B, zip HEAD 200 exact length, /michigan 301,
  /games/ 200, /PortHuron/ 200. PH flagship untouched.
  Honest cuts: building years 48 documented only; address points
  OSM-only + TIGER estimated; Saginaw Bay no standalone OSM
  polygon (Lake Huron pieces, datum correct); band drive/
  interiors/boat/transit/photo/hero depth queued; tour not wired;
  MS licence conflict flagged; landmark coords estimated anchors;
  Street View not viewed; Library of Michigan queued not used.
  Index claim RELEASED. STOP at 10.

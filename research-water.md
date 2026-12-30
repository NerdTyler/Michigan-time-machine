# Water research notes (2026-12-28, CONTRIBUTING v1.3.0)

Sources actually used this lane; tiers per claim. Full design:
docs/water-accuracy.md. Audit numbers: water-proof/results.json
(pipeline/water_audit.py --fetch, live federal count queries).

## Federal data services (verified live 2026-12-28)
- USGS NHD MapServer hydro.nationalmap.gov/arcgis/rest/services/
  nhd/MapServer — layers 12 Waterbody-Large (fields incl.
  GNIS_NAME, AREASQKM, ELEVATION, FTYPE), 6 Flowline-Large
  (gnis_name, lengthkm, flowdir, reachcode, ftype), 9 Area,
  0 Point. Public domain. Bbox counts in design doc s2.
  ELEVATION value query timed out twice; schema verified only.
- Census TIGERweb Hydro MapServer tigerweb.geo.census.gov —
  0 Linear, 1 Areal hydrography. Public domain.
- USFWS NWI fwspublicservices.wim.usgs.gov/wetlandsmapservice/
  rest/services/Wetlands/MapServer/0 — ATTRIBUTE, WETLAND_TYPE,
  ACRES. Public, acknowledgement requested. Older fws.gov/
  wetlands/arcgis path now returns web page, not service.
- USGS 3DEP DEM already shipped (dem_web.json provenance);
  hydro-flattened lake surfaces proven by audit flatness.

## Great Lakes levels (documented)
Chart datum IGLD85: Superior 183.2, Michigan-Huron 176.0,
St Clair 174.4, Erie 173.5, Ontario 74.2 m. Monthly mean series
1918-2025 (Canadian Hydrographic Service Monthly Water Level
Bulletin, tides.gc.ca): e.g. Oct 2026 Superior 183.42,
Huron 176.43, St Clair 175.17, Erie 174.23 m IGLD85; all-time
Oct means 183.52/176.47/175.03/174.10; record monthly max
1985-86, min 1925-64 by lake. IGLD85 != NAVD88: NOAA hydraulic
correction required at bake. Michigan-Huron one hydraulic
surface via Straits. Pre-1918 levels: estimated bracket only.

## Wetland loss (documented anchors)
EGLE, Status and Trends of Michigan's Wetlands: Pre-European
Settlement to 2005 (finalized Jul 2014): ~10.7M ac pre-settlement
(~30% of state), 6,506,044 ac 1978, 6,465,109 ac 2005; loss
1,642 ac/yr 1978-98, 1,157 ac/yr 1998-2005; Wetland Protection
Act 1979/80 slowed loss. Coastal wetlands ~275,748 ac remain,
~50% lost since settlement, Detroit River ~90% (EGLE coastal
wetlands page). Presettlement extent method: hydric soils +
MNFI presettlement vegetation from GLO surveys 1816-56
(estimated tier; Paw Paw watershed study is the worked example).

## Dams / millponds (local, documented/bracketed)
- Morrow Dam/Lake, Kalamazoo R., Comstock: NID MI00146 year
  built 1941, 26 ft gravity, 1,000 ac surface; Kalamazoo Public
  Library Names on the Land says formed after 1939 construction
  (cooling water, Bryce Morrow station) — bracket 1939-41,
  conflict preserved, do not pick by fiat. Normal pool 776.0 ft
  (236.5 m); emergency drawdown 10-14 ft Oct 2019, refilled
  normal level 12 Jan 2021 (kalamazooriver.org). Hydro
  commissioned 1985, FERC exemption 9000.
- Thornapple Lake: natural river lake, 409 ac, NO dam/level
  control (Michigan DNR fishery report via secondary summary —
  verify DNR primary at bake). Charlton Park shore.
- Nashville Dam (Thornapple headwaters): removed Sep 2009,
  rock ramp replacement (secondary; verify EGLE/DNR primary).
- LaBarge Dam, Thornapple R.: built 1901, 15.59 ft above
  low water (Allen v Thornapple Electric Co, Mich. 1906 —
  primary court record); downstream of current bbox, statewide.
- Thornapple mouth moved ~500 ft upstream 1957 M-21 project
  (secondary; outside bbox, channel-change type example).

## Ice (estimated tier)
Modelled freeze/ice-out 1980-2015 weather (secondary summary,
method = freezing degree-days): Gun Lake median freeze Dec 18
(middle half Dec 14-26), ice-out Mar 29; Lake Gogebic Nov 19 /
Apr 26; Devils Lake Dec 13 / Mar 28. Use as estimated anchors
only; production ice from GHCN weather system per year.
Great Lakes ice duration geodatabase (Univ. of Michigan Deep
Blue, CC0, 2025): historical CFDD/NMDD model 1898-1960 +
GLAHF 1979-2014 — statewide ice source candidate.

## Not verified / gated
- NHD ELEVATION values (service timeout); Michigan EGLE
  hydrography layer terms; DNR lake bathymetry licence per map;
  NID bulk download route for 13 bbox reservoirs. All bake-time
  checks, none blocking design. Nothing bought, no accounts.

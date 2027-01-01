# Michigan Time Machine — Band 1 southern tier landmarks/labels (research lane)

Prepared 2026-12-29. the maintainer order 10:59 ET "expand the map, start from the
bottom and work up"; 11:00 ET limit: 10 NEW counties only — Berrien, Cass,
St. Joseph, Branch, Hillsdale, Lenawee, Monroe, Van Buren, Jackson,
Washtenaw. No Wayne/Detroit. Rules version 1.3.0 (CONTRIBUTING.md §§1-2).
Research only; staged data in `pipeline/band1_landmarks.json`, coordinator
merges. This lane did not edit `site/` or checkpoints.

**Method / limits:** Web search + page-text fetch only, open/free sources.
**Street View was NOT viewed** — no live browser in this lane — so no facade,
colour, or roof claim comes from Street View; roof form is stated only where
a cited source documents it, otherwise it is an estimated massing suggestion
in the JSON (`dims_confidence`). No private-home interiors or
address-identifiable interiors; house-museums are exterior-only records.
Plain-text names only, no logos/trade dress. All sources accessed 2026-12-29.

**Counts: 35 landmarks/labels — documented 30, bracketed 4, estimated 1.
Gated/flagged items: 10** (see per-entry `gated` field; gated = do not ship
that claim/era placement until the named source/consultation lands, not
necessarily delete the record). By county: Berrien 5, Cass 3, St. Joseph 4,
Branch 2, Hillsdale 3, Lenawee 5, Monroe 4, Van Buren 2, Jackson 3,
Washtenaw 4.

**Coordinates:** approx. anchors (3 dp) from cited addresses/markers,
`coord_confidence: estimated` for every record; marker positions converted
from cited HMdb coordinates where noted in `coord_src`. Coordinator must
replace with matched footprint centroids; `p` is null for every record by
design (coordinator anchors to nearest building footprint). Approx.
width/depth/height in JSON are estimated unless the basis says documented
(Pears Mill, Lenawee courthouse, Ypsilanti tower, Saline depot, Cascades,
Angell Hall length, South Haven tower, Sturgis mover dimensions).

**Band note:** Band 1 strip is lat 41.69–42.05, but the 11:00 county limit
adds Van Buren/Jackson/Washtenaw places north of 42.05 (South Haven, Paw
Paw, Jackson, Ann Arbor, Ypsilanti, Chelsea, Saline). They are staged here
per order; coordinator assigns them to their latitude band at merge. Do not
force them into Band 1 tiles.

## Era notes (documented milestones only, conflicts preserved in entries)

- Indigenous / colonial: Potawatomi ancestors in St. Joseph River valley
  1400–1600 and Potawatomi/Miami settlements around Fort St. Joseph
  (SHPO poster); French fort 1691, Potawatomi return 1695, occupation to
  1781. General-area acknowledgment only; detailed treatment requires
  tribal consultation. Lenawee marker likewise names Potawatomi as the
  largest tribe in that area at settlement — label at county/general level,
  no invented village footprints.
- War of 1812: Frenchtown/River Raisin, 18–23 Jan 1813.
- County-seat / mill / rail era: Tecumseh seat 1826–38 then Adrian;
  Michigan Central through Niles 1848–49, New Buffalo terminus 1849,
  Chelsea line 1841; mills at Buchanan (1857–58) and Dundee (1848–49);
  Underground Railroad: Cass County/Vandalia junction and 1847 Kentucky
  Raid, Jackson hub, 1854 Under the Oaks convention.
- Courthouse/theatre building boom 1866–1903: Croswell 1866, Tibbits 1882,
  Lenawee 1885, Niles depot 1892, Beckwith 1892–93 (razed 1966), Hillsdale
  1898–99, St. Joseph Co. 1899–1900, Van Buren 1901–03.
- 20th century: House of David founded Benton Harbor 1903 (gated, below);
  Custer monument 1910/moved 1923/1955; Riviera 1925; Cascades 1932;
  Abbott's Magic 1934; Branch courthouse arson 1972, replacement 1976,
  clock tower 1988; Siena Heights closed end of 2025–26 — present-day
  labels must not present it as operating.
- Moved/replica fabric (era law): Sturgis depot moved 2014, Blissfield
  depot moved (year unknown, gated), New Buffalo museum is a 1989 replica,
  Custer monument moved twice. None may stand at present sites in earlier
  eras.

## Candidates

### band1-01. St. Joseph North Pier Inner and Outer Lights — St. Joseph, Berrien County — documented
- Lat/lon: 42.116, -86.49 (approx. pier anchor from cited location; coordinator replace with footprint/pier geometry; coord tier estimated).
- Year: 1906, tier documented. Kind: lighthouse. Roof (massing): cupola; approx. 8×8 m, h 11 m (estimated unless basis says documented). `p: null`.
- Basis: Station 1832; present outer light 1906, inner 1907; NRHP 05001211 (2005). City summary saying both 1907 conflicts with USCG split dates - preserved.
- Sources:
  - U.S. Coast Guard Historian, 'St. Joseph North Pier Lighthouse', 18 Oct 2019, https://www.history.uscg.mil/Browse-by-Topic/Assets/Land/All/Article/1991987/st-joseph-north-pier-lighthouse/ accessed 2026-12-29
  - National Park Service, NRHP ref. 05001211, listed 9 Nov 2005 (via search record) accessed 2026-12-29

### band1-02. Michigan Central Railroad Niles Depot — Niles, Berrien County — documented
- Lat/lon: 41.837, -86.253 (Michigan marker position 41-50.238N 86-15.152W via HMdb; coord tier estimated).
- Year: 1892, tier documented. Kind: depot. Roof (massing): hip; approx. 45×18 m, h 14 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1892, Spier and Rohns, Richardsonian Romanesque, high hipped/gabled roofs; still Amtrak; NRHP 09000085 listed 1979 (ref. prefix is not listing year).
- Sources:
  - Amtrak Great American Stations, 'Niles, MI (NLS)', https://www.greatamericanstations.org/stations/niles-mi-nls/ accessed 2026-12-29
  - Michigan Bureau of History marker 1874 (1993), transcription https://www.hmdb.org/m.asp?m=227468 accessed 2026-12-29
  - Higinbotham, NRHP nomination, NPS, 19 Sep 1979, ref. 09000085 accessed 2026-12-29

### band1-03. Fort St. Joseph Archaeological Site (general area) — Niles, Berrien County — documented
- Lat/lon: 41.828, -86.256 (general-area anchor only; do not pinpoint features; coord tier estimated).
- Year: 1691–1781, tier documented. Kind: archaeological-site. Roof (massing): gable; approx. 120×80 m, h 6 m (estimated unless basis says documented). `p: null`.
- Basis: French fort established 1691 beside Jesuit mission; Potawatomi and Miami settlements in region, Potawatomi return/settle along river 1695; occupation to 1781; site relocated by WMU survey 1998. No detailed fort diagram exists per SHPO poster.
- **Gated:** GATED: Indigenous/archaeological - general-area acknowledgment only, no rendered graves/remains, no invented palisade plan; detailed treatment requires tribal consultation (Pokagon Band and other Potawatomi/Miami descendant communities) and WMU/City permission.
- Sources:
  - Michigan SHPO, 'Bringing Fort St. Joseph...' Michigan Archaeology Month poster 2023, https://www.miplace.org/historic-preservation/archaeology/2023-michigan-archaeology-poster/ accessed 2026-12-29
  - Cremin et al., Archaeological Reconnaissance Survey to Locate Remains of Fort St. Joseph (20BE23), WMU Archaeological Report 22, 1999 accessed 2026-12-29

### band1-04. Pears Mill — Buchanan, Berrien County — documented
- Lat/lon: 41.827, -86.36 (downtown marker 41-49.637N 86-21.621W via HMdb; mill just south; coord tier estimated).
- Year: 1857, tier documented. Kind: mill. Roof (massing): gable; approx. 11.6×18.3 m, h 9 m (estimated unless basis says documented). `p: null`.
- Basis: Constructed 1857-58 by William Bainton on c.1840 Day and Hamilton millrace; two-storey gable-ended wood frame approx. 38x60 ft documented; only survivor of ~13 McCoy Creek mills; contributing to Buchanan Downtown NRHP district 09000678 (2009). Plaque 'built 1857' vs 1857-58 span preserved.
- Sources:
  - Buchanan Preservation Society, 'Pears Mill and Millrace on McCoy Creek', https://www.preservebuchanan.org/pears-mill accessed 2026-12-29
  - Michigan Historical Commission marker 2276 (2015), https://www.hmdb.org/m.asp?m=155293 accessed 2026-12-29
  - City of Buchanan, 'Pears Mill', https://www.cityofbuchanan.com/community/page/pears-mill accessed 2026-12-29

### band1-05. Harbor Country Museum of History + Rail (replica Pere Marquette depot) — New Buffalo, Berrien County — documented
- Lat/lon: 41.793, -86.743 (approx. anchor, 530 S. Whittaker St. address cited; coord tier estimated).
- Year: 1989, tier documented. Kind: museum-replica. Roof (massing): hip; approx. 25×12 m, h 8 m (estimated unless basis says documented). `p: null`.
- Basis: Museum established 1989 in a REPLICA of the 1920s Pere Marquette depot built from original blueprints, on former roundhouse property. Era law: never show before 1989; original depot/roundhouse are separate era records, dates not established here.
- **Gated:** GATED for pre-1989 eras: replica must not stand in earlier eras.
- Sources:
  - Harbor Country Museum, 'About Our Museum', https://harborcountrymuseum.org/about.html accessed 2026-12-29
  - Amtrak Great American Stations, 'New Buffalo, MI (NBU)', https://www.greatamericanstations.com/stations/new-buffalo-mi-nbu/ accessed 2026-12-29

### band1-06. Beckwith Memorial Building / Theatre (demolished) — Dowagiac, Cass County — documented
- Lat/lon: 41.983, -86.108 (marker 41-58.967N 86-6.501W via HMdb; coord tier estimated).
- Year: 1892–1966, tier documented. Kind: theatre-demolished. Roof (massing): hip; approx. 40×30 m, h 18 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1892, opened/dedicated Jan 1893, Romanesque, Lake Superior red sandstone, memorial to Round Oak founder Philo D. Beckwith; razed 1966 (one secondary says 1967 - conflict preserved, marker year used). Ghost/era layer only after 1966; site now Beckwith Park.
- Sources:
  - Michigan historical marker, Beckwith Park, transcription https://www.hmdb.org/m.asp?m=217930 accessed 2026-12-29
  - Dowagiac Area History Museum catalogue card 2001-0013, https://dowagiacmuseum.info/wp-content/virtualexhibit/vex1/90ED1768-252B-4760-B20B-757814531649.htm accessed 2026-12-29

### band1-07. James E. Bonine House and Carriage House — Vandalia, Cass County — bracketed
- Lat/lon: 41.915, -85.985 (approx. anchor, M-60 at Penn Rd. cited; public museum address in sources; coord tier estimated).
- Year: 1845, tier bracketed. Kind: underground-railroad. Roof (massing): hip; approx. 18×14 m, h 12 m (estimated unless basis says documented). `p: null`.
- Basis: Greek Revival farmhouse built around 1845 (tour source), remodelled after Civil War Second Empire with tower; Gothic carriage house c.1850. Freedom-seeker sheltering in carriage house is URSCC tradition; one source notes limited direct written evidence for farmhouse-as-station and unverified tunnel stories - do not present as documented. Exterior only.
- **Gated:** GATED: UGRR station claim tier - label tradition vs evidence; no interior/tunnel modelling without URSCC written source.
- Sources:
  - Cass County COA / URSCC, 'Cass County Underground Railroad Site Driving Tour', https://www.casscoa.org/news/cass-county-underground-railroad-site-driving-tour accessed 2026-12-29
  - Clio entry 199143, 'James E. Bonine House', https://theclio.com/entry/199143 accessed 2026-12-29

### band1-08. Cass County Courthouse — Cassopolis, Cass County — documented
- Lat/lon: 41.912, -86.009 (approx. town anchor; coordinator footprint-match; coord tier estimated).
- Year: 1899, tier documented. Kind: courthouse. Roof (massing): hip; approx. 35×25 m, h 18 m (estimated unless basis says documented). `p: null`.
- Basis: Current courthouse built 1899, replacing site of 1847 Kentucky Raid trial (UGRR context: Vandalia junction of two lines, 1847 raid); Michigan Milestone marker placed 2005. Single secondary tour source - verify against county/NRHP before hero modelling.
- **Gated:** Weak-source gate for architectural detail only; year/site claim usable as labelled.
- Sources:
  - Cass County COA / URSCC driving tour (above) accessed 2026-12-29

### band1-09. St. Joseph County Courthouse — Centreville, St. Joseph County — documented
- Lat/lon: 41.923, -85.528 (marker 41-55.407N 85-31.661W via HMdb; coord tier estimated).
- Year: 1899, tier documented. Kind: courthouse. Roof (massing): hip; approx. 38×28 m, h 23 m (estimated unless basis says documented). `p: null`.
- Basis: Cornerstone 7 Sep 1899 (marker says construction began 8 Sep - 1-day conflict preserved), dedicated 1 Aug 1900; Sidney J. Osgood, Richardsonian Romanesque, red brick/sandstone, 75-ft clock tower per marker; NRHP 93000984 (1993); courthouse site since 1842.
- Sources:
  - Cotman, NRHP Registration Form: St. Joseph County Courthouse, 16 Sep 1993, ref. 93000984, https://catalog.archives.gov/medialz/electronic-records/rg-079/NPS_MI/93000984.pdf accessed 2026-12-29
  - Michigan marker L1150A (1988), https://www.hmdb.org/m.asp?m=64540 accessed 2026-12-29

### band1-10. Riviera Theatre — Three Rivers, St. Joseph County — documented
- Lat/lon: 41.944, -85.633 (approx. anchor, 50 N. Main St. cited; coord tier estimated).
- Year: 1925, tier documented. Kind: theatre. Roof (massing): flat; approx. 25×45 m, h 16 m (estimated unless basis says documented). `p: null`.
- Basis: Opened 23 Dec 1925, built in eight months after Apr 1925 razing on site; J.C. Brompton with Luther Warner; Butterfield lease 1927; restored from 2006.
- Sources:
  - Riviera Theatre, 'History', https://trriviera.com/history/ accessed 2026-12-29
  - Encore Magazine, 'Revitalized Riviera', https://encorekalamazoo.com/revitalized-riviera/ accessed 2026-12-29

### band1-11. Sturgis Depot / Sturgis Historical Museum at the Depot — Sturgis, St. Joseph County — bracketed
- Lat/lon: 41.799, -85.424 (approx. anchor, 101 S. Jefferson St. cited (present site); coord tier estimated).
- Year: 1895, tier bracketed. Kind: depot-moved. Roof (massing): hip; approx. 12.5×29.3 m, h 10 m (estimated unless basis says documented). `p: null`.
- Basis: CONFLICT: local sources say brick depot built 1895 replacing 1852 wooden depot, moved 2014 downtown; building mover's case study says built 1867, 41x96 ft, 304 tons, moved 3/4 mile June 2014. Year bracketed, not resolved; era placement must show original site before 2014 move, present site after.
- **Gated:** GATED: build year conflict 1867 vs 1895 - needs railroad valuation/Sanborn/county source before exact year ships.
- Sources:
  - Wolfe House & Building Movers, 'Sturgis Railroad Depot Move', June 2014, https://www.wolfehousebuildingmovers.com/case-study/sturgis-railroad-depot-move/ accessed 2026-12-29
  - Gateway Real Estate community guide compiling City/museum sources (tertiary), https://gatewayrealestatesolutions.com/sturgis-michigan/ accessed 2026-12-29

### band1-12. Abbott's Magic Company — Colon, St. Joseph County — estimated
- Lat/lon: 41.955, -85.326 (approx. anchor, 124 S. St. Joseph St. cited; coord tier estimated).
- Year: 1934, tier estimated. Kind: industry-shop. Roof (massing): flat; approx. 20×30 m, h 8 m (estimated unless basis says documented). `p: null`.
- Basis: Company founded Jan-Mar 1934 by Percy Abbott and Recil Bordner; first Get-Together 15 Sep 1934; factory burned Sep 1938 and rebuilt by Dec 1938 per company history summary. Standing building's construction year NOT established here - 1934 is company founding, never blend. year_from is institution date, tier estimated for building.
- **Gated:** GATED: building year unknown; plain-text name only, no trade dress.
- Sources:
  - Abbott's Magic, 'Abbott's History', https://abbottmagic.com/abbotts-history accessed 2026-12-29
  - American Museum of Magic, 'Magic in Michigan', https://americanmuseumofmagic.com/magic-in-michigan/ accessed 2026-12-29

### band1-13. Tibbits Opera House — Coldwater, Branch County — documented
- Lat/lon: 41.94, -85.001 (approx. anchor, 14 S. Hanchett St. cited; coord tier estimated).
- Year: 1882, tier documented. Kind: theatre. Roof (massing): hip; approx. 25×40 m, h 18 m (estimated unless basis says documented). `p: null`.
- Basis: Excavation 23 Nov 1881, opened 21 Sep 1882; Mortimer L. Smith, Second Empire; facade restored 2013; NRHP 100003577 listed 2019, contributing to Coldwater Downtown district 90001124.
- Sources:
  - National Park Service, NRHP ref. 100003577, https://npgallery.nps.gov/AssetDetail/NRIS/100003577 accessed 2026-12-29
  - Coldwater Downtown Historic District nomination, NPS, 1990, https://s3.amazonaws.com/NARAprodstorage/opastorage/live/79/3389/25338979/content/electronic-records/rg-079/NPS_MI/90001124.pdf accessed 2026-12-29
  - Tibbits Opera Foundation, 2 May 2019, https://tibbits.org/tibbits-opera-house-recognized-on-national-register-of-historic-places/ accessed 2026-12-29

### band1-14. Branch County Courthouse and Clock Tower — Coldwater, Branch County — documented
- Lat/lon: 41.94, -85.001 (marker 41-56.374N 85-0.052W via HMdb; coord tier estimated).
- Year: 1976, tier documented. Kind: courthouse. Roof (massing): flat; approx. 45×35 m, h 20 m (estimated unless basis says documented). `p: null`.
- Basis: Present courthouse built 1974-76. Predecessors on site: 1848, and 1887-88 M.H. Parker High Victorian courthouse destroyed by arson 5 Dec 1972; salvaged 3,500-lb bell/clock in new freestanding tower dedicated 30 July 1988 (replica corner tower). Era layers must not conflate 1888 and 1988 towers.
- Sources:
  - Michigan marker L1642C (1992), https://www.hmdb.org/m.asp?m=66759 accessed 2026-12-29
  - Collin, A Twentieth Century History of Branch County (1906), courthouse chapter (secondary, AI-transcribed host - verify page image), https://ldsgenealogy.com/MI/books/A-twentieth-century-history-and-biographical-record-of-Branch-County-Michigan-part-10.htm accessed 2026-12-29

### band1-15. Hillsdale County Courthouse — Hillsdale, Hillsdale County — documented
- Lat/lon: 41.921, -84.631 (approx. anchor, 29 N. Howell St. cited; coord tier estimated).
- Year: 1898, tier documented. Kind: courthouse. Roof (massing): hip; approx. 40×30 m, h 30 m (estimated unless basis says documented). `p: null`.
- Basis: Construction 1898-99, dedicated 6 Sep 1899; Claire Allen, Renaissance Revival yellow sandstone; clock added 1909 (one local source says clock/chime 1911 - conflict preserved); NRHP 82002835 (1982).
- Sources:
  - National Park Service, NRHP ref. 82002835, https://npgallery.nps.gov/AssetDetail/NRIS/82002835 accessed 2026-12-29
  - Hillsdale County Historical Society, county-seat history, https://joanne-miller-o8mr.squarespace.com/hillsdale-county-seat accessed 2026-12-29

### band1-16. Central Hall, Hillsdale College — Hillsdale, Hillsdale County — documented
- Lat/lon: 41.928, -84.63 (approx. campus anchor, College Ave. cited; coord tier estimated).
- Year: 1874, tier documented. Kind: college. Roof (massing): hip; approx. 35×25 m, h 28 m (estimated unless basis says documented). `p: null`.
- Basis: Original college building dedicated 1853/completed 1855, two-thirds destroyed by fire 6 Mar 1874; present Central Hall cornerstone 18 Aug 1874, dedicated 4 July 1875 (SAH dates it 1874); Brush and Smith, Second Empire, central convex-roofed clock tower.
- Sources:
  - SAH Archipedia, 'Central Hall, Hillsdale College', https://sah-archipedia.org/buildings/MI-01-HI7 accessed 2026-12-29
  - Hillsdale Collegian, 'The history, legacy of Central Hall', 2017, https://hillsdalecollegian.com/2017/09/history-legacy-central-hall/ accessed 2026-12-29

### band1-17. E. O. Grosvenor House Museum — Jonesville, Hillsdale County — documented
- Lat/lon: 41.984, -84.663 (approx. anchor, 211 Maumee St. cited; public museum; coord tier estimated).
- Year: 1874, tier documented. Kind: house-museum. Roof (massing): hip; approx. 20×16 m, h 13 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1874 (one source: finished 1875 after two years - preserved), Elijah E. Myers, Italianate red brick; now museum, NRHP 77000713 (1977). Exterior only in replica; no interior floorplan shipped.
- Sources:
  - National Park Service, NRHP ref. 77000713, https://npgallery.nps.gov/AssetDetail/NRIS/77000713 accessed 2026-12-29
  - Hillsdale Collegian, Grosvenor House Museum reports, https://hillsdalecollegian.com/2020/01/grosvenor-house-museum-board-seeking-funds-for-renovations/ accessed 2026-12-29

### band1-18. Lenawee County Courthouse — Adrian, Lenawee County — documented
- Lat/lon: 41.902, -84.035 (marker 41-54.106N 84-2.096W via HMdb; coord tier estimated).
- Year: 1885, tier documented. Kind: courthouse. Roof (massing): hip; approx. 40.8×32.9 m, h 40.2 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1884-85, completed 1885; Edward O. Fallis, Romanesque Revival, documented 134x108 ft, central tower 132 ft; site formerly Erie and Kalamazoo Railroad western terminus; NRHP listed 28 Feb 1991. First Adrian courthouse fire year conflicts 1852/1853/1857 across sources - not used.
- Sources:
  - Michigan marker L368 (1981), https://www.hmdb.org/m.asp?m=102761 accessed 2026-12-29
  - Lenawee County Courthouse summary following NRHP nomination (1991), https://en.wikipedia.org/wiki/Lenawee_County_Courthouse accessed 2026-12-29

### band1-19. Croswell Opera House (Adrian Union Hall) — Adrian, Lenawee County — documented
- Lat/lon: 41.899, -84.043 (approx. anchor, 129 E. Maumee St. cited; coord tier estimated).
- Year: 1866, tier documented. Kind: theatre. Roof (massing): flat; approx. 25×45 m, h 18 m (estimated unless basis says documented). `p: null`.
- Basis: Completed 1866 as Adrian Union Hall; first public event 19 Mar 1866; Michigan marker S0478 notes 1866 bird's-eye shows completed exterior; movie conversion 1919/1921 (sources differ - preserved); NRHP as Adrian Union Hall-Croswell Opera House, 18 Apr 1985.
- Sources:
  - Michigan marker S0478 (1986), https://www.hmdb.org/m.asp?m=180273 accessed 2026-12-29
  - Croswell Opera House summary, https://en.wikipedia.org/wiki/Croswell_Opera_House accessed 2026-12-29

### band1-20. Sacred Heart Hall, Siena Heights University — Adrian, Lenawee County — documented
- Lat/lon: 41.902, -84.058 (approx. campus anchor, 1247 Siena Heights Dr. cited; coord tier estimated).
- Year: 1922, tier documented. Kind: college. Roof (massing): hip; approx. 70×25 m, h 22 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1922 for Saint Joseph's College (founded 1919 by Adrian Dominican Sisters; academy predecessor 1896 is a different institution - do not back-date); Peter Dederichs; renamed Siena Heights 1939; university closed end of 2025-26 academic year - present-day label must say former/closed.
- Sources:
  - Oak Crest Heritage marker summary, 'Sacred Heart Hall', https://oakcrestheritage.com/markers/michigan/lenawee-county/sacred-heart-hall accessed 2026-12-29
  - Catholic World Report, closure announcement, 2025, https://www.catholicworldreport.com/2025/07/03/michigans-siena-heights-university-announces-closure-after-105-years/ accessed 2026-12-29

### band1-21. William G. Thompson House Museum (Gamaliel Thompson House) — Hudson, Lenawee County — documented
- Lat/lon: 41.853, -84.355 (approx. anchor, 101 Summit St. cited; public museum; coord tier estimated).
- Year: 1890, tier documented. Kind: house-museum. Roof (massing): hip; approx. 18×16 m, h 13 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1890-91, John L. Matthes and Co., Queen Anne; museum since 2004; NRHP 75000952 (1975). Exterior only; no interior plan shipped.
- Sources:
  - National Park Service, NRHP ref. 75000952, https://npgallery.nps.gov/AssetDetail/NRIS/75000952 accessed 2026-12-29
  - SAH Archipedia, 'Thompson House Museum and Gardens', https://sah-archipedia.org/buildings/MI-01-LE9 accessed 2026-12-29

### band1-22. Blissfield Depot Museum (moved depot) — Blissfield, Lenawee County — bracketed
- Lat/lon: 41.833, -83.862 (exact location 41.833039,-83.86229 in historical-society listing; coord tier estimated).
- Year: 1875, tier bracketed. Kind: depot-moved. Roof (massing): gable; approx. 12×25 m, h 8 m (estimated unless basis says documented). `p: null`.
- Basis: Reportedly built 1875 by Lake Shore & Michigan Southern at Deerfield and moved to Blissfield later (move year not established); front building is 1901 Toledo & Western interurban station per railfan source. Era placement gated until move date sourced; a low-quality directory claiming 1912 school origin is rejected as conflation, recorded here.
- **Gated:** GATED: move year unknown - do not place at Blissfield in 1875 era.
- Sources:
  - Michigan Railroads, 'Station: Blissfield, MI', https://michiganrailroads.com/stations-locations/110-lenawee-county-46/1235-blissfield-mi accessed 2026-12-29
  - Blissfield Area Historical Society, https://blissfieldareahistoricalsociety.org/ accessed 2026-12-29

### band1-23. River Raisin National Battlefield Park — Monroe, Monroe County — documented
- Lat/lon: 41.917, -83.377 (approx. park anchor, E. Elm Ave. area; general battlefield area; coord tier estimated).
- Year: 1813, tier documented. Kind: battlefield. Roof (massing): flat; approx. 300×200 m, h 8 m (estimated unless basis says documented). `p: null`.
- Basis: Battles of Frenchtown 18 and 22 Jan 1813, killings of wounded 23 Jan; NPS unit established 30 Mar 2009, operating 22 Oct 2010; NRHP 10 Dec 1982, Michigan Historic Site 1956. Casualty counts vary by source (NPS ranger: ~400 dead, ~500 prisoners, 33 escaped of 934; other summaries 397/547) - label as reported, quiet factual treatment, no depicted deaths, no rendered graves.
- **Gated:** Sensitive-history gate: exhibit text review; archaeology/human-remains areas general only.
- Sources:
  - National Park Service, 'Michigan: River Raisin National Battlefield Park', https://www.nps.gov/articles/riverraisin.htm accessed 2026-12-29
  - National Park Service, battlefield archaeology grant summary, https://home.nps.gov/articles/000/a-cold-and-bloody-morning-expanding-on-the-archeological-survey-of-the-river-raisin-battlefield.htm accessed 2026-12-29

### band1-24. Monroe County Courthouse — Monroe, Monroe County — bracketed
- Lat/lon: 41.917, -83.397 (approx. anchor, 106 E. First St. cited; coord tier estimated).
- Year: 1880, tier bracketed. Kind: courthouse. Roof (massing): hip; approx. 40×30 m, h 25 m (estimated unless basis says documented). `p: null`.
- Basis: Current courthouse dated 1880 in Old Village district summary, 1881 in a forum/photo source - bracketed 1880-81, year_from 1880 earliest; county government on plot since 1817. Edward Fallis association via Lenawee source list, unverified here.
- **Gated:** GATED: exact year/architect need NRHP nomination for Old Village Historic District.
- Sources:
  - Old Village Historic District summary, https://en.wikipedia.org/wiki/Old_Village_Historic_District_(Monroe,_Michigan) accessed 2026-12-29

### band1-25. George Armstrong Custer Equestrian Monument — Monroe, Monroe County — documented
- Lat/lon: 41.918, -83.4 (approx. anchor, Elm Ave. at Monroe St. cited (present site); coord tier estimated).
- Year: 1910, tier documented. Kind: monument. Roof (massing): flat; approx. 6×10 m, h 9 m (estimated unless basis says documented). `p: null`.
- Basis: Unveiled 1910 by Elizabeth Bacon Custer with President Taft present; date conflict: city page says 4 June 1910, district summary says 4 July 1910 - preserved. Originally Loranger Square intersection, moved 1923, moved Aug 1955 to present site; NRHP-listed monument. Era placement must move with dates.
- Sources:
  - City of Monroe, 'Taft' presidential visits page, https://www.monroemi.gov/v_i_s_i_t_o_r_s/about_monroe_/presidential_visits/taft accessed 2026-12-29
  - Old Village Historic District summary (above) accessed 2026-12-29

### band1-26. Old Mill Museum (Alfred Wilkerson Grist Mill) — Dundee, Monroe County — documented
- Lat/lon: 41.956, -83.66 (approx. anchor, 242 Toledo St. cited; coord tier estimated).
- Year: 1848, tier documented. Kind: mill. Roof (massing): gable; approx. 20×14 m, h 14 m (estimated unless basis says documented). `p: null`.
- Basis: Three-storey Greek Revival mill built 1848-49 (NRHP summary: 1849; museum: 1848-49 - span preserved) beside log dam 1846 (one summary says dam first 1827, rebuilt 1846); hydroelectric c.1910, concrete dam 1910; Henry Ford village-industry restoration from 1935; museum opened 1986; contributing to Dundee Historic District 90001239 (1990).
- Sources:
  - Dundee Old Mill Museum, 'About', https://dundeeoldmill.com/about/ accessed 2026-12-29
  - Old Mill Museum summary, https://en.wikipedia.org/wiki/Old_Mill_Museum_(Dundee,_Michigan) accessed 2026-12-29

### band1-27. South Haven South Pierhead Light — South Haven, Van Buren County — documented
- Lat/lon: 42.401, -86.289 (approx. pier anchor, Black River entrance cited; coord tier estimated).
- Year: 1903, tier documented. Kind: lighthouse. Roof (massing): cupola; approx. 3.5×3.5 m, h 11 m (estimated unless basis says documented). `p: null`.
- Basis: Station/keeper's house 1872; present prefabricated steel/cast-iron tower installed 1903, first lit 13 Nov 1903 per secondary, moved to pier end 1913; documented 36 ft tall, 11.5 ft base diameter; NRHP 95001160 (1995) as Navigation Structures at South Haven Harbor. NOTE latitude north of Band 1 strip - coordinator band assignment.
- Sources:
  - U.S. Coast Guard Historian, 'South Haven Light', 15 Oct 2019, https://www.history.uscg.mil/Browse-by-Topic/Assets/Land/All/Article/1989300/ accessed 2026-12-29
  - SAH Archipedia, 'South Haven South Pier Light', https://sah-archipedia.org/buildings/MI-01-VA1 accessed 2026-12-29

### band1-28. Van Buren County Courthouse — Paw Paw, Van Buren County — documented
- Lat/lon: 42.216, -85.89 (marker 42-12.989N 85-53.405W via HMdb; coord tier estimated).
- Year: 1901, tier documented. Kind: courthouse. Roof (massing): hip; approx. 45×30 m, h 28 m (estimated unless basis says documented). `p: null`.
- Basis: Cornerstone 2 Sep 1901 after county-seat vote 1 Apr 1901, dedicated 23 Feb 1903; Claire Allen, Classical Revival yellow sandstone, red tile hip roof documented; NRHP 79001169 (1979). First courthouse (1845, now village hall) is separate record. NOTE north of Band 1 strip.
- Sources:
  - National Park Service, NRHP ref. 79001169, https://npgallery.nps.gov/AssetDetail/NRIS/79001169 accessed 2026-12-29
  - Michigan marker 556 (1990), https://www.hmdb.org/m.asp?m=59383 accessed 2026-12-29

### band1-29. Michigan State Prison (original) / Armory Arts Village — Jackson, Jackson County — documented
- Lat/lon: 42.251, -84.409 (approx. anchor, Armory Court/Cooper St. cited; coord tier estimated).
- Year: 1842, tier documented. Kind: prison-reuse. Roof (massing): flat; approx. 120×80 m, h 20 m (estimated unless basis says documented). `p: null`.
- Basis: Michigan's first state prison: authorized 1838, first 35 prisoners 1839 in temporary wooden prison, first permanent structure 1842; largest walled prison claims by 1882; prisoners moved to new northern prison completed 1934 (relocation began 1926 per one source - phased, preserved); original site now Armory Arts Village apartments/galleries. Residential reuse: exterior/public areas only, no unit interiors. NOTE north of Band 1.
- **Gated:** Sensitive/residential gate: no interior modelling; active northern prison campus is not a tour stop.
- Sources:
  - University of Michigan Carceral State Project, 'Jackson Prison', https://dcc.carceralstateproject.lsa.umich.edu/s/jackson-1981/page/jackson-prison accessed 2026-12-29
  - National Endowment for the Humanities, 'Armory Arts Village...', 2014, https://www.neh.gov/humanities/2014/julyaugust/statement/armory-arts-village-in-michigan-used-be-state-prison-now-its-ar accessed 2026-12-29

### band1-30. Cascades Falls, Sparks Foundation County Park — Jackson, Jackson County — documented
- Lat/lon: 42.216, -84.428 (approx. park anchor; coordinator geometry-match; coord tier estimated).
- Year: 1932, tier documented. Kind: park-structure. Roof (massing): flat; approx. 152×18 m, h 19.5 m (estimated unless basis says documented). `p: null`.
- Basis: Opened 9 May 1932 (one listing says first display 10 May - preserved) to crowd reported 25,000; William Sparks foundation 1929, contract Oct 1931; documented 500 ft long, 64 ft high, 60 ft wide; gifted to Jackson County 1943.
- Sources:
  - Congressional Record Vol.153 No.125, 'In Honor of Cascades Falls', 1 Aug 2007, https://www.congress.gov/congressional-record/volume-153/issue-125/extensions-of-remarks-section/article/E1672-1 accessed 2026-12-29
  - Jackson County Parks history via Waymarking transcription (secondary), https://www.waymarking.com/waymarks/wm190FZ_The_Cascades_Jackson_MI accessed 2026-12-29

### band1-31. Under the Oaks Park (Underground Railroad / 1854 convention site) — Jackson, Jackson County — documented
- Lat/lon: 42.244, -84.416 (marker 42-14.634N 84-24.973W via HMdb; coord tier estimated).
- Year: 1854, tier documented. Kind: site-marker. Roof (massing): flat; approx. 60×40 m, h 12 m (estimated unless basis says documented). `p: null`.
- Basis: Mass convention 6 July 1854 at Franklin/Second adopted name Republican and platform (marker/memorial; one memorial panel misprints July 8 in transcription - conflict preserved); Jackson described on marker as Underground Railroad hub/haven. Park/memorial is later (memorial dedicated 11 July 1987) - era layer shows grove/site, not modern memorial, in 1854.
- Sources:
  - Experience Jackson marker, 'Under The Oaks', https://www.hmdb.org/m.asp?m=210782 accessed 2026-12-29
  - 'Under the Oaks' Memorial marker (1987), https://www.hmdb.org/m.asp?m=256872 accessed 2026-12-29
  - Congressional Record Vol.150 No.85, 18 June 2004, https://www.congress.gov/congressional-record/volume-150/issue-85/extensions-of-remarks-section/article/E1168-3 accessed 2026-12-29

### band1-32. Angell Hall, University of Michigan — Ann Arbor, Washtenaw County — documented
- Lat/lon: 42.277, -83.74 (coordinates 42.27681,-83.73991 in campus guide citing Bentley/OSM; 435 S. State St.; coord tier estimated).
- Year: 1924, tier documented. Kind: university. Roof (massing): flat; approx. 146×35 m, h 22 m (estimated unless basis says documented). `p: null`.
- Basis: Construction 1920-24, Albert Kahn, documented 480 ft along State St., four floors, 152,000 sq ft, eight Doric columns; 1952 auditorium addition separate; contributing to Central Campus Historic District. NOTE north of Band 1.
- Sources:
  - Bentley Historical Library, 'Angell Hall', source Encyclopedic Survey (1958), https://bentley.umich.edu/discover/bentley-materials/campus-tour/building-index/angell-hall/ accessed 2026-12-29
  - Angell Hall summary, https://en.wikipedia.org/wiki/Angell_Hall accessed 2026-12-29

### band1-33. Ypsilanti Water Tower (Water Works Stand Pipe) — Ypsilanti, Washtenaw County — documented
- Lat/lon: 42.245, -83.625 (marker 42-14.727N 83-37.478W via HMdb; coord tier estimated).
- Year: 1890, tier documented. Kind: water-tower. Roof (massing): cupola; approx. 12.8×12.8 m, h 44.8 m (estimated unless basis says documented). `p: null`.
- Basis: Waterworks project began 1889, tower completed 3 Feb 1890; William R. Coats; NRHP nomination documented 42 ft diameter, 147 ft height, Joliet limestone, domed shingled roof with cupola, 250,000-gallon tank; cost figures vary $21,132/$21,368/$21,435.63 - preserved, not labelled. NRHP 81000318 (1981).
- Sources:
  - NRHP Inventory-Nomination Form: Ypsilanti Water Works Stand Pipe, 1981, ref. 81000318, https://catalog.archives.gov/medialive/10/3407/25340710/content/electronic-records/rg-079/NPS_MI/81000318.pdf accessed 2026-12-29
  - Michigan marker L1591 (1989), https://www.hmdb.org/m.asp?m=95370 accessed 2026-12-29

### band1-34. Michigan Central Railroad Chelsea Depot — Chelsea, Washtenaw County — documented
- Lat/lon: 42.318, -84.021 (approx. anchor; address conflicts 125 vs 150 Jackson St. in sources - preserved; coord tier estimated).
- Year: 1880, tier documented. Kind: depot. Roof (massing): hip; approx. 30×15 m, h 10 m (estimated unless basis says documented). `p: null`.
- Basis: Built/commissioned 1880, Mason and Rice, Stick/Late Victorian multiple gables, hip-roof triple bays; passenger service to 1975, Amtrak to 1981; NRHP 87000915 listed 12 June 1987 (one summary says 2010 - rejected against NPS record, preserved here).
- Sources:
  - NRHP Inventory-Nomination Form: Michigan Central Railroad Chelsea Depot, 1987, ref. 87000915, https://catalog.archives.gov/medialive/98/3406/25340698/content/electronic-records/rg-079/NPS_MI/87000915.pdf accessed 2026-12-29
  - Chelsea Depot Association, 'History', https://www.chelseadepot.com/history accessed 2026-12-29

### band1-35. Detroit, Hillsdale and Indiana Railroad Saline Depot — Saline, Washtenaw County — documented
- Lat/lon: 42.171, -83.782 (approx. anchor, 402 N. Ann Arbor St. cited; coord tier estimated).
- Year: 1870, tier documented. Kind: depot. Roof (massing): gable; approx. 16.2×9 m, h 8 m (estimated unless basis says documented). `p: null`.
- Basis: Built 1870, one-storey timber frame, steeply pitched gable roof documented, 53x29.5 ft documented; first train 4 July 1870 per museum history; NRHP 94000619 (1994) - city page misprints number as 11940617, preserved; now depot museum. Moved livery barn/caboose on campus are separate era records.
- Sources:
  - City of Saline Historic District Commission, '402 North Ann Arbor Street', https://www.salinemi.gov/government/boards___commissions/historic_district_commission/n._ann_arbor_st_/402_north_ann_arbor_street.php accessed 2026-12-29
  - Saline Area Historical Society, 'Hidden Stories', https://www.salinehistory.org/hidden-stories accessed 2026-12-29

## Tour proposal — Southern Tier: River, Rail and County Seats (10 stops)

West-to-east driving/warp tour; confidence badge per stop. Era suggestion:
set year 1900 for stops 1–7 fabric, then jump to present for monument/
battlefield interpretation; do not show moved/replica fabric early.


1. Michigan Central Railroad Niles Depot (Niles) — documented
2. Pears Mill (Buchanan) — documented
3. James E. Bonine House and Carriage House (Vandalia) — bracketed — gated: GATED: UGRR station claim tier - label tradition vs evidence; no interior/tunnel modelling without URSCC written source.
4. St. Joseph County Courthouse (Centreville) — documented
5. Tibbits Opera House (Coldwater) — documented
6. Central Hall, Hillsdale College (Hillsdale) — documented
7. Lenawee County Courthouse (Adrian) — documented
8. Monroe County Courthouse (Monroe) — bracketed — gated: GATED: exact year/architect need NRHP nomination for Old Village Historic District.
9. River Raisin National Battlefield Park (Monroe) — documented — gated: Sensitive-history gate: exhibit text review; archaeology/human-remains areas general only.
10. Angell Hall, University of Michigan (Ann Arbor) — documented

## The cut / gated leads (not in staged JSON)

- **House of David / Mary's City of David, Benton Harbor** (founded Mar
  1903; Shiloh House 1908; NRHP listings incl. 09000201) — cut from staged
  set to stay in count and because it is a living religious community/
  museum with sensitive scandal history; needs SAH Archipedia
  (https://sah-archipedia.org/buildings/MI-01-BE9) + NRHP nomination pass
  and permission-aware labelling before shipping. Accessed 2026-12-29.
- **Tecumseh Downtown Historic District** (NRHP 86000805, buildings
  primarily 1850–1900 Italianate, Chicago Blvd.) — district label candidate,
  bracketed as a whole; individual buildings need nomination-level dates,
  not a single year_from. https://en.wikipedia.org/wiki/Tecumseh_Downtown_Historic_District
  accessed 2026-12-29.
- **Bridgman, Bronson, Quincy, Reading, Petersburg, Temperance** — no
  landmark met the citation bar in this pass; era-note/label research
  still owed (depots, mills, churches via Sanborn/markers). Do not invent
  anchors for them.
- **Adrian College** — not researched to citation bar here (Siena Heights
  carried the Adrian college slot); owed.
- **Private NRHP houses generally** — excluded except public house-museums
  (Grosvenor, Thompson), exterior only.

## Open items for coordinator/reviewer

1. Footprint-match every record (`p` null), replace approx. anchors, verify
   Chelsea depot address (125 vs 150 Jackson St.) and Monroe courthouse
   year/architect from NRHP nominations.
2. Resolve Sturgis depot 1867 vs 1895 and Blissfield depot move year from
   railroad valuation maps/Sanborn before era placement.
3. Tribal consultation before any Fort St. Joseph / Potawatomi detail
   beyond general-area acknowledgment; URSCC written source before Bonine
   station claim upgrades from tradition.
4. Peer review per CONTRIBUTING §1.6: author != reviewer; counts above
   re-derived from `pipeline/band1_landmarks.json` output.

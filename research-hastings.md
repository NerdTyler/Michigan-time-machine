# Michigan Time Machine — Hastings landmarks (research lane)

Prepared 2026-12-28 for the maintainer's order "expand to hastings" (2026-12-28).
Research only; not site data. Editor must match each candidate to an OSM
footprint before shipping. Hastings is the Barry County seat on the
Thornapple River, approx. 42.646, -85.292 (task brief).

**Method / limits:** Web search + page-text fetch only, open/free sources,
no accounts, no purchases. **Street View was NOT viewed** — this lane has
no live browser — so no facade, roof, height, or colour claim below comes
from Street View. Roof form is stated only where a cited source documents
it; elsewhere "not documented here" and any generic massing suggestion is
labelled a suggestion, not a fact. No private-home interiors, listing
photos/copy, or owner data. Plain-text names only.

**Confidence tiers (never blended):** `documented` = a cited open source
states the build/opening/dedication year of the standing building/site;
`bracketed` = standing by / begun by a dated observation, or sources
disagree on the exact year, so no single exact year is asserted;
`estimated` = year not established here, `year_from: null`. Conflicts are
flagged, not resolved by fiat. All sources accessed 2026-12-28.

**Counts: 16 candidates — documented 11, bracketed 4, estimated 1.**

Coordinates: exact where a cited source gives them; otherwise rounded
(~3 dp) anchor estimates from the cited street address / marker position,
labelled "approx." — the editor must replace them with the matched OSM
footprint centroid before shipping. Do not ship the approx. values as
surveyed points.

---

## Founding / settlement brief

- **Indigenous presence (sourced, with limits).** The Thornapple River
  corridor was home to bands of both Ottawa (Odawa) and Potawatomi at the
  turn of the 19th century (Thornapple River history summary,
  https://en.wikipedia.org/wiki/Thornapple_River). For the Hastings area
  specifically, the strongest local evidence found is at Indian Landing /
  Thornapple Lake, southeast of the present city: Barry County Parks
  states the Thornapple Band of Odawa established a village near
  Thornapple Lake in the early 19th century, served in the 1840s by a
  Methodist mission and school; four Native families purchased land there
  in 1848 and remained until removal to northern Michigan about 1855;
  villages stood in Hastings Township sections 24–25 in 1835, and a log
  schoolhouse was built at Native request in 1853
  (https://barrycountyparks.org/parks/hcp/history.html). The 1912 county
  history (Potter, *History of Barry County*) separately records Native
  villages/cornfields near Bristol Lake and Thornapple Lake/Indian
  Landing, and Potawatomi ("Pottawatamies") taking title to small parcels
  near Thornapple Lake when the federal government ordered removal west
  of the Mississippi in 1840
  (https://archive.org/stream/bad0847.0001.001.umich.edu/bad0847.0001.001.umich.edu_djvu.txt).
  **Limit:** no source found in this pass places a named Indigenous
  village on the Hastings townsite itself; do not label the downtown
  plat as a village site. Era layer should carry Indian Landing /
  Thornapple Band as its own labelled place, with the Ottawa/Odawa
  spelling variant noted, and treat exact village footprints as
  unlocated here (no invented longhouse positions).
- **Town founding.** In 1836 Dibble, Kingsbury and Kendall bought 480
  acres along the Thornapple River from Detroit banker Eurotas P.
  Hastings for $3,000 and platted streets/lots; water-powered gristmills
  and sawmills were built along Fall Creek (not, in the city source, on
  the Thornapple main stem); the state legislature designated Hastings
  county seat in 1843; village incorporation 1855 (pop. ~300); city
  incorporation 11 March 1871 (City of Hastings,
  https://www.hastingsmi.gov/about/about-hastings and
  https://www.hastingsmi.gov/history). Barry County itself was formed
  1829, formally organized 1839, named for U.S. Postmaster General
  William T. Barry (Library of Michigan county guide,
  https://www.michigan.gov/libraryofmichigan/public/michigan/county-guides/guides/barry).
  **Conflict flagged:** one courthouse source says Hastings was selected
  as county seat in 1839 when the county organized
  (https://courthouses.co/us-states/m/michigan/barry-county/), while the
  city and Wikipedia say designated by the legislature in 1843. Both are
  recorded; the label should use the 1843 designation with the 1839
  organization as a separate milestone, pending a primary legislative
  source.
- **Era notes (documented milestones only).** 1836 plat; 1839 county
  organized / post office established 14 Mar 1839 (secondary directory,
  https://www.avivadirectory.com/Regional/North-America/United-States/States/Michigan/Cities-Towns/Hastings/);
  1843 county-seat designation; 1851 first newspaper (*Barry County
  Pioneer*); 1852 first Union/Central school on its site and Barry
  County Fair established (at Prairieville, per fair sources below);
  1855 village; Civil War: 1,632 Barry County men served of a county
  population of 15,000 (city history); railroad: city says first train
  1869, Michigan marker/MDOT say Grand River Valley line completed /
  Hastings linked 1870 — **conflict flagged, do not pick silently**;
  1871 city; 1886 devastating downtown fire (courthouse spared);
  1892–93 courthouse construction (see H1); 1915 Hastings Manufacturing
  founded; 1923 Pennock Hospital opened; 1936 Charlton Park donation;
  1959 passenger rail ended; freight ended 1983 and no rail lines remain
  in Hastings (secondary depot history,
  https://www.detroit1701.org/Hastings%20Depot,%20MCR.html — note: URL
  as returned by search; verify before citing in shipped data);
  1963 Soldiers' monument moved to Tyden Park; 1990 fair moved to the
  present M-37 site; 2007 present library opened.

## Transit service existence (verified, not invented)

Barry County Transit exists and is **demand-response, door-to-door, with
no bus stops**: it serves all of Barry County Monday–Saturday, 1–2 days'
notice recommended, no walk-on passengers, office at 1216 W. State St.,
Hastings (agency FAQ, https://barrycountytransit.com/frequently-asked-questions/).
Federal NTD profile (2023) records it as Demand Response only, 64,144
annual unlinked trips (https://www.transit.dot.gov/sites/fta.dot.gov/files/transit_agency_profile_doc/2023/50355.pdf).
**Implication for the replica:** there are no fixed-route stops to model
in Hastings from this service; do not invent a GTFS stop layer for it.
Historic passenger rail ended 1959 (marker, H6); no Amtrak station in
Hastings was found in this pass — do not model one.

## Sanborn fire-insurance maps (Library of Congress)

Hastings Sanborn editions exist at LOC: 6 editions, 1884–1916, 40 scanned
pages — Nov 1884 (2 pp.), Jan 1891 (3), Jan 1896 (5), Oct 1900 (8),
Aug 1909 (9), May 1916 (13) — indexed at
https://onceonthisblock.com/maps/mi/hastings (secondary index of LOC
records) and the LOC Sanborn collection,
https://www.loc.gov/collections/sanborn-maps . Example LOC item:
May 1916 set, https://www.loc.gov/item/sanborn04036_006/ (as cited by
https://pasttrace.com/record/loc-sanborn-sheet-TWljaGlnYW4vZGF0YS9zYW5ib3JuMDQwMzZfMDA2XzYuanBn).
LOC states the online Sanborn collection is public domain / free to use
and reuse (same source). These are the bracketed-era footprint source for
downtown: a building drawn in 1884 was standing by 1884 — bracketed,
never an exact build year. Sheet-level reading was not done in this
pass; that is the next research step before any downtown row is dated.

---

## Candidates (ranked by recognizability)

### H1. Barry County Courthouse — bracketed
- Lat/lon: 42.64806, -85.29000 (Wikipedia/NRHP infobox coordinates,
  https://en.wikipedia.org/wiki/Barry_County_Courthouse); NPS spatial
  data via secondary atlas: 42.64822, -85.29004. Address 220 W. State St.
- Year: construction began 1892; completion disputed — Michigan marker
  says "completed in 1892" (https://www.hmdb.org/m.asp?m=150276), NPS
  significant dates 1892–93 (NRHP ref. 81000303,
  https://npgallery.nps.gov/AssetDetail/43c94813-161b-4657-9ee8-4ce98373a7f8),
  City of Hastings says built 1893, Wikipedia text says finished 1894.
  **Conflict flagged; tier bracketed, year_from = 1892 (start) only.**
- Basis: architect Albert E. French of Detroit; Michigan State Historic
  Site 1969, NRHP 3 Aug 1981; still in courthouse use. Earlier
  courthouses on the reserved site: 1842 (burned 1846), 1847/1849 frame
  replacement (year also varies by source).
- Roof form (documented): three-story red brick, central square tower,
  complex system of hip roofs (Wikipedia description following the NRHP
  nomination). Model hip + tower.
- Label basis: "Barry County Courthouse, built 1892–93 (sources vary on
  completion year), designed by Albert E. French; still serving as the
  county courthouse." Do not print a single completion year as settled.

### H2. Walldorff Building / Empire Block (downtown State St.) — bracketed
- Lat/lon: approx. 42.649, -85.288 (105 E. State St. per secondary
  listings; editor OSM-match required). Address itself varies by source
  (105 / 121 / 146 W./E. State) — **flagged**.
- Year: bracketed. Building history page: history starts 1866 when
  William Upjohn sold part of the "Empire Block"; one quoted version
  says brick construction started 1868; several secondary sources call
  it simply "the 1866 building"
  (https://www.walldorffbrewpub.com/top-100-best-local-pub-around-west-michigan).
  year_from = 1866 as earliest dated event, not proven completion.
- Basis: Goodyear & Barlow store / ballrooms in 1870s; Walldorff
  furniture & funeral business from 1893; brewpub since 2006 after
  renovation. This is the downtown commercial anchor; the wider State
  Street row should be dated building-by-building from Sanborn sheets,
  not given this building's date.
- Roof form: not documented here. Suggestion only: flat commercial.
- Label basis: "Empire Block / Walldorff Building — site sold 1866,
  brick block built from the late 1860s; furniture store, ballroom,
  and (since 2006) brewpub." Plain-text name only, no trade dress.

### H3. Methodist Episcopal Church (1860) / Thomas Jefferson Hall — documented
- Lat/lon: 42.64612, -85.28785 (marker position 42°38.767′N,
  85°17.271′W, https://www.hmdb.org/m.asp?m=199125); address given as
  300 / 328 S. Jefferson St. (varies — flagged).
- Year: 1860, documented (Michigan marker L1929): first Methodist
  Episcopal Society, oldest congregation in Hastings, erected this
  Greek Revival structure in 1860; sold 1912 to Odd Fellows/Rebekahs;
  Barry County Democratic Party acquired it 1987 as Thomas Jefferson Hall.
- Roof form: not documented in marker text. Greek Revival suggests a
  gable — suggestion only, verify from imagery in a later pass.
- Label basis: oldest-congregation 1860 church, later fraternal hall;
  the congregation's successor building is H4.

### H4. First United Methodist Church (1911) — documented
- Lat/lon: approx. 42.645, -85.289 (209 W. Green St., NW corner Green &
  Church; editor OSM-match required).
- Year: 1911, documented by marker H3 ("In 1911 the Methodists built a
  new church on the northwest corner of Green and Church Streets").
  A social-media architecture post says built 1910–1911, designed by
  William E. N. Hunter — weak source, recorded as a lead only.
- Roof form: not documented here (a dome/cupola is described in that
  weak post; do not model it on that basis alone).
- Label basis: 1911 successor to the 1860 Methodist Episcopal church.

### H5. Central Elementary School / Central School — documented
- Lat/lon: 42.64457, -85.29040 (marker 42°38.674′N, 85°17.424′W,
  https://www.hmdb.org/m.asp?m=216612); 509 S. Broadway.
- Year: 1931, documented: dedicated 5 Feb 1931, architect Warren S.
  Holmes of Lansing, 1,136-seat auditorium; third school on the site
  (1852 Union School, burned 1871; 1877 replacement, razed 1930, some
  bricks incorporated — one transcription reads "Bucks," an OCR error
  for bricks; flagged, not quoted in labels).
- Roof form: not documented here. Suggestion only: flat/hip school block.
- Label basis: "Central School (1931), third school on this site since
  1852; its auditorium was built to serve the whole community."

### H6. Michigan Central Railroad Depot — documented
- Lat/lon: 42.649580, -85.289839 (NYC historical society depot list GPS,
  https://www.nycshs.org/_files/ugd/c2dc1b_a8ca73ee6c3a4a329fb1a6b6edb98d66.pdf);
  222/232 W. Apple St. (number varies — flagged).
- Year: 1922, documented (Michigan marker L285,
  https://www.hmdb.org/m.asp?m=216359): Grand River Valley Railroad
  linked Hastings with Jackson/Grand Rapids in 1870, leased by Michigan
  Central same year; first station on this site 1882; present brick
  structure 1922 with Rotary Club aid; passenger service ended 1959;
  privately purchased 1968, now law offices. One low-quality site claims
  "built 1888" — rejected as unsupported against the marker, recorded
  here so it is not re-imported.
- Roof form: not documented here. Suggestion only: hip depot roof.
- Label basis: 1922 brick depot on the 1882 station site; rail era
  1870–1959 passenger, freight to 1983 (secondary).

### H7. Pennock Hospital (Corewell Health Pennock Hospital) — documented
- Lat/lon: approx. 42.642, -85.291 (W. Green St. campus; editor
  OSM-match required).
- Year: 1923, documented opening: $20,000 bequest by Eben/Ebenezer and
  Elvira Pennock (1913) plus community contributions; opened 1923
  (30 Aug 1923 per hospital-history summary,
  https://www.hospitalsdata.com/usa/pennock-hospital-hasting.html;
  100th anniversary 2023, Corewell newsroom,
  https://newsroom.corewellhealth.org/2023-09-18-Corewell-Health-Pennock-Hospital-Commemorates-Century-of-Care-With-Time-Capsule-Ceremony).
  Earlier Hastings hospital 1916 in houses is a predecessor, not this
  building. **Caveat:** campus has major later additions (e.g. 1950/51,
  1970 physician center, 2018 surgical center); year_from is the
  institution/site opening, massing is modern — same convention as the
  Kalamazoo Air Zoo entry.
- Roof form: not documented here. Suggestion only: flat.
- Label basis: "Pennock Hospital opened 1923 from the Pennock bequest
  and community giving; Barry County's hospital ever since."

### H8. Hastings High School (current) — documented
- Lat/lon: approx. 42.641, -85.297 (520 W. South St.; editor OSM-match).
- Year: 1970, documented: students began classes 3 Sep 1970
  (https://en.wikipedia.org/wiki/Hastings_High_School_(Michigan),
  following district sources; first graduating class 1877).
- Roof form: not documented. Suggestion only: flat.
- Label basis: current high school, opened 1970; predecessor is H9.

### H9. Hastings Middle School / former Hastings High School — bracketed
- Lat/lon: approx. 42.645, -85.292 (232 W. Grand St.; editor OSM-match).
- Year: bracketed. District history via Wikipedia: new high school
  built 1917, architect E. Leroy of Kalamazoo, gymnasium added 1955
  (https://en.wikipedia.org/wiki/Hastings_Area_School_System); City of
  Hastings history says "new school buildings went up in 1916."
  **1916 vs 1917 conflict flagged**; year_from = 1917 (district) with
  the conflict in the basis, or editor may set 1916 — not both silently.
  High school here 1917–1970, now middle school.
- Roof form: not documented. Suggestion only: flat/hip.
- Label basis: "High school 1917–1970 (city history dates the school
  building campaign to 1916), now the middle school."

### H10. Hastings Public Library (current) — documented
- Lat/lon: 42.64899, -85.28514 (place listing for 227 E. State St. via
  https://www.hastingspubliclibrary.org/ search record; corroborated
  42.64905, -85.28506 by event listings).
- Year: 2007, documented: "green, LEED certified building opened in
  2007" (library, https://www.hastingspubliclibrary.org/about-us/library-overview);
  Barry County History Portal: Women's Club reading room 1896, public
  in the high school 1917/18, old post office 1965, purpose-built
  building 2007 (https://www.barrycountyhistoryportal.org/exhibits/show/hpl_125th_anniversary/hpl_homes).
  Note the portal timeline also says 1893 in one heading vs 1896
  elsewhere — founding-year conflict flagged; building year unaffected.
- Roof form: not documented here. Suggestion only: flat/low-slope.
- Label basis: "Hastings Public Library, opened 2007; library service
  traces to the Women's Club reading room of the 1890s."

### H11. Historic Charlton Park — Irving D. Charlton Memorial Museum — documented
- Lat/lon: approx. 42.619, -85.206 (2545 S. Charlton Park Rd.; place
  listing 42.618799, -85.206076; OSM park centroid differs,
  42.62078, -85.20247 via Mapcarta — park is 310 acres, anchor on the
  museum building footprint, not the park centroid).
- Year: museum building 1950, documented: park established 1936 by
  Irving Delos Charlton's donation of 210 acres to Barry County; stone
  museum construction began 1944, completed 1950, first building erected
  at the park (Barry County Parks,
  https://barrycountyparks.org/parks/hcp/village_museum.html).
  Public opening of the museum is also dated Aug 1948 in the park
  chronology (before completion) — flagged; year_from = 1950 completion.
- **Replica caution (era law):** the ~25 village buildings were moved
  from across Barry County (first, the Blacksmith Shop, opened 1970).
  They must appear in the replica only from their move dates at this
  site, never as an 1800s village standing here in early eras; their
  original sites are separate records. Anchor candidate is the museum.
- Roof form: not documented here. Suggestion only: gable stone museum.
- Label basis: "Charlton Park, donated 1936 on the Indian Landing site;
  stone museum completed 1950; village buildings relocated here from
  1970 onward."

### H12. Barry Expo Center / Barry County Fairgrounds (present site) — documented
- Lat/lon: approx. 42.677, -85.395 (1350 N. M-37 Hwy; listings vary
  42.6764–42.6786, -85.3922 to -85.3963 across the 160-acre grounds —
  anchor on a main barn/expo building, not the grounds centroid).
- Year: present site 1990, documented: fair established 1852 (started
  in Prairieville, moved to Hastings 1858/59 — sources differ by a year,
  flagged), long held on W. State St. near S. Market St. through 1989,
  moved 1990 to the present 160-acre M-37 home
  (https://hastingsbanner.com/articles/viewpoints/barry-county-fair-moves-beyond-downtown-hastings/).
  **Era rule:** pre-1990 fair belongs at the old W. State St. grounds
  (separate era record, footprint from the 1873 map/Sanborn), not here.
- Roof form: not documented. Suggestion only: gable barns / flat expo hall.
- Label basis: "Barry County Fair, since 1852; at this M-37 site since
  1990, after ~130 years near downtown."

### H13. M-43 (Broadway) Thornapple River Bridge — documented
- Lat/lon: approx. 42.651, -85.288 (Broadway/M-43 crossing north of
  downtown; editor to take from road geometry, not this anchor).
- Year: 1963, documented in National Bridge Inventory-derived listings:
  M-43 over Thornapple River in Hastings, built 1963, 179–180 ft,
  steel stringer/girder; predecessor open-spandrel arch built 1922,
  replaced 1963 (https://usbridges.org/states/michigan/barry-county and
  https://historicbridges.org/b_h_fipsm.php?bsearch=26015). NBI is the
  primary record; these are secondary renderings of it — editor should
  cite FHWA NBI directly when shipping.
- Roof form: n/a (bridge). Era rule: 1922 arch before 1963, earlier
  crossings unresearched here.
- Label basis: "Broadway bridge, 1963, replacing the 1922 arch bridge
  over the Thornapple."

### H14. Michigan Avenue Thornapple River Bridge — documented
- Lat/lon: approx. 42.650, -85.283 (Michigan Ave. crossing; editor to
  take from road geometry).
- Year: 2012, documented in NBI-derived listings: Michigan Ave. over
  Thornapple River in Hastings, built 2012, 103 ft box-beam
  (https://usbridges.org/states/michigan/barry-county). Predecessor
  bridge dates not established in this pass — do not back-date this
  structure; earlier crossing is an open research item (Sanborn 1884+
  sheets should show it).
- Roof form: n/a (bridge).
- Label basis: "Michigan Avenue bridge, 2012, over the Thornapple River."

### H15. Old U.S. Post Office / former library / Tyden Center (Cabinet Building) — bracketed
- Lat/lon: approx. 42.647, -85.289 (121 S. Church St. / Court St. corner;
  editor OSM-match required).
- Year: bracketed, year_from null: building existed as the post office
  before the city bought it for the library (council approval
  25 Nov 1963; library there 1965–2007, History Portal H10 source);
  renovated as county Cabinet Building / Tyden Center, reopened 2017
  (https://wbch.com/news/archives/2017-02). No source in this pass
  states its construction year — Sanborn 1916 sheet and postal records
  are the next step. Do not assign a New Deal-era date by style.
- Roof form: not documented here.
- Label basis: "Former post office, Hastings library 1965–2007, now
  county offices; construction year under research."

### H16. Hastings Manufacturing Company plant — estimated
- Lat/lon: approx. 42.652, -85.285 (325 N. Hanover St.; editor OSM-match).
- Year: estimated, year_from null: company founded/incorporated 1915 in
  Hastings by Aben Johnson, piston rings from 1923, foundry built 1957
  (company history, https://www.encyclopedia.com/books/politics-and-business-magazines/hastings-manufacturing-company).
  No source here dates the standing plant buildings; 1915 is the company
  founding, not a building year — never blend the two.
- Roof form: not documented. Suggestion only: flat/mill industrial.
- Label basis: "Hastings Manufacturing, founded 1915, piston-ring maker
  since 1923; plant building dates under research." Plain-text name only.

---

## The cut — notable candidates excluded, and why

- **Soldiers' and Sailors' Monument, Tyden Park** — statue/point feature,
  not a building footprint; recommend an era-layer point marker. Dates
  conflict (1887 / erected 1889 / 1896 origins in different sources;
  moved from State & Broadway to Tyden Park 1963; 100-ton, 42-ft, Union
  soldier; city history https://www.hastingsmi.gov/history). Resolve
  from the monument association record before labelling a year.
- **Daniel Striker House (321 S. Jefferson, NRHP 1972, mid-1880s Queen
  Anne) and Shriner–Ketcham House (327 Shriner St., NRHP 1987,
  significant years 1901/1932)** — National Register houses, but private
  homes; excluded under the no-private-homes rule (exterior archetype
  treatment only, no bespoke hero/interior). NPS records:
  https://npgallery.nps.gov/AssetDetail/7a33c42b-5bf2-4fa2-a60c-cb136b61817a
  and https://npgallery.nps.gov/AssetDetail/NRIS/87000186 . Note: these
  plus the courthouse are Hastings' only three NRHP listings found; **no
  downtown historic district listing was found** — claims of one in
  travel content are unsupported here.
- **Charlton Park village buildings as early-era structures** — moved/
  reassembled fabric; era-faking risk (see H11). Model from move dates.
- **Fall Creek gristmills/sawmills and Hastings Roller Mill** — real and
  central to early Hastings (upper/lower mills on Fall Creek, dams at
  Hanover/Grand and Court St.; three-story roller mill at Apple St. &
  Michigan Ave., later a city parking lot), but demolished and undated
  in sources found; era-note / ghost-layer material pending Sanborn and
  Banner research, not standing landmarks
  (https://issuhub.com/view/index?id=43064&pageIndex=7 — weak host,
  re-verify against the Banner archive before citing).
- **Thornapple River dam at Hastings** — no Hastings main-stem dam was
  verified in this pass (documented dams are at Middleville, Nashville,
  Cascade, Ada, and the McCann Rd. millrace/power site between Hastings
  and Middleville; McCann Road Bridge, built 1892, replaced 1987, HAER
  documented, http://blockbefore.com/mi/structure-mi0191.html). Do not
  model a Hastings dam without a primary source. McCann bridge itself
  is outside the city slice; candidate only if the bbox reaches Irving.
- **St. Rose of Lima Catholic Church / Emmanuel Episcopal Church** —
  plausible candidates (stone Catholic church reported built 1911–12
  after a 1909 fire; Emmanuel reported constructed 1890–91), but the
  only sources found were social-media posts; cut until a parish,
  diocesan, marker, or newspaper source is in hand. Same for Fox
  Memorial Church, named in travel content without dates.
- **Hastings City Hall / fire barn (1896–97, State & Broadway)** —
  demolished (fire department moved to 110 E. Mill St. 6 Nov 1968;
  building torn down after 1967); ghost/era-layer candidate, not a
  standing landmark (https://hastingsbanner.com/articles/viewpoints/hastings-city-hall-and-fire-barn-mark-a-proud-era-of-civic-service/).
  Present City Hall building year was not established in this pass.
- **Old W. State St. fairgrounds** — era-layer site (1858/59–1989), not a
  standing building; footprint research via 1873 map/Sanborn (see H12).
- **Water towers (reported 1948/1949), fish hatchery, Hastings Table
  Company, Barry Hotel** — named in secondary/travel sources without
  verifiable building dates or standing-fabric confirmation in this
  pass; leads only.

## Open research items for the editor

1. Read Sanborn sheets (1884–1916) for downtown row dates, the Michigan
   Ave. predecessor bridge, Fall Creek mills, and H15 post office.
2. Resolve courthouse completion (1892/1893/1894) from NRHP nomination /
   county records; resolve railroad arrival (1869 vs 1870) and county-
   seat designation (1839 vs 1843) from primary sources.
3. Parish/diocesan sources for St. Rose and Emmanuel; present City Hall
   building year; Hastings Manufacturing plant building dates.
4. Replace every approx. coordinate with the matched OSM footprint
   centroid; confirm H2/H6 street numbers on the ground/OSM.
5. Indigenous era layer: consult tribal historic preservation sources
   for Thornapple Band / Indian Landing labelling before publishing
   that layer (CONTRIBUTING.md research-ethics section).

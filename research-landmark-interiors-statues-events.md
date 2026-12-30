# Landmark interiors, statues/monuments, and historical events — research candidates

Michigan Time Machine, Delton/Prairieville/Banfield/Plainwell + Kalamazoo
County + Battle Creek region (bbox lon -85.78..-85.12, lat 42.05..42.58).
Research pass 2026-12-28. Rules: CONTRIBUTING v1.3.0 as summarised in
`AGENTS.md` — academic standards, primary sources first, confidence tiers
documented / bracketed / estimated never blended, rights per item,
private-home interiors never address-identifiable, personal data never
shipped, nothing to museums, Port Huron read-only, no accounts, no purchases.
Landmark names checked against `site/data/landmarks.json` (48 landmarks,
counted 2026-12-28). No other file was edited; nothing was deployed.

## Method, evidence grades, and what "ship-ready" means here

- **V = verified**: page opened and read in this pass.
- **S = search-snippet only**: fact seen in a search result, page not opened.
  Snippet-only facts are candidates, not publishable text, until the source
  is opened and checked (peer-review gate).
- **Ship-ready** below means: a factual label / POI and an original-geometry
  model built from documented description can ship without reproducing any
  photograph, plan, or artwork. It does **not** mean a photo or plan can ship.
- **Gated** means even that step needs a named permission, a rights check,
  or a verification step first. The gate is named per row.
- Photographs/plans are gated per item in every case except where a
  public-domain basis is verified for that specific item. Two rights
  statements found verbatim (both S, to be re-read before reliance):
  - Library of Congress, HABS/HAER/HALS rights page: "Material in these
    collections is generally considered to be in the public domain" and
    "The original measured drawings and most of the photographs and data
    pages in HABS/HAER/HALS were created for the U.S. Government and are
    considered to be in the public domain. However, occasionally material
    from a historical society or other source is included… it may be
    necessary to receive permission from the owner of such material before
    it can be published."
    https://wwws.loc.gov/rr/print/res/114_habs.html (accessed 2026-12-28)
  - National Park Service, National Register content/copyright page: "This
    website includes both Government content that is in the public domain;
    as well as resources such as photographs… contributed or licensed by
    third parties that may be protected by copyright… Transmission or
    reproduction of protected items beyond that allowed by [fair use]…
    requires the written permission of the copyright owners."
    https://home.nps.gov/subjects/nationalregister/national-register-content-and-copyright.htm
    (accessed 2026-12-28)
  - Kalamazoo Public Library local-history photographs (e.g. P-30, P-901,
    P-1123): no reproduction licence was found in this pass. Treat as
    rights-unknown; permission gate. KPL is a credible secondary source for
    facts, not a rights clearance for its images.
- Sculpture geometry: a documented label/POI is ship-ready; a faithful
  3D reproduction of a sculptor's work is a separate rights question,
  gated for every in-copyright work below and unverified for the rest.
  No statue model should ship on this file alone.
- Excluded by rule, not counted: Henderson Castle and any other private
  home/inn interior; the HABS-recorded John W. O'Conner House, Kalamazoo
  (HABS MI-406, private house — interior description exists in the federal
  survey but the private-home rule bars address-identifiable use);
  Gilmore Car Museum / Air Zoo collection interiors (private museum
  collections, permission + object rights, not researched here).

## Counts (exact, this pass)

| Class | Candidates | Ship-ready (label/POI + original geometry) | Gated |
|---|---|---|---|
| 1. Landmark interiors | 12 | 9 | 3 |
| 2. Statues / monuments | 12 | 9 | 3 |
| 3. Historical events | 20 | 18 | 2 |
| **Total** | **44** | **36** | **8** |

Photo/plan reproduction is additionally gated per item in all three
classes except verified public-domain HABS items (see §1, rows 1–2).

---

## 1. Landmark interiors — public buildings with published description/plans/photos

| # | Building (town, era) | Documented interior evidence | Source (grade) | Rights | Ship vs gate |
|---|---|---|---|---|---|
| 1 | Heritage Hall / East Hall, WMU (Kalamazoo, 1905; in landmarks.json) | HABS MI-448-A written record: three linked components (Administration, classroom/gymnasium, Training School), formal east entrance/portico, stairs | LOC HABS via transcription, S: http://blockbefore.com/mi/structure-mi0740.html ; LOC data PDF named there: https://tile.loc.gov/storage-services/master/pnp/habshaer/mi/mi0700/mi0740/data/mi0740data.pdf (accessed 2026-12-28) | HABS generally public domain per LOC statement above; per-item credit-line check still required | **Ship-ready** label + model from HABS text; HABS photo/drawing ship only after per-item check |
| 2 | North Hall, WMU (Kalamazoo, library; demolished 2013 per S sources — era layer only) | HABS MI-448-B: originally main library, two-storey reading room, monumental fireplace on north wall, entry lobby/corridor detailing; c.154×93 ft | S: http://blockbefore.com/mi/structure-mi0741.html ; LOC PDF https://tile.loc.gov/storage-services/master/pnp/habshaer/mi/mi0700/mi0741/data/mi0741data.pdf (accessed 2026-12-28) | As row 1 | **Ship-ready** for pre-2013 eras only; must not appear in present-day layer |
| 3 | Michigan Central Depot / Kalamazoo Transportation Center (Kalamazoo, 1887; landmarks.json) | Main building 73×40 ft, separate men's/women's waiting rooms, ladies' restroom, ticket office, conductors' room upstairs; terrazzo lobby floor, 1920s Art Deco benches, original fireplaces | Great American Stations (Amtrak), **V**: https://www.greatamericanstations.org/stations/kalamazoo-mi-kal/ ; NRHP record 75000949, listed 1975, S: https://npgallery.nps.gov/AssetDetail/88b048ea-282b-4737-80aa-29e17d0fabe5 (accessed 2026-12-28) | Facts ship; NRHP nomination photos third-party-risk per NPS statement | **Ship-ready** label + waiting-room model; photo gate: per-photo rights |
| 4 | Battle Creek City Hall (1913–14; landmarks.json) | NRHP nomination description (via S): central lobbies each floor, broad corridors, end staircases + U-shaped stair, coloured-glass stair windows, terrazzo/wood floors; marker text (S): marble wainscoting, cherry trim, terrazzo, stained glass replaced 2019 | NPS NPGallery 84001377, S: https://npgallery.nps.gov/AssetDetail/ba66a311-58a4-44cc-99a0-d642e1793c7c (accessed 2026-12-28) | As row 3 | **Ship-ready** label + lobby/stair model; photo gate as row 3. Note 2019 window change for era accuracy |
| 5 | Kalamazoo City Hall (1931; landmarks.json) | Three-storey skylit atrium lobby, black/gold marble, siena travertine, aluminium fountains/rails/grilles; commission-chamber mural by Otto Stauffenberg | SAH Archipedia, **V**: https://sah-archipedia.org/buildings/MI-01-KZ2 ; KPL (interior photo P-30, c.1931–39), S: https://www.kpl.gov/local-history/kalamazoo-history/government-kalamazoo-history/corporation-hall-city-hall/ (accessed 2026-12-28) | SAH text = facts only; KPL photo rights unknown; mural is artwork — reproduction gated | **Ship-ready** label + atrium model (original geometry, no mural copy); photo/mural gate: KPL + artist-estate check |
| 6 | Kalamazoo County Building / Michigan Avenue Courthouse (1936–37; landmarks.json) | Marble hallways/lobbies, brass grills, light fixtures (marker, S); Parducci reliefs of Justice/Law/Vigilance (exterior) | SAH Archipedia (in City Hall entry), **V**: https://sah-archipedia.org/buildings/MI-01-KZ2 ; HMdb marker, S: https://www.hmdb.org/m.asp?m=204113 (accessed 2026-12-28) | Facts ship; no interior photo/plan located | **Ship-ready** label only; interior model **bracketed** (lobby materials documented, plan not) — do not invent courtroom layout |
| 7 | Willard Library (Battle Creek, opened 27 Apr 1905; landmarks.json) | 1913 county history (S): formally opened 27 April 1905, architect J. C. Llewellyn of Chicago; later additions 1937/1969 (S, conflicting detail) | S: https://ldsgenealogy.com/MI/books/History-of-Calhoun-county-Michigan-a-narrative-account-of-its-historical-progress-its-people-and-its-principal-interests-Volume-I-part-41.htm ; library's own about page, S: https://willardlibrary.org/about-the-library/ (accessed 2026-12-28) | 1913 text/photo public domain by date (verify edition); modern photos rights unknown | **Ship-ready** label; interior model gated on opening the 1913 source + addition chronology check |
| 8 | Chenery Auditorium, Old Central High School (Kalamazoo, dedicated 1924; landmarks.json) | Completed 1924, seated close to 3,000 (KPL, S) / 2,700 with dual balconies (S); renovations 1960, 1997, 2010 reducing seats to 1,550 | KPL, S: https://www.kpl.gov/local-history/kalamazoo-history/kps/kalamazoo-central-high-school-2/ ; KPS procedures (owner/operator, capacity), S: https://chenery.kalamazoopublicschools.com/about-us/chenery-procedures (accessed 2026-12-28) | Facts ship; seat-count conflict must be shown, not blended; photos rights unknown | **Ship-ready** label with both seat figures attributed; auditorium model bracketed by era (1924 vs 2010 layouts differ) |
| 9 | Stetson Chapel, Kalamazoo College (built 1931, dedicated Founders Day 1932; landmarks.json) | Two aisles, pews, north/south windows, long chancel, semicircular window bank, seats 550 incl. balcony; bells installed 1984; organ replaced 1988 | College music dept, S: https://music.kzoo.edu/resources/facilities-2/ ; college history, S: https://www.kzoo.edu/about/history/ (accessed 2026-12-28) | Facts ship; college photos rights unknown | **Ship-ready** label + chapel-volume model; photo gate: college permission |
| 10 | Kalamazoo State Theatre (1927; landmarks.json) | Atmospheric Spanish-courtyard auditorium, Eberson design, Barton organ, 1,300 seats originally; NRHP-listed 17 Nov 2021; closed Nov 2024, sale/renovation reported (S) | MEDC/SHPO release, S: https://www.michiganbusiness.org/press-releases/2021/12/whitmer-announces-kalamazoo-state-theatre-national-register-of-historic-places/ ; KPL, S: https://www.kpl.gov/local-history/kalamazoo-history/arts-entertainment/state-theatre/ (accessed 2026-12-28) | Interior photo credited to theatre/Hinman Co. on KPL page — private owner rights; current ownership in flux (S) | **Gated**: label facts are documented, but interior model/photo needs current-owner permission + NRHP nomination retrieval. Do not ship interior on KPL photo |
| 11 | Bernard Historical Museum (Delton, 1937 hospital, museum from 1962; landmarks.json) | Public museum in former small hospital; no published plan/interior documentation found this pass | landmarks.json basis only; no web source opened | Museum/collection rights unknown | **Gated**: museum permission + documented interior source required. Small-town priority if permission obtained — Delton has no other interior candidate |
| 12 | Kimball House Museum (Battle Creek, 1886 house, now museum; landmarks.json) | Public museum incl. Sojourner Truth material (landmarks.json basis); no plan/interior source opened this pass | landmarks.json basis only | Museum/collection rights unknown; former private house — public-museum use only, no residential-era floorplan without museum documentation | **Gated**: museum permission + documented source required |

Not counted, named for the queue: Battle Creek Tabernacle (1926),
W.K. Kellogg Auditorium (1936), Miller Auditorium (1968), Kalamazoo
Institute of Arts (1961), Plainwell Michigan Paper Co. mill / City Hall
(1887/2014), Ransom District Library, Delton District Library — all in
landmarks.json, none with interior documentation verified this pass.
Plainwell/Delton/Prairieville/Banfield have **zero** ship-ready interiors;
that is a coverage gap, not evidence none exist.

## 2. Statues and monuments documented in region

Location is town/POI level only. "Ship-ready" = label/POI; faithful
sculpture geometry is rights-gated in every row (see Method).

| # | Work (town/POI) | Sculptor / date / dedication | Source (grade) | Status |
|---|---|---|---|---|
| 1 | "The Hiker" (Bronson Park NE corner, Kalamazoo) | Theo Alice Ruggles Kitson, bronze 1923; Spanish–American War / Boxer Rebellion / Philippine–American War; placard text transcribed | KPL Public Sculpture, **V**: https://www.kpl.gov/local-history/kalamazoo-history/arts-entertainment/public-sculpture/ (accessed 2026-12-28) | **Ship-ready** label/POI |
| 2 | U.S.S. Maine Memorial Tablet (Bronson Park, Kalamazoo) | Charles Keck, bronze cast from Maine metal, 1913 | KPL, **V**: same URL as row 1 | **Ship-ready** label/POI |
| 3 | Fountain of the Pioneers (Bronson Park, Kalamazoo) | Alfonso Iannelli (spelled Ianelli by KPL), concrete 1939, dedicated 6 June 1940 (S); removed Apr 2018, NRHP-delisted 2019 (S) | KPL, **V** for artist/date/removal: same URL as row 1; KPL fountain history, S: https://www.kpl.gov/local-history/kalamazoo-history/parks/fountain-of-the-pioneers/ (accessed 2026-12-28) | **Ship-ready** as era-layer item 1940–2018 only, with removal/controversy label; never in present layer. Indigenous-representation sensitivity: label must carry documented controversy, not just form |
| 4 | "When Justice and Mercy Prevail, Children May Safely Play" (Bronson Park, Kalamazoo) | Kirk Newman, bronze 1976; removed 2018 during park renovation (relocation reported S, current site unverified) | KPL, **V**: same URL as row 1 | **Ship-ready** era-layer 1976–2018; present-day location **unverified** — do not place in current layer |
| 5 | Statue of Martin Luther King, Jr. (MLK Jr. Memorial Park, Kalamazoo) | Lisa Reinertson, concrete/bronze 1989; base inscriptions transcribed | KPL, **V**: same URL as row 1; sculptor's own page, S: https://www.lisareinertson.com/Portraits/Martin-Luther-King-Kalamazoo/2 (accessed 2026-12-28) | **Ship-ready** label/POI; living-artist geometry gate is absolute |
| 6 | Abraham Lincoln statue (Bronson Park, Kalamazoo) | William (Bill) Wolfe; unveiled/dedicated 27 Aug 2023, anniversary of 1856 speech | Kalamazoo Lincoln Institute, S: https://kalamazoolincolninstitute.org/ and https://kalamazoolincolninstitute.org/faqs (accessed 2026-12-28) | **Ship-ready** label/POI (snippet-grade; open institute page before publish) |
| 7 | Civil War Soldiers Monument (Riverside Cemetery, Kalamazoo) | Artist unknown, granite; dedicated 22 Sept 1901 | KPL, **V**: same URL as row 1 | **Ship-ready** label/POI; cemetery placement — POI only, no grave-level data |
| 8 | Sojourner Truth Monument (Monument Park, Battle Creek) | Tina Allen, 12-ft bronze, unveiled 25 Sept 1999 | Congressional Record 24 Sept 1999, **V**: https://www.congress.gov/congressional-record/volume-145/issue-126/extensions-of-remarks-section/article/E1959-2 (accessed 2026-12-28) | **Ship-ready** label/POI — strongest-documented statue in region |
| 9 | Underground Railroad Memorial (downtown Battle Creek, near Kellogg House) | Ed Dwight, bronze 28×14 ft, commissioned by W.K. Kellogg Foundation; dedicated 24 Oct 1993 (S) vs "installed 1994" (S) — **conflict, unverified** | S: https://wanderwomenproject.com/places/united-states/michigan/ ; S: https://www.freep.com/story/news/local/michigan/2026/01/31/black-history-month-2026-michigan/88377806007/ (accessed 2026-12-28) | **SHIPPED v0.8.3 (2026-12-28)**: plaque dated 1993 + WMU/Clio installed Oct 1993 wins eraFrom 1993; 1994 catalogue claims preserved in label text; NPS Network to Freedom 2024 Hussey station cited |
| 10 | C.W. Post statue (Monument Park, Battle Creek) | Dedicated May 1917 (S); sculptor Johannes Sophus Gelert per 1919–20 biographical volume (S, single source) | S: https://akama.com/company/Sojourner_Truthorg_ab0512677212.html (mirror of Sojourner Truth Institute text, weak); S: https://ldsgenealogy.com/NJ/books/New-Jerseys-first-citizens-and-state-guide-Vol-II-1919-1920-part-23.htm (accessed 2026-12-28) | **Gated**: sculptor attribution snippet-only; verify in Heritage Battle Creek / Willard Library before naming sculptor in shipped label |
| 11 | Stone History Tower (Monument Park, Battle Creek) | James H. Brown; ground broken 1933 (S) vs construction begun 1935 (S) — **conflict**; historic stones/memorabilia embedded | S: same akama.com mirror as row 10; S: https://fliphtml5.com/ogzsg/dhye/HERITAGE_BATTLE_CREEK_FALL_1997/ (accessed 2026-12-28) | **Gated**: date conflict + embedded-object provenance; label only after Heritage Battle Creek article (fall 1991, cited S) is read |
| 12 | Greater Plainwell Veterans Memorial (Sherwood Park, Plainwell) | Dedicated 11 Nov 2009 (Veterans Day); sculptor/designer not found | S: https://www.awesomemitten.com/veterans-day-in-michigan/ ; S (Friends of GPVM form, PDF): https://img1.wsimg.com/blobby/go/205f248f-9623-4b2f-ac8c-726abfea978f/downloads/aa2d9c43-7f5c-442f-ad00-d4ac09911653/GPVM%20Brick%20Purchase%20Form.pdf?ver=1731983051310 (accessed 2026-12-28) | **Ship-ready** label/POI with dedication date only; no sculptor claim. Personal-data rule: do **not** ship paver/brick names |

Unverified, not counted: any Delton, Prairieville, or Banfield statue/
memorial (none documented this pass; Prairieville Cemetery Memorial Day
service is an event, not a documented monument); WMU "Bronco" by Veryl
Goodnight, bronze 1997 (KPL, V, same URL as row 1 — documented, held out
of the count only to keep the class to civic monuments; it is a valid
13th candidate if campus sculpture is in scope).

## 3. Historical events for an event layer

Date precision and location precision are stated per row; confidence is
documented unless marked bracketed. Era suitability = the event can anchor
a dated layer/POI without inventing geometry.

| # | Event | Date (precision) | Location precision | Source (grade) | Tier / status |
|---|---|---|---|---|---|
| 1 | Village of Bronson (later Kalamazoo) plat recorded | 12 Mar 1831 (day) | Townsite | S: https://www.greatamericanstations.org/stations/kalamazoo-mi-kal/ (also V-read for depot, §1 row 3) | Documented, **ship-ready** |
| 2 | Bronson renamed Kalamazoo; village incorporation act | Act approved 2 Mar 1836, effective 31 Mar (S); village act 1838 (S) | Town | S: https://projectscroll.com/news/how-kalamazoo-got-its-name/ ; KPL frieze list, S: https://www.kpl.gov/local-history/kalamazoo-history/government-kalamazoo-history/corporation-hall-city-hall/ (accessed 2026-12-28) | Documented, **ship-ready**; note 1883 act / 1884 city officers distinction if cityhood is used |
| 3 | Battle Creek settlement / village / city | Settled 1831, village 1850, city 1859 (year) | Town, confluence of Kalamazoo River + Battle Creek | SAH Archipedia, S: https://sah-archipedia.org/essays/MI-01-0001-0003-0005-0001 ; city history, S: http://www.battlecreekmi.gov/377/History (accessed 2026-12-28) | Documented, **ship-ready**; "settled 1831" must not erase prior Potawatomi presence (see §4) |
| 4 | Michigan Central Railroad completed to Battle Creek | Dec 1845 (month) | Town / rail line | 1913 Calhoun County history via S: https://ldsgenealogy.com/MI/books/History-of-Calhoun-county-Michigan-a-narrative-account-of-its-historical-progress-its-people-and-its-principal-interests-Volume-I-part-39.htm (accessed 2026-12-28) | Documented, **ship-ready** |
| 5 | Steam railway reaches Kalamazoo | 1846 (year) | Town / depot site area | KPL City Hall frieze list, S: same KPL URL as row 2 | Documented, **ship-ready** at year precision only |
| 6 | Abraham Lincoln's Bronson Park speech (only Michigan address, per KPL) | 27 Aug 1856 (day) | POI: Bronson Park | KPL, S: https://www.kpl.gov/local-history/kalamazoo-history/general/abraham-lincolns-speech-in-bronson-park/ ; journal article, S: https://quod.lib.umich.edu/cgi/p/pod/dod-idx/mechem-or-mack-how-a-one-word-correction-in-the-collected.pdf?c=jala;idno=2629860.0033.204;format=pdf (accessed 2026-12-28) | Documented, **ship-ready** — best POI event in region |
| 7 | Sojourner Truth settles in Harmonia/Battle Creek; dies in Battle Creek | Moved 1857 (year); died 26 Nov 1883 (day) | Town (Harmonia, then Battle Creek); burial Oak Hill Cemetery (POI) | NPS, S: https://www.nps.gov/people/sojourner-truth.htm ; Michigan Act 48 of 2005, S: https://www.legislature.mi.gov/documents/mcl/archive/2016/May/mcl-Act-48-of-2005.pdf (accessed 2026-12-28) | Documented, **ship-ready**; private-home rule: no house-level interior/address layer |
| 8 | Plainwell mill race dug, creating the island; village incorporated | Mill race 1856 (year); village act approved 26 Mar 1869 (day, S) | Town / river bend | NRHP multiple-property context, S: https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/64500272.pdf (accessed 2026-12-28) | Documented, **ship-ready**; mill race is landscape-changing — strong era-layer anchor |
| 9 | Railroads reach Plainwell (Lake Shore & Michigan Southern; Grand Rapids & Indiana) | 1868 and 1870 (year; Oct 1870 S) | Town junction | NRHP context, S: same NPS PDF as row 8 | Documented, **ship-ready** |
| 10 | Delton first postmaster / naming | 22 May 1877 (day, single weak source) | Hamlet | S: https://www.avivadirectory.com/Regional/North-America/United-States/States/Michigan/Cities-Towns/Delton/ (accessed 2026-12-28) | **Gated**: directory snippet only; verify in postal records / Barry County history before shipping. Delton's only dated founding candidate this pass |
| 11 | Upjohn Pill and Granule Co. founded, Kalamazoo | 1886 (year) | Town | Kalamazoo Valley Museum journal, S: https://kalamazoomuseum.org/images/museon/2006-Winter-MuseON.pdf (accessed 2026-12-28) | Documented, **ship-ready** |
| 12 | Michigan Paper Company production begins, Plainwell | Aug 1887 (month, landmarks.json basis) | POI: mill / present City Hall complex | landmarks.json (research-history s5, not re-opened this pass) | Documented per existing research, **ship-ready** pending citation carry-over |
| 13 | Battle Creek Sanitarium fire; rebuilt, dedicated | Fire 18 Feb 1902 (day); new building dedicated 31 May 1903 (S) | POI: sanitarium campus | Adventist encyclopedia, S: https://encyclopedia.adventist.org/article?id=89LQ&highlight=Kellogg, (accessed 2026-12-28) | Documented, **ship-ready**; one death reported (S) — label with care, no casualty names without primary source |
| 14 | Gibson Mandolin-Guitar Co. incorporated, Kalamazoo | 11 Oct 1902 (day, S) / 1902 (year, museum S) | Town; Parsons St plant from 1917 (S) | S: https://kalamazoomuseum.org/images/museon/2006-Winter-MuseON.pdf (accessed 2026-12-28) | Documented, **ship-ready** at year precision; day precision snippet-only |
| 15 | Western State Normal School authorised; Kalamazoo chosen; East Hall dedicated | Bill signed 27 May 1903; site chosen 28 Aug 1903; East Hall dedicated 23 Nov 1905 (days) | POI: Prospect Hill / Heritage Hall | WMU history, S: https://wmich.edu/education/about/1900-29 (accessed 2026-12-28) | Documented, **ship-ready** |
| 16 | Willard Library building formally opened | 27 Apr 1905 (day) | POI: library | 1913 county history, S: same ldsgenealogy URL as §1 row 7 | Documented, **ship-ready** |
| 17 | Battle Creek Toasted Corn Flake Company incorporated (W.K. Kellogg) | 19 Feb 1906 (day, S) | Town | S: https://encyclopedia.adventist.org/article?id=89LQ&highlight=Kellogg, (accessed 2026-12-28) | Documented, **ship-ready** (open source before publish; day precision is snippet-grade) |
| 18 | Kellogg factory fire | 4 July 1907 (day, single S source) | Town / factory | S: https://fasterthannormal.co/people/w-k-kellogg (accessed 2026-12-28) | **Gated**: weak secondary snippet; verify in contemporary newspaper/company history |
| 19 | Portage becomes a city | Vote 18 Feb 1963; formally incorporated 31 Dec 1963 (days) | Town | Congressional Record, S: https://www.congress.gov/congressional-record/volume-159/issue-23/extensions-of-remarks-section/article/E137-1 (accessed 2026-12-28) | Documented, **ship-ready**; corrects landmarks.json shorthand "incorporated Feb 1963" — Feb was the vote |
| 20 | Kalamazoo tornado (F3) | 13 May 1980, c.15:58–16:25 EDT (day + time); 5 dead, 79 injured (S) | Path: west of city through downtown to Comstock Twp, c.11 mi — path geometry needs NOAA source, not snippet | KPL, S: https://www.kpl.gov/local-history/kalamazoo-history/general/twister/ (accessed 2026-12-28) | Documented, **ship-ready** as dated event/POI; damage-path layer **gated** on NOAA/NWS Grand Rapids case study retrieval. Casualty names: do not ship |

Not counted, gaps named: Banfield post office 1880–1904 and Prairieville
post-office point (landmarks.json basis only, no dated event source opened
this pass); Kalamazoo floods, paper-mill strikes, Checker Motors arrival
(1922 vs 1923 conflict in snippets — do not use until resolved), Battle
Creek Adventist headquarters move, Gull Lake / Hickory Corners events,
1960s–70s urban renewal. No dates were invented for any of these.

## 4. Cross-cutting cautions

- **Indigenous history**: rows §3.1–3.3 use settler-founding language from
  sources. Shipped labels must not present 1829–1831 as the start of
  habitation; Potawatomi presence and treaty cessions (1821 Treaty of
  Chicago tract at Match-e-be-nash-she-wish is mentioned in one S source)
  need their own documented, reviewed treatment before any founding layer
  ships. This file does not supply it.
- **Conflicts preserved, not blended**: Chenery seat counts; Underground
  Railroad Memorial 1993 vs 1994; Stone History Tower 1933 vs 1935;
  Kalamazoo cityhood 1883 act vs 1884 officers; Portage Feb vote vs
  Dec incorporation; Kalamazoo City Hall 1931 dedication vs a marker's
  "built in 1933" (landmarks.json already flags this).
- **Era discipline**: Fountain of the Pioneers (1940–2018), Newman
  children (1976–2018), North Hall (to 2013), State Theatre closure
  (2024– ) must be era-bounded in any layer that uses them.
- **Snippet debt**: 36 ship-ready items are label-ready in substance, but
  most citations here are S-grade. Before publication each shipped label
  needs its source opened, quoted accurately, and peer-reviewed per
  CONTRIBUTING v1.3.0. V-grade items (§1 rows 3, 5, 6; §2 rows 1, 2, 4, 5,
  7, 8) can go first.

## 5. Top ship-ready candidates (recommended first slice)

1. Sojourner Truth Monument label/POI (§2.8, V-grade) + Lincoln speech
   event (§3.6) + Lincoln statue (§2.6): two documented POI anchors.
2. Michigan Central Depot waiting-room interior (§1.3, V-grade) and
   Kalamazoo City Hall atrium (§1.5, V-grade): original-geometry models,
   no photo reproduction.
3. HABS East Hall / North Hall interiors (§1.1–1.2): only candidates with
   a plausible public-domain photo/drawing path, after per-item check.
4. Plainwell mill race 1856 (§3.8) + rail arrivals 1868/1870 (§3.9):
   landscape era anchors for the small-town side of the region.
5. Kalamazoo tornado 13 May 1980 (§3.20) as dated event; path layer only
   after NOAA retrieval.

Gates summary: owner/museum permission (State Theatre, Bernard, Kimball);
verification conflicts (Underground Railroad Memorial, Stone History
Tower, C.W. Post sculptor); weak-source verification (Delton postmaster
1877, Kellogg factory fire 1907); per-item photo/plan rights everywhere
else; sculpture-geometry rights for all 12 statues/monuments.

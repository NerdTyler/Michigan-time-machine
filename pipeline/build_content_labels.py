#!/usr/bin/env python3
"""Append interiors/statues/events exhibit labels (v0.8.2) to labels.json.

Source: research-landmark-interiors-statues-events.md (44 candidates,
36 ship-ready, 8 gated). the maintainer approved shipping 2026-12-28. S-grade
snippet sources were opened and checked in this lane before publish
(2026-12-28); label text states only what those sources support.
Text labels only: no photo/plan/sculpture geometry (rights gated).
Placement anchors come from shipped landmarks/places/pois records;
offsets are estimated placement, labelled per entry.
Idempotent: entries with category in CATEGORIES are replaced.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'site/data'
labels_doc = json.loads((DATA / 'labels.json').read_text())
landmarks = {x['name']: x for x in json.loads((DATA / 'landmarks.json').read_text())}
places = {}
for x in json.loads((DATA / 'places.json').read_text()):
    places.setdefault(x['n'], x)
pois = json.loads((DATA / 'pois.json').read_text())

def lm(name, dz=55):
    x = landmarks[name]
    return round(x['x'], 1), round(x['z'] + dz, 1), f"Viewpoint {dz} m south of landmark anchor in site/data/landmarks.json ({name})."

def place(name):
    x = places[name]
    return round(x['x'], 1), round(x['z'], 1), f"Town-level anchor from site/data/places.json ({name}, {x['src_id']}); placement estimated, not a surveyed event site."

def poi(name, dx=0, dz=0, near=None):
    cands = [p for p in pois if p['n'] == name]
    if near:
        cands.sort(key=lambda p: (p['x'] - near[0]) ** 2 + (p['z'] - near[1]) ** 2)
    p = cands[0]
    return round(p['x'] + dx, 1), round(p['z'] + dz, 1), f"Anchor: {name} POI in site/data/pois.json ({p['src_id']}); offset ({dx}, {dz}) m is estimated placement within the site."

KZ = place('Kalamazoo'); BC = place('Battle Creek'); PW = place('Plainwell')
BRONSON = poi('Bronson Park'); MONUMENT = poi('Monument Park')
ACC = 'accessed 2026-12-28'
KPL_SCULPT = f"Kalamazoo Public Library, Public Sculpture, https://www.kpl.gov/local-history/kalamazoo-history/arts-entertainment/public-sculpture/ ({ACC})"

# id, category, title, era, year(travel), eraFrom, eraTo, anchor, text, sources
E = []
def add(cat, title, era, year, efrom, eto, anchor, text, sources):
    E.append(dict(id=re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-'),
                  category=cat, title=title, era=era, year=year,
                  eraFrom=efrom, eraTo=eto, anchor=anchor, text=text,
                  sources=sources))

# ---- 1. Landmark interiors (9) ----
add('interior', 'Heritage Hall / East Hall interior (WMU)', '1905 to today', 1905, 1905, 2026,
    lm('Heritage Hall / East Hall (Western Michigan University)'),
    "East Hall was the first educational building of Western State Normal School, now Western Michigan University. The federal HABS survey describes three linked components: the central Administration Building, a classroom wing and gymnasium to the north, and the Training School Building to the south. Inside the Administration Building, a central entry lobby with open stairs serves all floors, with wide double-loaded corridors flanked by classrooms and offices. The gymnasium was a largely open two-storey space with a raised running-track mezzanine; the Training School centred on an atrium. No survey photograph or drawing is reproduced here.",
    [f"HABS MI-448-A written record, Library of Congress, transcription at http://blockbefore.com/mi/structure-mi0740.html and LOC data PDF https://tile.loc.gov/storage-services/master/pnp/habshaer/mi/mi0700/mi0740/data/mi0740data.pdf ({ACC})"])
add('interior', 'North Hall interior (WMU, demolished)', 'to 2013', 1950, 1924, 2013,
    (round(landmarks['Heritage Hall / East Hall (Western Michigan University)']['x'] - 260, 1),
     round(landmarks['Heritage Hall / East Hall (Western Michigan University)']['z'] - 240, 1),
     "Estimated placement on the north edge of the Prospect Hill quadrangle near the Heritage Hall landmark anchor; North Hall is demolished and has no shipped footprint."),
    "North Hall, the third building on WMU's Prospect Hill, was built as the school's main library and served as such until a new library opened in 1958. The HABS survey describes a dramatic two-storey reading room with a monumental fireplace on its north wall, an entry lobby with limestone columns and a coffered plaster ceiling, and a marble stairway. Later alterations inserted an intermediate floor into the reading room. The building was demolished in 2013, so this label belongs to earlier eras only and must not appear in the present-day layer.",
    [f"HABS MI-448-B written record, Library of Congress, transcription at http://blockbefore.com/mi/structure-mi0741.html and LOC data PDF https://tile.loc.gov/storage-services/master/pnp/habshaer/mi/mi0700/mi0741/data/mi0741data.pdf ({ACC}); demolition year per research pass sources, bracketed"])
add('interior', 'Kalamazoo Transportation Center waiting rooms', '1887 to today', 1887, 1887, 2026,
    lm('Kalamazoo Transportation Center (Michigan Central Depot)'),
    "The Michigan Central depot's main building measured 73 by 40 feet and originally held separate men's and women's waiting rooms, a ladies' restroom and a ticket office, with a conductors' room upstairs. Surviving interior features recorded by Amtrak's station history include a terrazzo lobby floor, 1920s Art Deco benches and original fireplaces. No nomination photograph is reproduced here.",
    [f"Great American Stations (Amtrak), Kalamazoo station history, https://www.greatamericanstations.org/stations/kalamazoo-mi-kal/ ({ACC}); NRHP record 75000949, listed 1975"])
add('interior', 'Battle Creek City Hall interior', '1914 to today', 1914, 1914, 2026,
    lm('Battle Creek City Hall'),
    "Battle Creek City Hall, designed by Ernest W. Arnold and completed in 1914, is embellished inside with marble wainscoting, cherry trim and terrazzo floors, recorded on its Michigan historical marker. Stained-glass windows highlight the stairwells; one window depicting the original city seal was replaced by a modern medallion in 2019 to correct an inaccurate portrayal of Indigenous history. The building was listed on the National Register of Historic Places in 1984.",
    [f"Michigan historical marker L1103 text via https://oakcrestheritage.com/markers/michigan/calhoun-county/battle-creek-city-hall and https://www.hmdb.org/m.asp?m=177335 ({ACC}); NRHP 84001377"])
add('interior', 'Kalamazoo City Hall atrium', '1931 to today', 1931, 1931, 2026,
    lm('Kalamazoo City Hall'),
    "Kalamazoo City Hall was dedicated on 1 September 1931. Inside, a three-storey skylit atrium lobby is finished in black and gold marble and siena travertine, with aluminium fountains, rails and grilles recorded by SAH Archipedia. The commission-chamber mural by Otto Stauffenberg is an artwork; it is described here but not reproduced. A historical marker dates the building to 1933; the library record of the 1931 dedication is followed here and the conflict is preserved, not blended.",
    [f"SAH Archipedia MI-01-KZ2, https://sah-archipedia.org/buildings/MI-01-KZ2 ({ACC}); Kalamazoo Public Library, Corporation Hall - City Hall, https://www.kpl.gov/local-history/kalamazoo-history/government-kalamazoo-history/corporation-hall-city-hall/ ({ACC})"])
add('interior', 'Kalamazoo County Building interior', '1937 to today', 1937, 1937, 2026,
    lm('Kalamazoo County Building (Michigan Avenue Courthouse)'),
    "The Kalamazoo County Building, finished in 1937 and designed by M.C.J. Billingham with Public Works Administration funding, is recorded on its historical marker for unique light fixtures and brass grills in marble hallways. Coronado Joseph Parducci carved the exterior reliefs of Law, Justice and Vigilance. Lobby materials are documented; no courtroom plan was located, so no courtroom layout is shown or invented.",
    [f"Art Deco historical marker transcription, https://www.hmdb.org/m.asp?m=204113 ({ACC}); SAH Archipedia MI-01-KZ2"])
add('interior', 'Willard Library interior (1905)', '1905 to today', 1905, 1905, 2026,
    lm('Willard Library'),
    "Willard Library's building was formally opened on 27 April 1905, designed by J. C. Llewellyn of Chicago and funded by Charles Willard's bequest. A 1913 county history describes a lobby with white marble wainscoting, a mahogany delivery room under a frosted-glass skylight dome, a magazine room in quarter-sawed oak, a children's room, and a reading and reference room with a fireplace, reached past a marble and wrought-iron stairway. Later additions are recorded in the research file with conflicting detail and are not dated here.",
    [f"History of Calhoun County, Michigan (1913), Charles Willard Library chapter, https://ldsgenealogy.com/MI/books/History-of-Calhoun-county-Michigan-a-narrative-account-of-its-historical-progress-its-people-and-its-principal-interests-Volume-I-part-41.htm ({ACC}); Willard Library, About, https://willardlibrary.org/about-the-library/ ({ACC})"])
add('interior', 'Chenery Auditorium interior', '1924 to today', 1924, 1924, 2026,
    lm('Chenery Auditorium (Old Central High School)'),
    "The auditorium at Kalamazoo's Old Central High School was completed in 1924 and dedicated that October. Kalamazoo Public Library records that it seated close to 3,000 people; other accounts give 2,700 with dual balconies. Both figures are shown with attribution rather than blended. Renovations followed in 1960 and later; Kalamazoo Public Schools, which owns and operates the hall, gives its present maximum capacity as 1,544 across three levels.",
    [f"Kalamazoo Public Library, Kalamazoo Central High School, https://www.kpl.gov/local-history/kalamazoo-history/kps/kalamazoo-central-high-school-2/ ({ACC}); Kalamazoo Public Schools, Chenery Procedures, https://chenery.kalamazoopublicschools.com/about-us/chenery-procedures ({ACC})"])
add('interior', 'Stetson Chapel interior (Kalamazoo College)', '1932 to today', 1932, 1932, 2026,
    lm('Stetson Chapel (Kalamazoo College)'),
    "Stetson Chapel was built in 1931 and dedicated on Founders Day 1932. Kalamazoo College describes two aisles separating the pews, windows on the north and south sides, a long chancel bounded by a semicircular bank of windows, and seating for 550 including the balcony. The eight tower bells were installed in 1984 and a new organ replaced the 1936 original in 1988.",
    [f"Kalamazoo College Music Department, Facilities, https://music.kzoo.edu/resources/facilities-2/ ({ACC})"])

# ---- 2. Statues / monuments (9) ----
add('statue', 'The Hiker (Bronson Park)', '1923 to today', 1923, 1923, 2026,
    poi('Bronson Park', 70, -70),
    "Theo Alice Ruggles Kitson's bronze The Hiker (1923) stands at the north-east corner of Bronson Park. Kalamazoo Public Library records that it commemorates American soldiers who fought in the Spanish-American War, the Boxer Rebellion and the Philippine-American War, and transcribes its placard: erected by the citizens of Kalamazoo City and County to commemorate those who served in the war with Spain, the Philippine Insurrection and the China Relief Expedition. Label only; no sculpture geometry is reproduced.",
    [KPL_SCULPT])
add('statue', 'U.S.S. Maine Memorial Tablet (Bronson Park)', '1913 to today', 1913, 1913, 2026,
    poi('Bronson Park', 0, 60),
    "Charles Keck's U.S.S. Maine Memorial Tablet (1913), in the south-central portion of Bronson Park, is bronze cast from metal recovered from the U.S.S. Maine, as recorded by Kalamazoo Public Library. Label only; no sculpture geometry is reproduced.",
    [KPL_SCULPT])
add('statue', 'Fountain of the Pioneers (Bronson Park, removed)', '1940 to 2018', 1960, 1940, 2018,
    poi('Bronson Park', 40, 0),
    "Alfonso Iannelli's concrete Fountain of the Pioneers was constructed in 1939 and dedicated on 6 June 1940 in Bronson Park. Its imagery of a westward-facing settler and a Native figure in a full headdress - a form of dress the library notes was not worn by Native people of this area - was debated for decades: opponents deemed the work racist and a monument to mistreatment, while supporters argued it should remain as a reminder of history and as a prominent artist's work. The city commission voted on 6 March 2018 to remove it; it was removed in late April 2018 and delisted from the National Register in 2019. Era layer 1940-2018 only; it is not in the present-day park.",
    [f"Kalamazoo Public Library, Fountain of the Pioneers, https://www.kpl.gov/local-history/kalamazoo-history/parks/fountain-of-the-pioneers/ ({ACC}); " + KPL_SCULPT])
add('statue', 'When Justice and Mercy Prevail, Children May Safely Play (removed)', '1976 to 2018', 1990, 1976, 2018,
    poi('Bronson Park', -50, 30),
    "Kirk Newman's bronze When Justice and Mercy Prevail, Children May Safely Play (1976) stood in Bronson Park until it was removed in 2018 during the park renovation, as recorded by Kalamazoo Public Library. Its present-day location is unverified in the research pass, so it is shown only in the 1976-2018 era layer and is not placed in the current layer.",
    [KPL_SCULPT])
add('statue', 'Statue of Martin Luther King, Jr. (Kalamazoo)', '1989 to today', 1989, 1989, 2026,
    poi('Martin Luther King Jr. Memorial Park'),
    "Lisa Reinertson's concrete and bronze statue of Martin Luther King, Jr. (1989) stands in Martin Luther King, Jr. Memorial Park. Kalamazoo Public Library transcribes the quotations inscribed on its base, including 'True peace is not merely the absence of tension: It is the presence of justice.' The sculptor is living; label only, no geometry reproduced.",
    [KPL_SCULPT])
add('statue', 'Abraham Lincoln statue (Bronson Park)', '2023 to today', 2023, 2023, 2026,
    poi('Bronson Park', -40, -40),
    "The Abraham Lincoln statue in Bronson Park was unveiled and dedicated on 27 August 2023, the anniversary of Lincoln's 1856 Kalamazoo speech. The Kalamazoo Lincoln Institute notes the statue shows Lincoln clean-shaven, as he appeared in 1856, and that no primary source identifies the exact spot where he spoke among the park's four speaker stands that day. Sculptor attribution in the research file is snippet-grade and is not named here until verified on the institute's pages. Label only; no geometry reproduced.",
    [f"Kalamazoo Lincoln Institute, FAQs, https://kalamazoolincolninstitute.org/faqs ({ACC})"])
add('statue', 'Civil War Soldiers Monument (Riverside Cemetery)', '1901 to today', 1901, 1901, 2026,
    (KZ[0], KZ[1], "Town-level anchor; Riverside Cemetery is not in the shipped POI data, so placement is estimated at town precision. POI label only, no grave-level data."),
    "The Civil War Soldiers Monument in Kalamazoo's Riverside Cemetery is a granite figure of a Civil War soldier holding a rifle with its stock resting on the ground, standing on a granite column base in Section H. Kalamazoo Public Library records the sculptor as unknown and the dedication date as 22 September 1901. Label only; no geometry reproduced and no grave-level data shipped.",
    [KPL_SCULPT])
add('statue', 'Sojourner Truth Monument (Battle Creek)', '1999 to today', 1999, 1999, 2026,
    poi('Monument Park'),
    "Tina Allen's 12-foot bronze Sojourner Truth Monument in Battle Creek's Monument Park was unveiled on 25 September 1999, recorded in the Congressional Record of 24 September 1999. It is the most strongly documented statue in this region in the research pass. Label only; no sculpture geometry is reproduced.",
    [f"Congressional Record, 24 Sept 1999, https://www.congress.gov/congressional-record/volume-145/issue-126/extensions-of-remarks-section/article/E1959-2 ({ACC})"])
add('statue', 'Greater Plainwell Veterans Memorial (Sherwood Park)', '2009 to today', 2009, 2009, 2026,
    poi('Sherwood Park', 0, 0, near=(PW[0], PW[1])),
    "The Greater Plainwell Veterans Memorial in Sherwood Park was dedicated on Veterans Day, 11 November 2009. No sculptor or designer was found in the research pass and none is claimed. Names on memorial pavers or bricks are personal data and are not shipped.",
    [f"Awesome Mitten, Michigan veterans memorials, https://www.awesomemitten.com/veterans-day-in-michigan/ ({ACC})"])

# ---- 3. Historical events (18) ----
add('event', 'Village of Bronson plat recorded', '12 March 1831', 1831, 1831, 1831, KZ,
    "Titus Bronson and Stephen Richardson recorded the plat of the Village of Bronson, later Kalamazoo, on 12 March 1831; it was the county seat under that name until 1836. This settler plat was not the start of habitation here: the village of Match-e-be-nash-she-wish stood on ground that is now the city, and the 1821 Treaty of Chicago reserved a tract at that village, ceded in 1827.",
    [f"Project Scroll, How Kalamazoo got its name, https://projectscroll.com/news/how-kalamazoo-got-its-name/ ({ACC})"])
add('event', 'Bronson renamed Kalamazoo', '1836', 1836, 1836, 1836, KZ,
    "An act to alter the names of the township of Arcadia and the village of Bronson was approved on 2 March 1836; from 31 March 1836 both were to be known and called Kalamazoo. Kalamazoo Public Library's City Hall frieze list also records village incorporation in 1838 and city incorporation in 1884.",
    [f"Project Scroll, How Kalamazoo got its name, https://projectscroll.com/news/how-kalamazoo-got-its-name/ ({ACC}); Kalamazoo Public Library, Corporation Hall - City Hall ({ACC})"])
add('event', 'Battle Creek village and city', '1831 to 1859', 1859, 1831, 1859, BC,
    "SAH Archipedia records Battle Creek as settled in 1831 at the confluence of the Kalamazoo River and Battle Creek, platted in 1836, incorporated as a village in 1850 and a city in 1859. 'Settled in 1831' describes the settler town's founding and does not mark the beginning of habitation in this river valley, where Native peoples lived long before.",
    [f"SAH Archipedia, Battle Creek, https://sah-archipedia.org/essays/MI-01-0001-0003-0005-0001 ({ACC}); City of Battle Creek, History, http://www.battlecreekmi.gov/377/History ({ACC})"])
add('event', 'Michigan Central Railroad reaches Battle Creek', 'December 1845', 1845, 1845, 1845, BC,
    "The Michigan Central entered Battle Creek in December 1845, recorded in the 1913 History of Calhoun County as the city's oldest trunk railroad line.",
    [f"History of Calhoun County, Michigan (1913), Railroads, https://ldsgenealogy.com/MI/books/History-of-Calhoun-county-Michigan-a-narrative-account-of-its-historical-progress-its-people-and-its-principal-interests-Volume-I-part-39.htm ({ACC})"])
add('event', 'Steam railway reaches Kalamazoo', '1846', 1846, 1846, 1846,
    lm('Kalamazoo Transportation Center (Michigan Central Depot)'),
    "Kalamazoo Public Library's City Hall frieze list records steam railway transportation established at Kalamazoo in 1846, at year precision only. The surviving Michigan Central depot at this anchor dates to 1887, four decades later.",
    [f"Kalamazoo Public Library, Corporation Hall - City Hall, frieze event list, https://www.kpl.gov/local-history/kalamazoo-history/government-kalamazoo-history/corporation-hall-city-hall/ ({ACC})"])
add('event', "Abraham Lincoln's Bronson Park speech", '27 August 1856', 1856, 1856, 1856,
    poi('Bronson Park', -60, 60),
    "On 27 August 1856 Abraham Lincoln, then a representative from Illinois, spoke at a Republican rally in Bronson Park at the invitation of attorney Hezekiah G. Wells. Kalamazoo Public Library records it as the only time Lincoln addressed an audience in Michigan; his speech addressed the Kansas-Nebraska Act and the expansion of slavery. A Michigan historical marker at the park's southwest corner marks the occasion; the exact speaking spot among four speaker stands is not documented.",
    [f"Kalamazoo Public Library, Abraham Lincoln's Speech in Bronson Park, https://www.kpl.gov/local-history/kalamazoo-history/general/abraham-lincolns-speech-in-bronson-park/ ({ACC})"])
add('event', 'Sojourner Truth in Battle Creek', '1857 to 1883', 1857, 1857, 1883, BC,
    "Sojourner Truth moved to Harmonia, Michigan, in 1857 and later to Battle Creek, where she lived until her death on 26 November 1883; she was buried in Battle Creek's Oak Hill Cemetery. The National Park Service biography records her Civil War recruitment work, her 1864 meeting with President Lincoln, and her advocacy for voting rights and land grants. No house-level address or interior is shown.",
    [f"National Park Service, Sojourner Truth, https://www.nps.gov/people/sojourner-truth.htm ({ACC}); City of Battle Creek, History, http://www.battlecreekmi.gov/377/History ({ACC})"])
add('event', 'Plainwell mill race dug; village incorporated', '1856 and 1869', 1856, 1856, 1869, PW,
    "Plainwell's centre is an island created in 1856 when a mill race was dug across a bend in the Kalamazoo River. The National Register context records the race as about a mile and a half long, hand-dug nine to eleven feet deep between spring and fall 1856, and the settlement's incorporation as a village on 26 March 1869.",
    [f"National Register Multiple Property Documentation, Historic Resources of Plainwell, https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/64500272.pdf ({ACC})"])
add('event', 'Railroads reach Plainwell', '1868 and 1870', 1868, 1868, 1870, PW,
    "Two intersecting railroad lines reached Plainwell in 1868 and 1870 - the Lake Shore and Michigan Southern and the Grand Rapids and Indiana - reinforcing the town's status as a junction and opening more distant markets, as recorded in the National Register context for Plainwell.",
    [f"National Register Multiple Property Documentation, Historic Resources of Plainwell, https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/64500272.pdf ({ACC})"])
add('event', 'Upjohn Pill and Granule Co. founded', '1886', 1886, 1886, 1886,
    poi('The Upjohn Company'),
    "In 1886 brothers Henry and William Upjohn, physicians practising in Hastings and Kalamazoo, borrowed money to build a factory based on a recently patented way of making medicine, and the Upjohn Pill and Granule Co. opened in Kalamazoo, as recorded by the Kalamazoo Valley Museum journal.",
    [f"Kalamazoo Valley Museum, Museography, Winter/Spring 2006, https://kalamazoomuseum.org/images/museon/2006-Winter-MuseON.pdf ({ACC})"])
add('event', 'Michigan Paper Company production begins', 'August 1887', 1887, 1887, 1887,
    lm('Michigan Paper Company Mill / Plainwell City Hall'),
    "Michigan Paper Co. production began in August 1887 at the Plainwell mill complex, now Plainwell City Hall; the mill closed in 2000 and City Hall relocated into the complex in 2014. Carried from the shipped landmark record and its research basis.",
    ["Michigan Paper Co. production began Aug 1887 at 200 Allegan St; mill closed 2000, City Hall relocated into complex 2014 (research-history s5, via site/data/landmarks.json)"])
add('event', 'Battle Creek Sanitarium fire and rebuilding', '1902 to 1903', 1902, 1902, 1903, BC,
    "On 18 February 1902 an early-morning fire that started in the Battle Creek Sanitarium pharmacy destroyed the main building, the charity hospital and some smaller buildings; one man was killed. Reconstruction was rapid: a cornerstone was laid on 12 May 1902 and the completed facility's grand opening occurred on 31 May 1903. No casualty name is shipped without a primary source.",
    [f"Seventh-day Adventist Encyclopedia, Kellogg, John Harvey, https://encyclopedia.adventist.org/article?id=89LQ&highlight=Kellogg, ({ACC})"])
add('event', 'Gibson Mandolin-Guitar Co. incorporated', '11 October 1902', 1902, 1902, 1902, KZ,
    "On 11 October 1902 articles of incorporation were filed in Kalamazoo for the Gibson Mandolin-Guitar Manufacturing Company Limited, based on Orville Gibson's patented instrument designs. Kalamazoo Public Library records the filing and initial capitalisation; production later centred on the Parsons Street plant from 1917.",
    [f"Kalamazoo Public Library, Gibson, Orville H., https://www.kpl.gov/local-history/kalamazoo-history/biographies/gibson-orville-h/ ({ACC})"])
add('event', 'Western State Normal School authorised', '1903 to 1905', 1903, 1903, 1905,
    lm('Heritage Hall / East Hall (Western Michigan University)'),
    "Governor Bliss signed the bill establishing Western State Normal School on 27 May 1903; the State Board of Education selected Kalamazoo on 28 August 1903 and Prospect Hill as the campus site that November. The administration building, the central portion of East Hall, was dedicated on 23 November 1905.",
    [f"Western Michigan University, History 1900-1929, https://wmich.edu/education/about/1900-29 ({ACC})"])
add('event', 'Willard Library building opened', '27 April 1905', 1905, 1905, 1905,
    lm('Willard Library'),
    "Willard Library's building was formally opened on 27 April 1905 with a public reception attended by hundreds, recorded in the 1913 History of Calhoun County; the architect, J. C. Llewellyn of Chicago, was among those receiving guests.",
    [f"History of Calhoun County, Michigan (1913), Charles Willard Library chapter, https://ldsgenealogy.com/MI/books/History-of-Calhoun-county-Michigan-a-narrative-account-of-its-historical-progress-its-people-and-its-principal-interests-Volume-I-part-41.htm ({ACC})"])
add('event', 'Battle Creek Toasted Corn Flake Company incorporated', '19 February 1906', 1906, 1906, 1906,
    lm('Kellogg Company Headquarters'),
    "Will Keith Kellogg founded his own Battle Creek Toasted Corn Flake Company on 19 February 1906, later renamed the Kellogg Toasted Corn Flake Company and then the Kellogg Company, as recorded in the Seventh-day Adventist Encyclopedia biography. This anchor is the later Kellogg headquarters landmark, not the 1906 plant site.",
    [f"Seventh-day Adventist Encyclopedia, Kellogg, Will Keith (via search record, {ACC}); City of Battle Creek, History, http://www.battlecreekmi.gov/377/History ({ACC})"])
add('event', 'Portage becomes a city', '1963', 1963, 1963, 1963, place('Portage'),
    "Residents of Portage Township voted on 18 February 1963 in favour of becoming a city, and the City of Portage was formally incorporated on 31 December 1963, recorded in the Congressional Record's 50th-anniversary remarks. February was the vote; December was the incorporation.",
    [f"Congressional Record Vol. 159 No. 23, 13 Feb 2013, https://www.congress.gov/congressional-record/volume-159/issue-23/extensions-of-remarks-section/article/E137-1 ({ACC})"])
add('event', 'Kalamazoo tornado', '13 May 1980', 1980, 1980, 1980,
    poi('Bronson Park', 0, -30),
    "On 13 May 1980 a tornado touched down about eight miles west of Kalamazoo at about 4 pm and moved east through downtown, dissipating east of the city at about 4:25 pm. Kalamazoo Public Library records five people dead, seventy-nine injured and over fifty million dollars in property damage along an 11-mile wake; Bronson Park lost or saw damaged twenty-six trees. This is a dated event label only: no damage-path geometry is drawn, and no casualty names are shipped.",
    [f"Kalamazoo Public Library, Twister! The 1980 Tornado, https://www.kpl.gov/local-history/kalamazoo-history/general/twister/ ({ACC})"])

assert len(E) == 36, len(E)
from collections import Counter
print(Counter(e['category'] for e in E))

new = []
for e in E:
    x, z, note = e.pop('anchor')
    new.append({
        'id': e['id'], 'category': e['category'], 'title': e['title'],
        'era': e['era'], 'x': x, 'z': z, 'year': e['year'], 'timeOfDay': 10,
        'eraFrom': e['eraFrom'], 'eraTo': e['eraTo'],
        'confidence': 'documented', 'placementConfidence': 'estimated',
        'text': e['text'], 'sources': e['sources'], 'coordNote': note,
    })

cats = {'interior', 'statue', 'event'}
kept = [l for l in labels_doc['labels'] if l.get('category') not in cats]
for l in kept:
    l.setdefault('category', 'landmark')
labels_doc['labels'] = kept + new
labels_doc['meta']['contentLabels'] = (
    'v0.8.2: 36 interiors/statues/events labels (9/9/18) from '
    'research-landmark-interiors-statues-events.md; 8 candidates gated '
    '(State Theatre, Bernard Museum, Kimball House interiors; '
    'Underground Railroad Memorial, C.W. Post statue, Stone History '
    'Tower; Delton postmaster 1877, Kellogg factory fire 1907). '
    'Text only: no photo/plan/sculpture geometry reproduced.')
(DATA / 'labels.json').write_text(json.dumps(labels_doc, indent=1))
print('labels total', len(labels_doc['labels']), 'kept', len(kept), 'new', len(new))

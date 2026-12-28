#!/usr/bin/env python3
"""Bespoke landmark layer (audit fix F5, 2026-12-28).

Curated table below is the recorded override (CONTRIBUTING 1.5): ranked
public/civic/church/school/museum buildings in Delton / Plainwell /
Prairieville / Banfield (+ MCTI, Gilmore, Richland anchors), original
massing/roof forms rendered on the matched OSM/Microsoft footprint.
Era years come from research-history.md with confidence tiers:
documented = source states it; bracketed = existence by a dated
observation (never upgraded to an exact build year); estimated =
year not established, landmark follows the estimated-stock era model.
Street View was not viewed (no live browser in this lane); footprints
are OSM geometry, forms are generic-original by building type.
Cut for this slice (named, not silent): Eesley Mill and Bridge Street
Elementary (no footprint match in shipped data), W.K. Kellogg Manor
(no anchor in shipped data), Otsego churches/library (next town slice).

2026-12-28 expansion (the maintainer: Kalamazoo + Battle Creek added): curated
Kalamazoo County + Battle Creek landmarks from
research-kalamazoo-battlecreek.md (32 candidates, documented 28 /
estimated 4; Street View was not viewed). Shipped below: those with a
named building/POI/address anchor in shipped data. Cut (named, no
anchor in shipped data): Hart-Dole-Inouye Federal Center / Sanitarium,
Old Battle Creek Post Office, historic Michigan Central depot (1888
date must not attach to the 1982 intermodal footprint), Post plant
(estimated, no anchor), Sojourner Truth Monument (statue/point, era
label material), Fort Custer (dispersed landscape).
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RAW, SITE_DATA, write_json

# name, town, kind, anchor, year_from, confidence, basis, roof, wall, h
# anchor: ("building", exact name) | ("poi", exact name) | ("xy", x, z)
CURATED = [
 ("Michigan Paper Company Mill / Plainwell City Hall", "Plainwell", "civic-industrial",
  ("poi", "Plainwell City Hall"), 1887, "documented",
  "Michigan Paper Co. production began Aug 1887 at 200 Allegan St; mill closed 2000, City Hall relocated into complex 2014 (research-history s5)",
  "mill", 0x9a5a44, 14),
 ("Union Block (N. Main St row)", "Plainwell", "commercial",
  ("building", "Passiflora"), 1891, "documented",
  "Union Block 111-119 N. Main St built 1891 replacing Plainwell House (research-history s5); footprint is a surviving row unit, block extent estimated",
  "flat", 0xa06850, 10),
 ("Ransom District Library", "Plainwell", "library",
  ("building", "Ransom District Library"), None, "estimated",
  "Named OSM building at 180 S. Sherwood Ave; build year not established in research pass",
  "hip", 0xb8a888, 8),
 ("First United Methodist Church", "Plainwell", "church",
  ("building", "First United Methodist Church"), 1907, "bracketed",
  "Pictured in 1907 Allegan County history: standing by 1907, build year not extracted (research-history s5)",
  "spire", 0xcbbfa5, 10),
 ("First Baptist Church", "Plainwell", "church",
  ("building", "First Baptist Church"), 1907, "bracketed",
  "Pictured in 1907 Allegan County history: standing by 1907, build year not extracted (research-history s5)",
  "spire", 0xbfae94, 10),
 ("Plainwell High School", "Plainwell", "school",
  ("building", "Plainwell High School"), None, "estimated",
  "Named OSM school building; modern campus year not established (1873/1910 predecessors demolished, research-history s5)",
  "flat", 0xa89880, 9),
 ("Delton Kellogg Elementary School", "Delton", "school",
  ("building", "Delton Kellogg Elementary School"), 1936, "documented",
  "Delton Kellogg Agricultural School opened fall 1936; 1936 portion survives in elementary, partly rebuilt from 2022 (research-history s7)",
  "hip", 0xb09070, 8),
 ("Delton-Kellogg Middle School", "Delton", "school",
  ("building", "Delton-Kellogg Middle School"), None, "estimated",
  "Named OSM school at 6325 Delton Rd; build year not established in research pass",
  "flat", 0xa89880, 8),
 ("Delton District Library", "Delton", "library",
  ("building", "Delton District Library"), None, "estimated",
  "Named OSM building at 330 N. Grove St; founding/building history not established (research-history s2)",
  "gable", 0xb8a888, 6),
 ("Bernard Historical Museum", "Delton", "museum",
  ("poi", "Bernard Historical Museum"), 1937, "documented",
  "Dr. Prosper Bernard built small hospital 1937; museum founded 1962 in the building (research-history s2)",
  "gable", 0xc0b098, 7),
 ("Barry Township Office", "Delton", "civic",
  ("building", "Barry Township Office"), None, "estimated",
  "Named OSM civic building; build year not established in research pass",
  "gable", 0xb0a088, 5),
 ("Saint Ambrose Church", "Delton", "church",
  ("poi", "Saint Ambrose Church"), None, "estimated",
  "Named OSM place of worship; founding/building dates not established (research-history s2)",
  "spire", 0xcbbfa5, 9),
 ("Prairieville Bible Church", "Prairieville", "church",
  ("xy", 410, -4416), None, "estimated",
  "Church exists at the historical Prairieville post-office point; founding date not established (research-history s3); footprint = nearest mapped building, estimated match",
  "gable", 0xd8d2c2, 7),
 ("Banfield General Store", "Banfield", "commercial",
  ("poi", "Banfield General Store"), None, "estimated",
  "Named OSM store at the hamlet point; Banfield post office 1880-1904 documented for the hamlet, store build year not documented (research-history s4)",
  "falsefront", 0xb8a078, 6),
 ("Banfield School", "Banfield", "school",
  ("poi", "Banfield School"), 1947, "bracketed",
  "Named on 1947/1961 USGS Banfield quadrangles: standing by 1947, opening/closing unknown (research-history s4)",
  "cupola", 0xd8d2c2, 6),
 ("Johnstown Township Hall", "Banfield", "civic",
  ("poi", "Johnstown Township Hall"), None, "estimated",
  "Named OSM township hall (Johnstown Twp, Banfield's township); build year not established",
  "gable", 0xb0a088, 5),
 ("Michigan Career and Technical Institute (MCTI)", "Plainwell", "college",
  ("poi", "Michigan Career and Technical Institute"), 1944, "documented",
  "Campus on Pine Lake founded 1944 (11611 W. Pine Lake Rd, Plainwell postal); dormitory 1964, rec complex 1974 (research-history s8)",
  "flat", 0xa09078, 10),
 ("Gilmore Car Museum", "Hickory Corners", "museum",
  ("poi", "Gilmore Car Museum"), 1966, "documented",
  "Gilmore Museum opened 1966 at 6865 W. Hickory Rd (research-history era table)",
  "gable", 0x8a6a50, 9),
 ("Richland Community Library", "Richland", "library",
  ("building", "Richland Community Library"), None, "estimated",
  "Named OSM library; Sanborn Richland editions exist (1895/1918/1931) but are not digitised here, so no bracket claimed",
  "hip", 0xb8a888, 7),
 ("First Presbyterian Church", "Richland", "church",
  ("building", "First Presbyterian Church"), None, "estimated",
  "Named OSM church; build year not established in research pass",
  "spire", 0xcbbfa5, 9),
]

CURATED += [
 # --- Kalamazoo County (research-kalamazoo-battlecreek.md K1-K18) ---
 ("Kalamazoo City Hall", "Kalamazoo", "civic",
  ("poi", "City of Kalamazoo City Hall"), 1931, "documented",
  "Dedicated 1 Sep 1931, Art Deco (KPL local history, accessed 2026-12-28; one marker summary says 1933)",
  "flat", 0xc9bfa8, 18),
 ("Kalamazoo County Building (Michigan Avenue Courthouse)", "Kalamazoo", "civic",
  ("addr", "201 West Kalamazoo Avenue"), 1937, "documented",
  "Finished/dedicated 1937, PWA Moderne (HMdb marker, accessed 2026-12-28); footprint = nearest building to 201 W Kalamazoo Ave address point, estimated match",
  "flat", 0xb8a88f, 22),
 ("American National Bank Building", "Kalamazoo", "historic tower",
  ("addr", "136 East Michigan Avenue"), 1930, "documented",
  "Built 1929-30, 15-storey Indiana limestone Art Deco (HMdb; KPL says 1928-29, completion-year spread named); footprint = nearest building to 136 E Michigan Ave, estimated match",
  "flat", 0xd6cbb4, 58),
 ("Kalamazoo State Theatre", "Kalamazoo", "theatre",
  ("poi", "State Theatre"), 1927, "documented",
  "Opened July 1927, atmospheric picture palace (KPL local history, accessed 2026-12-28)",
  "flat", 0xc4a484, 20),
 ("Kalamazoo Transportation Center (Michigan Central Depot)", "Kalamazoo", "rail station",
  ("building", "Kalamazoo Transportation Center"), 1887, "documented",
  "Depot completed 1887, Richardsonian Romanesque (Wikipedia, accessed 2026-12-28)",
  "hip", 0x9a4a3a, 12),
 ("Henderson Castle", "Kalamazoo", "historic landmark",
  ("building", "Henderson Castle"), 1895, "documented",
  "Built 1895, Queen Anne (Wikipedia, accessed 2026-12-28); public-facing inn, exterior massing only",
  "hip", 0xa67c5b, 20),
 ("Stetson Chapel (Kalamazoo College)", "Kalamazoo", "college chapel",
  ("building", "Stetson Chapel"), 1932, "documented",
  "Stetson Chapel 1932, 109-ft tower with cupola (KPL / SAH Archipedia, accessed 2026-12-28)",
  "cupola", 0xb56a4e, 33),
 ("Heritage Hall / East Hall (Western Michigan University)", "Kalamazoo", "university",
  ("building", "Heritage Hall"), 1905, "documented",
  "First WMU building, opened/dedicated 1905, construction from 1904 (marker/WMU, accessed 2026-12-28)",
  "hip", 0xa85f45, 18),
 ("Miller Auditorium (Western Michigan University)", "Kalamazoo", "auditorium",
  ("building", "Miller Auditorium"), 1968, "documented",
  "Opened 12 Jan 1968 (Wikipedia, accessed 2026-12-28)",
  "flat", 0xcbb99b, 24),
 ("Waldo Stadium (Western Michigan University)", "Kalamazoo", "stadium",
  ("poi", "Waldo Stadium"), 1939, "documented",
  "Opened 7 Oct 1939 (WMU Broncos facilities, accessed 2026-12-28); stands massing only, no roof over field",
  "flat", 0xb9afa0, 20),
 ("Cathedral of Saint Augustine", "Kalamazoo", "church",
  ("building", "Saint Augustine Cathedral"), 1951, "documented",
  "Present church consecrated 4 Dec 1951 (parish history, accessed 2026-12-28)",
  "spire", 0x8f4b38, 30),
 ("First Congregational Church", "Kalamazoo", "church",
  ("poi", "First Congregational Church"), None, "estimated",
  "Congregation 1835; 1890 stone church burned 1925, rebuilt English Gothic, standing-building year not established in research pass (accessed 2026-12-28)",
  "gable", 0x9c8b76, 24),
 ("Kalamazoo Institute of Arts", "Kalamazoo", "museum",
  ("building", "Kalamazoo Institute of Arts"), 1961, "documented",
  "Current building unveiled Sep 1961, expanded 1998 (KIA history, accessed 2026-12-28)",
  "flat", 0xd8d2c4, 10),
 ("Kalamazoo Public Library (Central)", "Kalamazoo", "library",
  ("building", "Kalamazoo Public Library"), 1998, "documented",
  "New 4-storey central building opened 1998 (Wikipedia, accessed 2026-12-28)",
  "flat", 0x7a7f85, 18),
 ("Kalamazoo Valley Museum", "Kalamazoo", "museum",
  ("building", "Kalamazoo Valley Museum"), None, "estimated",
  "Museum founded 1881, downtown site since 1990s; standing-building year not established in research pass (accessed 2026-12-28)",
  "flat", 0xb0a696, 15),
 ("Chenery Auditorium (Old Central High School)", "Kalamazoo", "school",
  ("poi", "Chenery Auditorium"), 1924, "documented",
  "Chenery Auditorium dedicated/completed 1924 in old Central (KPL local history, accessed 2026-12-28)",
  "flat", 0x9a5540, 20),
 ("Air Zoo", "Portage", "museum",
  ("poi", "Air Zoo"), 1979, "documented",
  "Opened to public 18 Nov 1979 as Kalamazoo Aviation History Museum; year is institution opening, massing is modern hangar type incl. later halls (Air Zoo history, accessed 2026-12-28)",
  "flat", 0xa9b0b5, 14),
 ("Portage City Hall", "Portage", "civic",
  ("building", "Portage City Hall"), None, "estimated",
  "Portage incorporated as a city Feb 1963; City Hall building year not established in research pass (accessed 2026-12-28)",
  "flat", 0xc2b49a, 12),
 # --- Battle Creek (research-kalamazoo-battlecreek.md B2,B3,B6,B7,B9-B14) ---
 ("Heritage Tower (The Milton)", "Battle Creek", "historic tower",
  ("building", "The Milton"), 1931, "documented",
  "Completed/opened 15 Aug 1931; height 72.7 m (Wikipedia/Skyscraper Center, accessed 2026-12-28)",
  "flat", 0xcdbfa3, 73),
 ("Battle Creek City Hall", "Battle Creek", "civic",
  ("building", "Battle Creek City Hall"), 1914, "documented",
  "Construction 1913, completed 1914, Beaux-Arts Classical (Wikipedia, accessed 2026-12-28)",
  "flat", 0xd3c5a8, 18),
 ("Battle Creek Tabernacle", "Battle Creek", "church",
  ("poi", "Battle Creek Tabernacle"), 1926, "documented",
  "Current Tabernacle dedicated 9 Oct 1926, replacing Dime Tabernacle burned 1922 (NAD Adventist, accessed 2026-12-28)",
  "gable", 0xa65a42, 20),
 ("Kellogg Company Headquarters", "Battle Creek", "corporate HQ",
  ("building", "Kellogg Company Headquarters"), 1986, "documented",
  "Headquarters built 1983-86, opened June 1986 (SAH Archipedia, accessed 2026-12-28); plain-text name, original geometry",
  "flat", 0xa66a50, 24),
 ("Willard Library", "Battle Creek", "library",
  ("building", "Willard Library"), 1905, "documented",
  "Charles Willard Library building opened 27 Apr 1905, later additions (Battle Creek visitors walking tour, accessed 2026-12-28)",
  "hip", 0xc9b18c, 14),
 ("Battle Creek Central High School", "Battle Creek", "school",
  ("poi", "Battle Creek Central High School"), 1909, "documented",
  "New Central opened 1 Sep 1909, stone, dome (school history, accessed 2026-12-28)",
  "cupola", 0xc4b294, 24),
 ("W.K. Kellogg Auditorium", "Battle Creek", "auditorium",
  ("building", "W.K. Kellogg Auditorium"), 1936, "documented",
  "Built 1934-36, Albert Kahn, Art Moderne; year_from = completion end of range (SAH Archipedia, accessed 2026-12-28)",
  "flat", 0xb98a68, 18),
 ("Kimball House Museum", "Battle Creek", "museum",
  ("building", "Kimball House Museum"), 1886, "documented",
  "Built 1886, Queen Anne; now local-history museum incl. Sojourner Truth material (HSBC, accessed 2026-12-28)",
  "gable", 0xc8b28e, 14),
 ("Kellogg Arena", "Battle Creek", "arena",
  ("building", "Kellogg Arena"), 1980, "documented",
  "Built 1980, some sources say opened 1981 (Wikipedia, accessed 2026-12-28); plain-text name",
  "flat", 0x9fa6ab, 20),
 ("Binder Park Zoo", "Battle Creek", "zoo",
  ("poi", "Binder Park Zoo"), 1977, "documented",
  "Opened 1977 (Wikipedia, accessed 2026-12-28); anchor is entrance/main building footprint only, grounds are landscape",
  "gable", 0xa88f6f, 8),
]

def cent(p):
    return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))

def main():
    buildings = json.load(open(os.path.join(SITE_DATA, "buildings.json")))
    pois = json.load(open(os.path.join(SITE_DATA, "pois.json")))
    by_name = {}
    for b in buildings:
        if b.get("name") and b["name"] not in by_name:
            by_name[b["name"]] = b
    poi_by_name = {p["n"]: p for p in pois if p.get("n")}
    addr_path = os.path.join(SITE_DATA, "addresses.json")
    addr_by_prefix = {}
    if os.path.exists(addr_path):
        for a in json.load(open(addr_path)):
            addr_by_prefix.setdefault(a["a"].split(",")[0].strip().lower(), a)
    out, report = [], []
    for (name, town, kind, anchor, year, conf, basis, roof, wall, h) in CURATED:
        match, dist, how = None, None, None
        if anchor[0] == "building":
            match = by_name.get(anchor[1]); how = "named-building"
            if match: dist = 0.0
        else:
            if anchor[0] == "poi":
                p = poi_by_name[anchor[1]]; ax, az = p["x"], p["z"]; how = "poi-nearest-building"
            elif anchor[0] == "addr":
                a = addr_by_prefix[anchor[1].lower()]; ax, az = a["x"], a["z"]
                how = "address-nearest-building"
            else:
                ax, az = anchor[1], anchor[2]; how = "anchor-nearest-building"
            cand = min(buildings, key=lambda b: math.hypot(cent(b["p"])[0]-ax, cent(b["p"])[1]-az))
            dist = math.hypot(cent(cand["p"])[0]-ax, cent(cand["p"])[1]-az)
            if dist <= 150:
                match = cand
        if match:
            cx, cz = cent(match["p"]); poly = match["p"]; src_id = match.get("src_id")
        else:
            cx, cz = (ax, az); src_id = None
            poly = [[cx-9, cz-6], [cx+9, cz-6], [cx+9, cz+6], [cx-9, cz+6]]
            how = "estimated-box"
        out.append({"name": name, "town": town, "kind": kind, "x": round(cx, 1),
                    "z": round(cz, 1), "p": poly, "h": h, "roof": roof, "wall": wall,
                    "year_from": year, "confidence": conf, "basis": basis,
                    "match": how, "match_dist_m": round(dist, 1) if dist is not None else None,
                    "src_id": src_id})
        report.append(f"{name}: {how} dist={dist if dist is None else round(dist,1)} "
                      f"year={year} {conf}")
    write_json(os.path.join(SITE_DATA, "landmarks.json"), out)
    write_json(os.path.join(RAW, "landmarks_counts.json"),
               {"landmarks": len(out),
                "documented": sum(1 for x in out if x["confidence"] == "documented"),
                "bracketed": sum(1 for x in out if x["confidence"] == "bracketed"),
                "estimated": sum(1 for x in out if x["confidence"] == "estimated"),
                "estimated_box": sum(1 for x in out if x["match"] == "estimated-box")},
               compact=False)
    print("\n".join(report)); print(len(out), "landmarks")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Append Hastings landmarks/labels/tour/heroes (research-hastings.md).
Street View was not viewed. Anchors are research lat/lon converted
through common frame; nearest shipped footprint within 150 m, else
estimated box. Existing 48 landmarks/labels/tours untouched.
"""
import collections, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SITE_DATA, RAW, xz, write_json

# name,town,kind,lat,lon,year,conf,basis,roof,wall,h
CURATED = [
 ("Barry County Courthouse","Hastings","courthouse",42.64806,-85.29000,1892,"bracketed",
  "Construction began 1892; completion sources conflict (marker 1892, NPS 1892-93, city 1893, Wikipedia 1894) - conflict preserved, year_from is start only. Architect Albert E. French; NRHP 1981; still courthouse (research-hastings H1)","hip",0x9a5a44,18),
 ("Walldorff Building / Empire Block","Hastings","commercial",42.649,-85.288,1866,"bracketed",
  "Site sold 1866, brick block built from late 1860s (1868 in one account); furniture store/ballroom, brewpub since 2006; address varies by source (research-hastings H2)","flat",0xa06850,12),
 ("Methodist Episcopal Church / Thomas Jefferson Hall","Hastings","church",42.64612,-85.28785,1860,"documented",
  "Greek Revival church erected 1860 by first Methodist Episcopal Society, oldest congregation in Hastings; sold 1912, Thomas Jefferson Hall since 1987 (Michigan marker L1929; research-hastings H3)","gable",0xe0d8c4,10),
 ("First United Methodist Church","Hastings","church",42.645,-85.289,1911,"documented",
  "Built 1911 at Green and Church as successor to 1860 Methodist Episcopal church (marker L1929; research-hastings H4)","hip",0xcbbfa5,12),
 ("Central Elementary School","Hastings","school",42.64457,-85.29040,1931,"documented",
  "Dedicated 5 Feb 1931, architect Warren S. Holmes; third school on site since 1852 (Michigan marker; research-hastings H5)","flat",0xa89880,12),
 ("Michigan Central Railroad Depot","Hastings","depot",42.649580,-85.289839,1922,"documented",
  "Brick depot 1922 on 1882 station site; rail linked Hastings 1870, passenger service ended 1959 (Michigan marker L285; research-hastings H6)","hip",0x9a6a54,8),
 ("Pennock Hospital","Hastings","hospital",42.642,-85.291,1923,"documented",
  "Opened 1923 from Pennock bequest and community giving; campus expanded later, massing modern (research-hastings H7)","flat",0xb8a888,16),
 ("Hastings High School","Hastings","school",42.641,-85.297,1970,"documented",
  "Students began classes 3 Sep 1970; current high school (research-hastings H8)","flat",0xa89880,10),
 ("Hastings Middle School / Former High School","Hastings","school",42.645,-85.292,1917,"bracketed",
  "High school built 1917 per district history, city history dates school campaign 1916 - conflict preserved; high school 1917-1970, now middle school (research-hastings H9)","flat",0xb09878,12),
 ("Hastings Public Library","Hastings","library",42.64899,-85.28514,2007,"documented",
  "Purpose-built LEED library opened 2007; library service traces to Women's Club reading room of 1890s (library + Barry County History Portal; research-hastings H10)","flat",0xb8a888,9),
 ("Historic Charlton Park Museum","Hastings","museum",42.618799,-85.206076,1950,"documented",
  "Park donated 1936, stone museum completed 1950; village buildings relocated here from 1970 onward, never early-era fabric at this site (Barry County Parks; research-hastings H11)","gable",0x9a8a74,9),
 ("Barry Expo Center / Barry County Fairgrounds","Hastings","fairgrounds",42.677,-85.395,1990,"documented",
  "Barry County Fair since 1852; at present M-37 site since 1990 after ~130 years near downtown (research-hastings H12)","gable",0xa8a090,9),
 ("Old U.S. Post Office / Tyden Center","Hastings","civic",42.647,-85.289,None,"bracketed",
  "Former post office, Hastings library 1965-2007, now county offices; construction year under research, standing by 1963 (research-hastings H15)","flat",0xb8a888,8),
 ("Hastings Manufacturing Company Plant","Hastings","industrial",42.652,-85.285,None,"estimated",
  "Company founded 1915, piston-ring maker since 1923; standing plant building dates under research, 1915 is not a building year (research-hastings H16)","flat",0x9a8a7a,10),
]
BRIDGE_LABELS = [
 ("M-43 Broadway Thornapple River Bridge",42.651,-85.288,1963,"documented",
  "M-43 bridge over Thornapple River built 1963, replacing 1922 open-spandrel arch (NBI-derived listings; research-hastings H13)"),
 ("Michigan Avenue Thornapple River Bridge",42.650,-85.283,2012,"documented",
  "Michigan Avenue bridge over Thornapple River built 2012; predecessor dates not established, not back-dated (NBI-derived listings; research-hastings H14)"),
]

def cent(p): return (sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p))
def slug(n): return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')

def main():
    load = lambda n: json.load(open(os.path.join(SITE_DATA, n)))
    buildings, landmarks = load("buildings.json"), load("landmarks.json")
    labels_doc, tours_doc = load("labels.json"), load("tours.json")
    assert len(landmarks) == 48, len(landmarks)
    new_lm = []
    for name, town, kind, lat, lon, year, conf, basis, roof, wall, h in CURATED:
        ax, az = xz(lon, lat)
        cand = min(buildings, key=lambda b: math.hypot(cent(b["p"])[0]-ax, cent(b["p"])[1]-az))
        dist = math.hypot(cent(cand["p"])[0]-ax, cent(cand["p"])[1]-az)
        if dist <= 150:
            cx, cz = cent(cand["p"]); poly, src_id, how = cand["p"], cand.get("src_id"), "anchor-nearest-building"
        else:
            cx, cz = ax, az; src_id, how = None, "estimated-box"
            poly = [[cx-9,cz-6],[cx+9,cz-6],[cx+9,cz+6],[cx-9,cz+6]]
        rec = {"name":name,"town":town,"kind":kind,"x":round(cx,1),"z":round(cz,1),
               "p":poly,"h":h,"roof":roof,"wall":wall,"year_from":year,
               "confidence":conf,"basis":basis,"match":how,
               "match_dist_m":round(dist,1),"src_id":src_id}
        new_lm.append(rec)
        print(name, how, round(dist,1), year, conf)
    landmarks += new_lm
    write_json(os.path.join(SITE_DATA, "landmarks.json"), landmarks)

    def label_for(lm):
        year = lm["year_from"]
        return {"id":("hastings-" if lm["name"]=="First United Methodist Church" else "")+slug(lm["name"]),"title":lm["name"],
                "era":f"{year} to today" if year else "present day (build year not established)",
                "x":lm["x"],"z":round(lm["z"]+55,1),"year":year or 2026,"timeOfDay":10,
                "confidence":lm["confidence"],
                "text":f"{'From '+str(year) if year else 'In'} {lm['town']}. {lm['basis']}",
                "sources":[lm["basis"]+" Full citations: research-hastings.md (accessed 2026-12-28)."],
                "coordNote":f"Viewpoint 55 m south of landmark anchor in site/data/landmarks.json; match {lm['match']}, src {lm['src_id']}.",
                "category":"landmark"}
    new_labels = [label_for(lm) for lm in new_lm]
    for name, lat, lon, year, conf, basis in BRIDGE_LABELS:
        x, z = xz(lon, lat)
        new_labels.append({"id":slug(name),"title":name,"era":f"{year} to today",
            "x":x,"z":round(z+55,1),"year":year,"timeOfDay":10,"eraFrom":year,"eraTo":2026,
            "confidence":conf,"placementConfidence":"estimated",
            "text":basis+". Label only; bridge geometry is road data.",
            "sources":[basis+" Full citations: research-hastings.md (accessed 2026-12-28)."],
            "coordNote":"Research anchor converted through pipeline/common.py frame; placement estimated, not surveyed.",
            "category":"landmark"})
    labels_doc["labels"] += new_labels
    labels_doc["meta"]["hastingsLabels"] = ("v0.9.0: 14 Hastings landmarks + 2 Thornapple bridge labels "
        "from research-hastings.md; Street View not viewed.")
    write_json(os.path.join(SITE_DATA, "labels.json"), labels_doc)

    tour_names = ["Barry County Courthouse","Walldorff Building / Empire Block",
        "Michigan Central Railroad Depot","Methodist Episcopal Church / Thomas Jefferson Hall",
        "Central Elementary School","Hastings Public Library","Pennock Hospital",
        "Hastings Middle School / Former High School","Historic Charlton Park Museum",
        "Barry Expo Center / Barry County Fairgrounds"]
    by_name = {lm["name"]: lm for lm in new_lm}
    stops = []
    for n in tour_names:
        lm = by_name[n]
        stops.append({"name":lm["name"],"x":lm["x"],"z":round(lm["z"]+55,1),
            "year":lm["year_from"] or 2026,"timeOfDay":10,"confidence":lm["confidence"],
            "narration":f"{'From '+str(lm['year_from']) if lm['year_from'] else 'In'} Hastings. {lm['basis']}",
            "sources":[lm["basis"]+" Full citations: research-hastings.md (accessed 2026-12-28)."],
            "coordNote":f"Viewpoint 55 m south of landmark anchor ({lm['x']}, {lm['z']}) in site/data/landmarks.json; match {lm['match']}, src {lm['src_id']}."})
    tours_doc["tours"].append({"id":"hastings","title":"Hastings and the Thornapple",
        "description":"Barry County seat on the Thornapple River: courthouse, downtown, depot, schools, library, Charlton Park and the fairgrounds. Confidence badges and sources on every stop.",
        "stops":stops})
    write_json(os.path.join(SITE_DATA, "tours.json"), tours_doc)

    heroes = load("heroes.json")
    def builder(l):
        k = (l.get("kind") or "") + " " + l["name"].lower()
        for key, val in (("mill","mill"),("church","church"),("theat","theatre"),
                         ("library","library"),("school","school"),("courthouse","civic"),
                         ("civic","civic"),("museum","museum"),("hospital","hospital"),
                         ("depot","depot"),("fairgrounds","fairgrounds")):
            if key in k: return val
        return "commercial"
    heroes["placements"] += [{"name":lm["name"],"town":lm["town"],"builder":builder(lm),
        "year_from":lm["year_from"],"confidence":lm["confidence"]} for lm in new_lm]
    heroes["builders"] = dict(collections.Counter(p["builder"] for p in heroes["placements"]))
    write_json(os.path.join(SITE_DATA, "heroes.json"), heroes, compact=False)

    counts = {"landmarks_total":len(landmarks),"landmarks_added":len(new_lm),
        "documented":sum(1 for x in landmarks if x["confidence"]=="documented"),
        "bracketed":sum(1 for x in landmarks if x["confidence"]=="bracketed"),
        "estimated":sum(1 for x in landmarks if x["confidence"]=="estimated"),
        "estimated_box":sum(1 for x in landmarks if x["match"]=="estimated-box"),
        "labels_total":len(labels_doc["labels"]),"labels_added":len(new_labels),
        "tours_total":len(tours_doc["tours"]),"hastings_tour_stops":len(stops),
        "heroes_total":len(heroes["placements"])}
    write_json(os.path.join(RAW, "hastings_landmarks_counts.json"), counts, compact=False)
    print(json.dumps(counts, indent=1))

if __name__ == "__main__":
    main()

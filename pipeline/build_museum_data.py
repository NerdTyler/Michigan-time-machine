#!/usr/bin/env python3
"""Build Michigan Time Machine museum tours/labels from landmarks.json.

Every stop/label is generated from a shipped landmark record: name,
town, year_from, confidence tier and basis text are carried verbatim.
Narration adds only field-derived framing (town, year, tier); no
history is invented here. Viewpoints sit 55 m south of the landmark
anchor so the visitor looks at it instead of standing inside it.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
landmarks = json.loads((ROOT / 'site/data/landmarks.json').read_text())

ACK = ("This replica stands on the homeland of the Anishinaabe peoples of "
       "southwest Michigan, whose living history continues today. It "
       "acknowledges that history in general terms only and does not "
       "pinpoint sensitive locations; a fuller treatment belongs in "
       "consultation with tribal nations.")
CREDITS = [
    "Map data: OpenStreetMap contributors (ODbL), Microsoft Building Footprints, USGS 3DEP terrain, USDA NAIP aerial imagery.",
    "Addresses: Barry and Allegan county GIS address points; U.S. Census Bureau TIGER/Line 2026 address ranges for Kalamazoo and Calhoun counties (interpolated positions are estimated).",
    "Landmark years and tiers: documented = a dated record says so; bracketed = records bound it between dates; estimated = best reading of the evidence, approximate. Each label names its basis.",
    "Era building stock before 2026 is a stated estimated share of modern mapped buildings, not documented construction years for individual houses.",
    "Facade and yard-tree archetypes are estimated from aggregate reference notes; no listing photos or address-specific private-home interiors are reproduced.",
    "Port Huron region is synced from the Port Huron Time Machine source and never rebaked here.",
    "Nothing has been sent to any museum; this exhibit is prepared for museum use at the maintainer's direction.",
]
META_TOURS = {
    "title": "Michigan Time Machine - guided tours",
    "confidenceLegend": {
        "documented": "A dated record says so.",
        "bracketed": "Records bound it between two dates.",
        "estimated": "Best reading of the evidence; approximate.",
    },
    "coordinateSystem": "Local metres, origin lat 42.465 lon -85.46, x east, z south (site/data/manifest.json frame). Stop viewpoints are offset 55 m south of each landmark anchor in site/data/landmarks.json.",
}

def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def narration(lm):
    year = lm.get('year_from')
    if year and lm['confidence'] == 'bracketed':
        when = f"Standing by {year} in {lm['town']} (bracketed: the exact build year is not established)."
    elif year:
        when = f"From {year} in {lm['town']}."
    else:
        when = f"In {lm['town']}; its build year is not established in the research pass, so this stop is shown in the present day."
    return f"{when} {lm.get('basis') or ''}".strip()

def stop(lm):
    return {
        "name": lm['name'],
        "x": round(lm['x'], 1),
        "z": round(lm['z'] + 55, 1),
        "year": lm.get('year_from') or 2026,
        "timeOfDay": 10,
        "confidence": lm['confidence'],
        "narration": narration(lm),
        "sources": [lm.get('basis') or 'Landmark record in site/data/landmarks.json'],
        "coordNote": f"Viewpoint 55 m south of landmark anchor ({lm['x']}, {lm['z']}) in site/data/landmarks.json; match {lm.get('match')}, src {lm.get('src_id')}.",
    }

by_name = {lm['name']: lm for lm in landmarks}
def pick(names):
    return [stop(by_name[n]) for n in names]

through_time = [
    "Kalamazoo Transportation Center (Michigan Central Depot)",
    "Michigan Paper Company Mill / Plainwell City Hall",
    "Union Block (N. Main St row)",
    "Henderson Castle",
    "Willard Library",
    "Heritage Hall / East Hall (Western Michigan University)",
    "Battle Creek Central High School",
    "Battle Creek City Hall",
    "Kalamazoo State Theatre",
    "Kalamazoo City Hall",
    "Heritage Tower (The Milton)",
    "Delton Kellogg Elementary School",
    "Bernard Historical Museum",
    "Waldo Stadium (Western Michigan University)",
    "Michigan Career and Technical Institute (MCTI)",
    "Gilmore Car Museum",
    "Miller Auditorium (Western Michigan University)",
    "Binder Park Zoo",
    "Air Zoo",
    "Kellogg Company Headquarters",
]
home_towns = {'Delton', 'Plainwell', 'Prairieville', 'Banfield', 'Richland', 'Hickory Corners'}
tours = [
    {"id": "michigan-through-time", "title": "Michigan Through Time",
     "description": "Twenty documented landmarks from 1887 to 1986, Delton to Battle Creek. This is also the kiosk attract loop.",
     "stops": pick(through_time)},
    {"id": "home-ground", "title": "Home Ground: Delton, Plainwell, Banfield",
     "description": "The small towns at the heart of the map, with every landmark tier labelled honestly.",
     "stops": [stop(lm) for lm in landmarks if lm['town'] in home_towns]},
    {"id": "kalamazoo", "title": "Kalamazoo and Portage",
     "description": "Downtown, the universities, and the Air Zoo.",
     "stops": [stop(lm) for lm in landmarks if lm['town'] in ('Kalamazoo', 'Portage')]},
    {"id": "battle-creek", "title": "Battle Creek",
     "description": "Cereal city landmarks, from Kimball House 1886 to Kellogg headquarters 1986.",
     "stops": [stop(lm) for lm in landmarks if lm['town'] == 'Battle Creek']},
]
labels = []
for lm in landmarks:
    year = lm.get('year_from')
    era = (f"standing by {year}" if year and lm['confidence'] == 'bracketed'
           else f"{year} to today" if year else "present day; build year not established")
    labels.append({
        "id": slug(lm['name']), "title": lm['name'], "era": era,
        "x": round(lm['x'], 1), "z": round(lm['z'] + 55, 1),
        "year": year or 2026, "timeOfDay": 10,
        "confidence": lm['confidence'], "text": narration(lm),
        "sources": [lm.get('basis') or 'Landmark record in site/data/landmarks.json'],
        "coordNote": f"Viewpoint 55 m south of landmark anchor in site/data/landmarks.json; match {lm.get('match')}, src {lm.get('src_id')}.",
    })

(ROOT / 'site/data/tours.json').write_text(json.dumps(
    {"acknowledgment": ACK, "credits": CREDITS, "meta": META_TOURS, "tours": tours}, indent=1))
(ROOT / 'site/data/labels.json').write_text(json.dumps(
    {"acknowledgment": ACK, "credits": CREDITS,
     "meta": {"title": "Michigan Time Machine - exhibit labels",
              "coordinateSystem": META_TOURS["coordinateSystem"]},
     "labels": labels}, indent=1))
print('tours', [(t['id'], len(t['stops'])) for t in tours], 'labels', len(labels))

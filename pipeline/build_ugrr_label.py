#!/usr/bin/env python3
"""Ship Underground Railroad Memorial label (v0.8.3), labels 84->85.

the maintainer 2026-12-28: "Underground Railroad didnt happen?" The v0.8.2 gate
was the memorial's dedication-date conflict (1993 vs 1994), not the
history. Resolution 2026-12-28: the bronze plaque itself is dated
1993 (transcribed in Harriet Tubman Monuments, Contemporary Monuments
to the Slave Past), WMU/Clio records installed October 1993, and a
secondary source gives dedicated 24 Oct 1993; the 1994 claims are
catalogue/list entries (same Omeka record's Dedicated field, artist
lists). Era layer therefore starts 1993, conflict preserved in text.
Text only; no sculpture geometry/photo reproduced.
Idempotent: replaces entry id underground-railroad-memorial-battle-creek.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import xy as _xy
def to_local(lat, lon): return _xy(lon, lat)

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'site/data'
doc = json.loads((DATA / 'labels.json').read_text())
x, z = to_local(42.318991, -85.179534)  # published memorial location
label = {
    "id": "underground-railroad-memorial-battle-creek",
    "category": "statue",
    "title": "Underground Railroad Memorial (Battle Creek)",
    "era": "1993 to today",
    "x": round(x, 1), "z": round(z, 1),
    "year": 1993, "timeOfDay": 10, "eraFrom": 1993, "eraTo": 2026,
    "confidence": "documented",
    "placementConfidence": "estimated",
    "text": (
        "Ed Dwight's bronze Underground Railroad Memorial stands near the "
        "W.K. Kellogg House in Battle Creek: 28 feet long, 14 feet high, "
        "funded by the Glenn A. Cross Estate and the W.K. Kellogg "
        "Foundation. It depicts Harriet Tubman leading a family of "
        "freedom seekers, and Battle Creek conductors Erastus and Sarah "
        "Hussey, whose house and store served as an Underground Railroad "
        "station; the Hussey site joined the National Park Service "
        "Network to Freedom in 2024. The bronze plaque is dated 1993 "
        "and the memorial was installed in October 1993; some later "
        "catalogue entries give a 1994 dedication, a one-year conflict "
        "preserved here rather than resolved by fiat. The era layer "
        "starts in 1993 on the plaque and installation record. "
        "Sojourner Truth, who made Battle Creek her home, is "
        "commemorated nearby in Monument Park (see her monument and "
        "1857-1883 labels). Label only; no sculpture geometry is "
        "reproduced."
    ),
    "sources": [
        "Harriet Tubman Monuments (Contemporary Monuments to the Slave Past), Underground Railroad Memorial (Battle Creek, MI) — plaque transcription dated 1993, Date Created 1993, catalogue Dedicated field 1994 (conflict preserved), https://harriettubmanmonuments.slaverymonuments.org/items/show/9 (accessed 2026-12-28); "
        "Kate Fulton / Western Michigan University, Clio entry: installed October 1993, https://theclio.com/api/v1/entries/205981/export (accessed 2026-12-28); "
        "National Park Service, Network to Freedom additions 25 Oct 2024 — Erastus and Sarah Hussey Store and House station, https://nps.gov/orgs/1207/ugrrntf_10-25-2024.htm (accessed 2026-12-28); "
        "Michigan DNR / Michigan History Center, Two Michigan sites added to National Underground Railroad Network to Freedom, 28 Oct 2024, https://content.govdelivery.com/accounts/midnr/bulletins/3bea438 (accessed 2026-12-28)"
    ],
    "coordNote": "Published memorial location 42.318991, -85.179534 converted through pipeline/common.py frame; placement estimated, not surveyed.",
}
doc['labels'] = [l for l in doc['labels'] if l['id'] != label['id']] + [label]
doc['meta']['contentLabels'] = (
    'v0.8.3: 37 interiors/statues/events labels (9/10/18); '
    'Underground Railroad Memorial shipped 2026-12-28 — gate had been '
    'the 1993 vs 1994 dedication-date conflict, resolved to plaque/'
    'installation 1993 with conflict preserved in label text; '
    '7 candidates remain gated (State Theatre, Bernard Museum, '
    'Kimball House interiors; C.W. Post statue, Stone History Tower; '
    'Delton postmaster 1877, Kellogg factory fire 1907). '
    'Text only: no photo/plan/sculpture geometry reproduced.'
)
(DATA / 'labels.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False))
man = json.loads((DATA / 'manifest.json').read_text())
man['counts']['exhibit_labels'] = len(doc['labels'])
man['counts']['content_labels'] = 37
(DATA / 'manifest.json').write_text(json.dumps(man, indent=1, ensure_ascii=False))
print('labels', len(doc['labels']), 'x,z', label['x'], label['z'])

#!/usr/bin/env python3
"""Hero-landmark placement manifest from landmarks.json (system parity).
Builders are registry types; bespoke hero depth stays Port Huron-first."""
import json, pathlib, collections
ROOT=pathlib.Path(__file__).resolve().parent.parent
lm=json.load(open(ROOT/'site/data/landmarks.json'))
def builder(l):
    k=(l.get('kind') or '')+' '+l['name'].lower()
    if 'mill' in k: return 'mill'
    if 'church' in k or 'chapel' in k: return 'church'
    if 'theat' in k: return 'theatre'
    if 'library' in k: return 'library'
    if 'school' in k or 'university' in k or 'college' in k: return 'school'
    if 'city hall' in k or 'courthouse' in k or 'county' in k or 'civic' in k: return 'civic'
    if 'stadium' in k: return 'stadium'
    if 'zoo' in k: return 'zoo'
    if 'castle' in k: return 'castle'
    if 'tower' in k: return 'tower'
    return 'commercial'
placements=[{'name':l['name'],'town':l['town'],'builder':builder(l),
  'year_from':l.get('year_from'),'confidence':l['confidence']} for l in lm]
builders=dict(collections.Counter(p['builder'] for p in placements))
out={'system':'hero-landmark placement manifest + builder registry (parity with Port Huron heroes-placement pattern)',
 'note':'System parity now; bespoke hero models by attention, Port Huron flagship first. Dressing placement estimated.',
 'builders':builders,'placements':placements}
p=ROOT/'site/data/heroes.json';p.write_text(json.dumps(out,indent=1))
print('heroes',len(placements),builders,p.stat().st_size)

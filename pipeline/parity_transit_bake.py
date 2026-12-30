#!/usr/bin/env python3
"""GTFS stops/routes (parity-data) -> site/data/transit.json compact xz.
Licence basis FTA public-domain GTFS requirement; agency credit ships."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
src=json.load(open(ROOT/'parity-data/transit-stops-gtfs.json'))
OLAT,OLON,MLAT,MLON=42.465,-85.46,111082.29,82244.91
xz=lambda lat,lon:[round((lon-OLON)*MLON,1),round((OLAT-lat)*MLAT,1)]
stops=[];routes=[]
for feed in src.get('feeds',src if isinstance(src,list) else []):
    agency=feed.get('agency') or feed.get('name') or ''
    for s in feed.get('stops',[]):
        x,z=xz(s['lat'],s['lon']);stops.append([x,z,s.get('name',''),agency])
    shape_map=feed.get('shapes_lonlat',{})
    for r in feed.get('routes',[]):
        cand=[shape_map[sid] for sid in r.get('shape_ids',[]) if sid in shape_map]
        shapes=[]
        if cand:
            pts=max(cand,key=len)  # longest variant per route; full variants in parity-data
            shapes.append([xz(p[1],p[0]) for p in pts])
        routes.append({'name':(r.get('short_name','')+' '+(r.get('long_name','') or '')).strip(),
                       'agency':agency,'color':r.get('color'),'shapes':shapes})
out={'source':'Kalamazoo Metro + Battle Creek Transit GTFS (FTA public-domain GTFS requirement; agency credit)',
 'note':'Modern service only; era-gated, not back-dated. Re-verify with agencies before museum redistribution.',
 'stops':stops,'routes':routes,'counts':{'stops':len(stops),'routes':len(routes),
 'shape_points':sum(len(s) for r in routes for s in r['shapes'])}}
p=ROOT/'site/data/transit.json';p.write_text(json.dumps(out,separators=(',',':')))
print(out['counts'],p.stat().st_size)

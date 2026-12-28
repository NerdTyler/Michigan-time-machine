#!/usr/bin/env python3
import zipfile,pathlib,hashlib,json,os
root=pathlib.Path(__file__).parent; site=root/'site'; ver='0.3.0'
dl=site/'download'; dl.mkdir(exist_ok=True)
zpath=dl/f'michigan-time-machine-{ver}.zip'
# version.json inside the zip carries the version; size/sha of the zip
# itself live in the site version.json written after packaging.
(site/'version.json').write_text(json.dumps({"version":ver,"name":"Michigan Time Machine","notes":"Delton/Prairieville/Banfield/Plainwell + Kalamazoo County + Battle Creek + Port Huron in proper place; statewide eventually","builds":{"web":{"url":"https://argutus.party/games/michigan-time-machine/"},"zip":{"url":f"https://argutus.party/games/michigan-time-machine/download/{zpath.name}","size":None,"sha256":None,"note":"size/sha256 in live version.json"}}},indent=1))
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for p in site.rglob('*'):
  if p.is_file() and 'download' not in p.parts: z.write(p,p.relative_to(site))
 z.writestr('README.txt',"Michigan Time Machine\nBrowser: open index via local server.\nSelf-host: python -m http.server 8000 --bind 0.0.0.0 then open http://<this-computer-address>:8000/ on your network. Keep on your own network.\nStandalone app: queued, not built yet for this map. Browser and self-host are the two routes today.\nData: OpenStreetMap (ODbL), Microsoft Building Footprints, USGS 3DEP, USDA NAIP, Barry/Allegan county address points, U.S. Census Bureau TIGER/Line 2026 address ranges (Kalamazoo + Calhoun counties, estimated interpolation; county address points for Kalamazoo/Calhoun do not ship, licence unstated). Vector layers ship as 4 km tiles under data/tiles/ and stream near the camera. Era building stock before 2026 is an estimated share, not documented years; landmarks carry documented/bracketed/estimated tiers. Facade/yard-tree archetypes are estimated (Delton-area aggregate listing-reference look-notes; Kalamazoo/Portage/Battle Creek urban archetypes by analogy); no listing photos or address-specific interiors ship. Port Huron region synced from /PortHuron/.\n")
sha=hashlib.sha256(zpath.read_bytes()).hexdigest()
(site/'version.json').write_text(json.dumps({"version":ver,"name":"Michigan Time Machine","notes":"Delton/Prairieville/Banfield/Plainwell + Kalamazoo County + Battle Creek + Port Huron in proper place; statewide eventually","builds":{"web":{"url":"https://argutus.party/games/michigan-time-machine/"},"zip":{"url":f"https://argutus.party/games/michigan-time-machine/download/{zpath.name}","size":zpath.stat().st_size,"sha256":sha}}},indent=1))
print(ver,zpath.stat().st_size,sha)

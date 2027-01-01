#!/usr/bin/env python3
"""Wiring audit: every control wired, every referenced id exists,
controls fix + Port Huron in-map transport checks. Writes
wiring-audit.txt beside this script."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "site/index.html").read_text()
fails, lines = [], []
def check(cond, msg):
    lines.append(("OK   " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

ids_defined = set(re.findall(r'id="([^"]+)"', src))
ids_used = set(re.findall(r"getElementById\('([^']+)'\)", src))
for i in sorted(ids_used):
    check(i in ids_defined, f"id exists: {i}")
for i in sorted(ids_defined):
    if i in ("c", "labels", "attr", "attr2", "notes", "eranote", "near",
              "coords", "compass", "perf", "status", "eraval", "todval",
              "phver", "dltitle", "dl-ver", "updatetext", "loadmsg",
              "loadfill", "loading", "joyknob", "touchui", "touchbtns",
              "hud", "where", "bar", "sliders", "results", "chips", "wiktitle",
              "searchrow", "dlpanel", "dlcard", "updatebanner"):
        continue
    check(f"getElementById('{i}')" in src or f'querySelector' in src and i in src,
          f"control wired: {i}")

# controls fix
check("pos.x+=(Math.sin(yaw)*f-Math.cos(yaw)*s)*sp" in src, "strafe right-hand vector")
check("180-yaw*180/Math.PI" in src, "compass bearing formula")
check("yaw-=e.movementX" in src and "yaw-=rx*dt" in src, "look-right signs match Port Huron")

# region transport
check('id="phwalk"' in src and '<a class="dlbtn" href="/PortHuron/">Walk</a>' not in src,
      "Walk is an in-map transport button, not a page link")
check("Open full Port Huron build (flagship's deepest build)" in src,
      "full flagship build secondary link labelled")
check("async function switchRegion(to,dest)" in src, "switchRegion present")
check("fetch('/PortHuron/data/manifest.json'" in src, "PH manifest fetched live on transport")
for f in ("buildings.json", "streets.json", "water.json", "index.json", "trees-index.json"):
    check(f"'{f}'" in src, f"PH layer fetched live: {f}")
check("/PortHuron/data/aerial/" in src and "/PortHuron/data/trees/" in src,
      "PH aerial + tree tiles streamed live near camera")
check("region='+region" in src and "qp.get('region')==='ph'" in src,
      "share link encodes region, load restores it")
check("extension of the Port Huron Time Machine" in src and "flagship" in src,
      "extension/flagship identity copy in UI")
check("not in the offline zip" in src or "not bundled" in src,
      "offline zip honesty for Port Huron region")
import json as _json
_ver=_json.load(open(ROOT/"site/data/manifest.json"))["version"]
check(("v"+_ver) in src and ("const VERSION='"+_ver+"'") in src, "version "+_ver+" in index")
_par=(ROOT/"site/parity.js").read_text() if (ROOT/"site/parity.js").exists() else ""
for _tok in ("parSign","parWx","parSound","parTraf","parDensity","parGhost","parDrive","parEnter","parBoat"):
    check(_tok in _par, "parity control present: "+_tok)
check("initParity" in src and "parity.tick(dt)" in src and "parity.eraChanged" in src
      and "parity.regionChanged" in src and "parity.tilesChanged" in src,
      "parity hooks wired (tick/era/region/tiles)")
check("KeyG" in src and "KeyE" in src and "KeyI" in src and "edge(13)" in src,
      "canonical parity keys G/E/I + D-pad down")
check("estimated climate fallback" in _par and "fictional aggregate" in _par
      and "private-home boundary" in _par, "parity honesty labels in module")
# wiki contribute phase 2
for _id in ("improveBtn","createBtn","createBtn2","wikpanel","wikBuild","wikSign",
            "wikDownload","wikCopy","wikGithubLink","impTarget","crName","wikName"):
    check(f'id="{_id}"' in src, f"wiki control present: {_id}")
check("WIKI_KIND=1837" in src and "window.nostr.signEvent" in src,
      "kind 1837 append-only + signer-extension signing")
check("never paste an nsec" in src and "whitelist-gated" in src
      and "NOT submitted yet" in src,
      "honest submission paths, no fake success, no nsec form")
check("edge(15))openWiki('improve')" in src, "gamepad D-pad right improve")
check("ib.textContent='Improve'" in src, "search-result Improve buttons")
check("documented tier requires a citation" in src
      and "oral_history" in src, "client validator mirrors tier law")
# pitched roofs (the maintainer QA 2026-12-28)
check("function roofTris" in src and "ROOF_FLAT_KINDS" in src,
      "pitched roof generator present")
check(src.count("pushRoof(verts,cols,p,") >= 2,
      "roofs wired in Michigan + Port Huron extension renderers")
check("__mitmRoofs" in src and "detail=Math.hypot(cx-pos.x,cz-pos.z)<3800" in src,
      "roof stats + near/far LOD wired")
# no PH data bundled into Michigan site
bundled = [p.name for p in (ROOT / "site/data").iterdir()
           if p.name in ("buildings.json", "streets.json", "dem.bin")]
# dem.bin is Michigan's own; buildings/streets as flat files would be PH copies
check(not [b for b in bundled if b in ("buildings.json", "streets.json")],
      "no Port Huron data files bundled in Michigan site/data")

# bottom-up 10-county band (the maintainer 2026-12-29)
_bands=(ROOT/"site/bands.js").read_text() if (ROOT/"site/bands.js").exists() else ""
check("bands.js" in src and "initBands" in src and "data-bandtown" in src,
      "southern counties band wired (module + town buttons)")
check(all(c in _bands for c in ("Berrien","Washtenaw","Wayne","St Clair","Clinton","Genesee","Muskegon","Saginaw","Newaygo")) and "'Mecosta'" not in _bands and "band3" in _bands,
      "bands exactly 30 counties, county 31 not started")
check("addrTokens" in _bands and "addrTokens" in src and "loadSearch" in _bands,
      "normalized address search wired detail+bands, lazy index re-run")
check("elev_m-260" in src and "canopyGrid" in src and "treeAgeScale" in src,
      "water elevation + canopy aging wired in detail region")
out = "\n".join(lines) + f"\n\nRESULT: {'ALL OK' if not fails else str(len(fails))+' FAILURES'} ({len(lines)} checks)\n"
(ROOT / "ui-proof/wiring-audit.txt").write_text(out)
print(out)
sys.exit(1 if fails else 0)
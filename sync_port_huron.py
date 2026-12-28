#!/usr/bin/env python3
"""Record Port Huron live version into Michigan Time Machine regions sync file."""
import json, urllib.request, pathlib, datetime
root=pathlib.Path(__file__).parent
try:
    v=json.load(urllib.request.urlopen("https://argutus.party/PortHuron/version.json",timeout=20))
    ver=v.get("version")
except Exception:
    v=json.load(open(root.parent/"port-huron-diorama/site/version.json")); ver=v.get("version")
out={"portHuronVersion":ver,"syncedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source":"https://argutus.party/PortHuron/version.json"}
(root/"site/port-huron-sync.json").write_text(json.dumps(out,indent=1))
print(out)

#!/usr/bin/env python3
"""Parity phase 1: LOC then/now photo-spot candidates for Michigan towns.
LOC JSON API, rights field captured verbatim per item; nothing is
cleared for shipping here — rights_status stays 'check' unless LOC
states no known restrictions / public domain. No images downloaded."""
import json, os, time, urllib.parse, urllib.request

TOWNS = ["Kalamazoo Michigan", "Battle Creek Michigan", "Plainwell Michigan",
         "Delton Michigan", "Portage Michigan", "Otsego Michigan"]
OUT = os.path.join(os.path.dirname(__file__), "..", "parity-data", "photo-candidates.json")

def fetch(q):
    url = "https://www.loc.gov/photos/?" + urllib.parse.urlencode(
        {"q": q, "fo": "json", "c": 40, "at": "results"})
    req = urllib.request.Request(url, headers={"User-Agent": "michigan-time-machine parity-prep"})
    return json.load(urllib.request.urlopen(req, timeout=60)).get("results", [])

def main():
    items, seen = [], set()
    for town in TOWNS:
        for r in fetch(town):
            url = r.get("url") or r.get("id")
            if not url or url in seen:
                continue
            seen.add(url)
            rights = (r.get("rights") or r.get("rights_advisory") or "")
            low = rights.lower()
            status = ("no-known-restrictions-stated" if "no known restrictions" in low
                      else "public-domain-stated" if "public domain" in low else "check")
            items.append({"town_query": town, "title": r.get("title"), "date": r.get("date"),
                          "url": url, "rights_verbatim": rights, "rights_status": status})
        time.sleep(1)  # polite rate
    from collections import Counter
    doc = {"source": "Library of Congress JSON API (loc.gov/photos)",
           "counts": {"candidates": len(items),
                      "by_rights_status": dict(Counter(i["rights_status"] for i in items)),
                      "by_town_query": dict(Counter(i["town_query"] for i in items))},
           "items": items,
           "note": "Candidates only. Phase 2: per-item rights check, viewpoint estimate labelled, image shipped only if rights clear."}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(doc, open(OUT, "w"), indent=1)
    print(json.dumps(doc["counts"], indent=1))

if __name__ == "__main__":
    main()

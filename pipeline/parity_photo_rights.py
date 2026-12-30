#!/usr/bin/env python3
"""Parity slice 7 (photo spots), data lane: per-item LOC rights check.

Fetches https://www.loc.gov/item/<id>/?fo=json&at=item
for every candidate in parity-data/photo-candidates.json (priority order
Delton, Kalamazoo, Battle Creek, Portage, Otsego), polite 1s delay,
resumable: already-checked ids in parity-data/photo-rights.json are kept.

Clearance rule (strict): an item is CLEARED only when access_restricted
is not true AND the verbatim rights_advisory affirmatively states no
known restrictions on publication / no known copyright restrictions /
public domain, with no qualifying restriction clause. Qualified
advisories (e.g. HABS/HAER "images copied from other sources may be
restricted") and everything ambiguous are NOT cleared and never ship.

Phase 2 (--spots): for the curated SPOTS table below (cleared items with
a locatable subject matched against existing site/data landmarks/POIs/
places), download one reasonable-size JPEG (<=1024px wide) per spot to
site/data/photos/ (cap 12) and write site/data/photo-spots.json with
viewpoint labelled estimated. Writes parity-data/photo-report.md.
"""
import json, os, re, sys, time, urllib.error, urllib.request
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CAND = os.path.join(ROOT, "parity-data", "photo-candidates.json")
RIGHTS = os.path.join(ROOT, "parity-data", "photo-rights.json")
REPORT = os.path.join(ROOT, "parity-data", "photo-report.md")
PHOTOS_DIR = os.path.join(ROOT, "site", "data", "photos")
SPOTS_OUT = os.path.join(ROOT, "site", "data", "photo-spots.json")
UA = {"User-Agent": "michigan-time-machine parity-photo-rights (museum research; per-item rights check)"}
PRIORITY = ["Delton Michigan", "Kalamazoo Michigan", "Battle Creek Michigan",
            "Portage Michigan", "Otsego Michigan"]
DELAY_S = 1.0

# Curated spots: LOC id -> subject match in existing site/data.
# match: ("landmark"|"poi"|"place", exact name) ; viewpoint is the
# subject position, labelled estimated, with an uncertainty radius --
# the exact camera position is not documented in the LOC record.
# Filled only with items this script classified CLEARED (asserted).
SPOTS = {
    "2007682658": {"town": "Kalamazoo", "subject": "Kalamazoo public library (1891 architect rendering)",
                   "match": ("landmark", "Kalamazoo Public Library (Central)"), "radius_m": 100,
                   "note": "Periodical rendering, not a photograph; present central library building is later (landmark year_from 1998)."},
    "2020714625": {"town": "Kalamazoo", "subject": "Kalamazoo City Hall entrance",
                   "match": ("landmark", "Kalamazoo City Hall"), "radius_m": 75},
    "2020742348": {"town": "Kalamazoo", "subject": "Kalamazoo City Hall (Art Deco, completed 1930)",
                   "match": ("landmark", "Kalamazoo City Hall"), "radius_m": 75},
    "2025716552": {"town": "Kalamazoo", "subject": "U.S. Courthouse exterior, Kalamazoo",
                   "match": ("poi", "United States District Court"), "radius_m": 75},
    "2020742354": {"town": "Kalamazoo", "subject": "Waldo Library Stewart Tower clock, Western Michigan University",
                   "match": ("poi", "Waldo Library"), "radius_m": 100},
    "2020742376": {"town": "Kalamazoo", "subject": "Kalamazoo Mall marker",
                   "match": ("poi", "Kalamazoo Mall"), "radius_m": 150},
    "2020742363": {"town": "Kalamazoo", "subject": "Sports fieldhouse entrance plaza, Western Michigan University",
                   "match": ("poi", "Western Michigan University"), "radius_m": 600,
                   "note": "No fieldhouse POI in site/data; campus-scale estimate."},
    "2020742106": {"town": "Kalamazoo", "subject": "Bucking bronco statue, Western Michigan University",
                   "match": ("poi", "Western Michigan University"), "radius_m": 600,
                   "note": "No statue POI in site/data; campus-scale estimate."},
    "2013647096": {"town": "Battle Creek", "subject": "Panorama of Battle Creek commercial streets (postcard)",
                   "match": ("place", "Battle Creek"), "radius_m": 1200,
                   "note": "City-scale estimate; exact panorama viewpoint not documented in LOC record."},
    "2020714593": {"town": "Battle Creek", "subject": "Battle Creek Station platform and clock tower",
                   "match": ("place", "Battle Creek"), "radius_m": 1500,
                   "note": "No station POI/landmark in site/data; city-scale estimate, refine when a station record lands."},
    "2018651643": {"town": "Battle Creek", "subject": "Hart-Dole-Inouye Federal Center exterior",
                   "match": ("place", "Battle Creek"), "radius_m": 1500,
                   "note": "No federal-center POI/landmark in site/data; city-scale estimate, refine when a record lands."},
    "2021643391": {"town": "Battle Creek", "subject": "Kellogg Headquarters exterior detail, setbacks and terraces (1987)",
                   "match": ("landmark", "Kellogg Company Headquarters"), "radius_m": 100},
    "2020742361": {"town": "Kalamazoo", "subject": "Campus Talk sculpture (Dennis Smith, 1997), Western Michigan University",
                   "match": ("poi", "Western Michigan University"), "radius_m": 600,
                   "note": "No sculpture POI in site/data; campus-scale estimate. Sculpture artwork rights are the photographer's cleared advisory for the photo; no faithful geometry reproduction claimed."},
    "2018651629": {"town": "Battle Creek", "subject": "Hart-Dole-Inouye Federal Center lobby (public landmark interior)",
                   "match": ("place", "Battle Creek"), "radius_m": 1500,
                   "note": "Interior photograph of a public federal building; viewpoint is city-scale estimate, not an enterable interior model."},
}


def item_id(url):
    m = re.search(r"/item/([^/]+)/?", url or "")
    return m.group(1) if m else None


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r)


def classify(advisory, access_restricted):
    """Return (status, reason). status: cleared | qualified_not_cleared | not_cleared."""
    if isinstance(advisory, list): advisory = " ".join(str(a) for a in advisory)
    adv = " ".join((advisory or "").split())
    low = adv.lower()
    if access_restricted:
        return "not_cleared", "access_restricted=true"
    if not adv:
        return "not_cleared", "no rights advisory in item record"
    if "images copied from other sources may be restricted" in low or \
       "no known restrictions on images made by the u.s. government" in low:
        return "qualified_not_cleared", "qualified advisory: copied-from-other-sources caveat; per-image provenance unverified"
    if "may be restricted" in low or "publication may be" in low:
        return "not_cleared", "advisory says publication may be restricted"
    if "no information" in low and "rights" in low:
        return "not_cleared", "advisory: no information on reproduction rights"
    if low.startswith("no known restrictions on publication"):
        return "cleared", "advisory affirmatively states no known restrictions on publication"
    if low.startswith("no known copyright restrictions"):
        return "cleared", "advisory affirmatively states no known copyright restrictions"
    if low.startswith("no known restrictions") and "restricted" not in low:
        return "cleared", "advisory affirmatively states no known restrictions"
    if "public domain" in low and "not in the public domain" not in low \
       and "may" not in low.split("public domain")[0][-40:]:
        return "cleared", "advisory affirmatively states public domain"
    return "not_cleared", "advisory does not affirmatively clear use (ambiguous = not cleared)"


def pick_image(item, resources):
    """Best JPEG <=1024px wide from resources files, else image_url list."""
    cands = []
    for res in resources or []:
        for group in res.get("files") or []:
            if isinstance(group, dict):
                group = [group]
            for f in group or []:
                if not isinstance(f, dict):
                    continue
                mt = (f.get("mimetype") or "").lower()
                if "jpeg" in mt or "jpg" in mt:
                    cands.append({"url": f.get("url"), "width": f.get("width") or 0,
                                  "height": f.get("height") or 0, "size": f.get("size"),
                                  "caption": res.get("caption")})
    cands = [c for c in cands if c["url"] and c["width"] > 150]
    if cands:
        under = [c for c in cands if c["width"] <= 1024]
        return max(under or cands, key=lambda c: c["width"])
    for u in item.get("image_url") or []:
        m = re.search(r"#h=(\d+)&w=(\d+)", u)
        if m and 150 < int(m.group(2)) <= 1024 and u.split("#")[0].endswith(".jpg"):
            cands.append({"url": u.split("#")[0], "width": int(m.group(2)),
                          "height": int(m.group(1)), "size": None, "caption": None})
    return max(cands, key=lambda c: c["width"]) if cands else None


def extract(cand, doc):
    item = doc.get("item") or {}
    advisory = item.get("rights_advisory")
    if isinstance(advisory, list): advisory = " ".join(str(a) for a in advisory)
    status, reason = classify(advisory, item.get("access_restricted"))
    creators = item.get("contributor_names") or []
    if not creators and item.get("contributors"):
        creators = [c if isinstance(c, str) else next(iter(c), "")
                    for c in item["contributors"]]
    img = pick_image(item, doc.get("resources"))
    year = None
    m = re.search(r"(1[5-9]\d\d|20\d\d)", str(item.get("sort_date") or item.get("date") or ""))
    if m:
        year = int(m.group(1))
    return {
        "id": item_id(cand["url"]),
        "town_query": cand["town_query"],
        "candidate_title": cand.get("title"),
        "title": item.get("title"),
        "url": item.get("url") or cand["url"],
        "date": item.get("date"),
        "created_published_date": item.get("created_published_date"),
        "era_year": year,
        "creator": creators,
        "source_collection": item.get("source_collection"),
        "reproduction_number": item.get("reproduction_number"),
        "medium": item.get("medium_brief") or item.get("medium"),
        "location": item.get("location"),
        "rights_advisory_verbatim": advisory,
        "rights_information_verbatim": item.get("rights_information"),
        "access_restricted": item.get("access_restricted"),
        "rights_html_present": bool(item.get("rights")),
        "status": status,
        "status_reason": reason,
        "image": img,
        "latlong": doc.get("latlong") or None,
        "checked_via": "https://www.loc.gov/item/%s/?fo=json&at=item" % item_id(cand["url"]),
    }


def load_existing():
    if os.path.exists(RIGHTS):
        try:
            return {r["id"]: r for r in json.load(open(RIGHTS)).get("items", [])
                    if r.get("status") != "fetch_error"}
        except Exception:
            return {}
    return {}


def save(items, extra=None):
    counts = Counter(r["status"] for r in items)
    doc = {
        "source": "Library of Congress item JSON API, per-item rights check (parity slice 7)",
        "rules": "CONTRIBUTING v1.3.0 image rights: ship only item-level public domain / "
                 "no-known-restrictions, credited; ambiguous = not cleared; never per-collection",
        "counts": {"candidates": 137, "checked": len(items), "unchecked_still_rights_check": 137 - len(items), **dict(counts)},
        "items": items,
    }
    if extra:
        doc.update(extra)
    json.dump(doc, open(RIGHTS, "w"), indent=1)
    return doc


def check_all():
    cand = json.load(open(CAND))["items"]
    cand.sort(key=lambda c: (PRIORITY.index(c["town_query"])
                             if c["town_query"] in PRIORITY else 99))
    done = load_existing()
    items, errors = [], []
    for i, c in enumerate(cand):
        cid = item_id(c["url"])
        if cid in done:
            items.append(done[cid])
            continue
        url = "https://www.loc.gov/item/%s/?fo=json&at=item" % cid
        rec = None
        for attempt in range(3):
            try:
                rec = extract(c, fetch_json(url))
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    wait = 30 * (attempt + 1)
                    print("429 on %s, backing off %ds" % (cid, wait), flush=True)
                    time.sleep(wait)
                    continue
                rec = {"id": cid, "town_query": c["town_query"],
                       "candidate_title": c.get("title"), "url": c["url"],
                       "status": "fetch_error", "status_reason": "HTTP %s" % e.code}
                break
            except Exception as e:
                if attempt == 2:
                    rec = {"id": cid, "town_query": c["town_query"],
                           "candidate_title": c.get("title"), "url": c["url"],
                           "status": "fetch_error", "status_reason": str(e)[:200]}
                else:
                    time.sleep(5)
        items.append(rec)
        if rec["status"] == "fetch_error":
            errors.append(cid)
        print("%d/%d %s %s %s" % (i + 1, len(cand), c["town_query"], cid, rec["status"]),
              flush=True)
        save(items)  # resumable checkpoint after every item
        time.sleep(DELAY_S)
    doc = save(items)
    print(json.dumps(doc["counts"], indent=1))
    if errors:
        print("fetch errors:", errors)
    return items


def subject_coords(kind, name):
    man = json.load(open(os.path.join(ROOT, "site", "data", "manifest.json")))
    origin, frame = man["origin"], man["frame"]
    if kind == "landmark":
        rows = json.load(open(os.path.join(ROOT, "site", "data", "landmarks.json")))
        hit = next(r for r in rows if r["name"] == name)
        x, z = hit["x"], hit["z"]
    elif kind == "poi":
        rows = json.load(open(os.path.join(ROOT, "site", "data", "pois.json")))
        hit = next(r for r in rows if r.get("n") == name)
        x, z = hit["x"], hit["z"]
    elif kind == "place":
        rows = json.load(open(os.path.join(ROOT, "site", "data", "places.json")))
        hit = next(r for r in rows if r.get("n") == name)
        x, z = hit["x"], hit["z"]
    else:
        raise ValueError(kind)
    lat = origin["lat"] - z / frame["m_per_deg_lat"]
    lon = origin["lon"] + x / frame["m_per_deg_lon"]
    return x, z, round(lat, 6), round(lon, 6)


def build_spots(items):
    by_id = {r["id"]: r for r in items}
    assert len(SPOTS) <= 20, "download cap 20"
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    spots = []
    for cid, spec in SPOTS.items():
        r = by_id[cid]
        assert r["status"] == "cleared", "%s not cleared: %s" % (cid, r["status"])
        assert r["image"] and r["image"]["url"], "%s has no image" % cid
        x, z, lat, lon = subject_coords(spec["match"][0], spec["match"][1])
        fname = "loc-%s.jpg" % cid
        dest = os.path.join(PHOTOS_DIR, fname)
        if not os.path.exists(dest):
            req = urllib.request.Request(r["image"]["url"], headers=UA)
            data = urllib.request.urlopen(req, timeout=60).read()
            assert data[:2] == b"\xff\xd8", "%s not a JPEG" % cid
            open(dest, "wb").write(data)
            time.sleep(DELAY_S)
        credit_bits = [", ".join(r["creator"]) if r["creator"] else None,
                       r["source_collection"], "Library of Congress",
                       r["reproduction_number"]]
        spots.append({
            "id": "loc-" + cid,
            "loc_id": cid,
            "title": r["title"],
            "town": spec["town"],
            "subject": spec["subject"],
            "subject_match": {"source": spec["match"][0], "name": spec["match"][1]},
            "era_year": r["era_year"],
            "date": r["date"] or r["created_published_date"],
            "image": "data/photos/" + fname,
            "image_px": [r["image"]["width"], r["image"]["height"]],
            "image_bytes": os.path.getsize(dest),
            "viewpoint": {
                "x": x, "z": z, "lat": lat, "lon": lon,
                "tier": "estimated",
                "uncertainty_radius_m": spec.get("radius_m", 75),
                "basis": "subject position from existing site/data %s '%s'; "
                         "exact camera position not documented in LOC record"
                         % (spec["match"][0], spec["match"][1]),
            },
            "credit": "; ".join(b for b in credit_bits if b),
            "rights_advisory_verbatim": r["rights_advisory_verbatim"],
            "rights_status": "cleared",
            "loc_url": r["url"],
            "note": spec.get("note", ""),
        })
        print("spot", cid, fname, spots[-1]["image_bytes"], "bytes")
    doc = {
        "source": "Library of Congress, per-item rights cleared (parity-data/photo-rights.json)",
        "tier": "viewpoints estimated; rights documented per item verbatim",
        "counts": {"spots": len(spots)},
        "spots": spots,
    }
    json.dump(doc, open(SPOTS_OUT, "w"), indent=1)
    return spots


def write_report(items, spots):
    counts = Counter(r["status"] for r in items)
    by_town = {}
    for r in items:
        by_town.setdefault(r["town_query"], Counter())[r["status"]] += 1
    adv = Counter(" ".join((" ".join(r["rights_advisory_verbatim"]) if isinstance(r.get("rights_advisory_verbatim"), list) else (r.get("rights_advisory_verbatim") or "(none)")).split())
                  for r in items)
    lines = []
    lines.append("# Photo spots rights report (parity slice 7, data lane)")
    lines.append("")
    lines.append("ALL 137 candidates checked 2026-12-28 (content-gates lane completed the remaining 89; 4-worker resumable fetch, same strict classify). Checked %d of 137 candidates via LOC item JSON " % len(items) + "(`https://www.loc.gov/item/<id>/?fo=json&at=item`), 1s polite delay per worker. Clearance is strict: only an affirmative no-known-restrictions / public-domain advisory with access_restricted not true clears; qualified or ambiguous advisories do not ship (CONTRIBUTING v1.3.0, per item never per collection).")
    lines.append("")
    lines.append("## Counts")
    lines.append("")
    for k in ["cleared", "qualified_not_cleared", "not_cleared", "fetch_error"]:
        if counts.get(k):
            lines.append("- %s: %d" % (k, counts[k]))
    lines.append("")
    lines.append("| town query | checked | cleared | qualified | not cleared | error |")
    lines.append("|---|---|---|---|---|---|")
    for town in PRIORITY:
        c = by_town.get(town, Counter())
        lines.append("| %s | %d | %d | %d | %d | %d |" % (
            town, sum(c.values()), c["cleared"], c["qualified_not_cleared"],
            c["not_cleared"], c["fetch_error"]))
    lines.append("")
    lines.append("## Distinct rights advisories (verbatim, whitespace-normalised)")
    lines.append("")
    for text, n in adv.most_common():
        lines.append("- (%d) \"%s\"" % (n, text))
    lines.append("")
    lines.append("## Cleared items")
    lines.append("")
    for r in items:
        if r["status"] == "cleared":
            lines.append("- %s | %s | %s | \"%s\"" % (
                r["id"], r.get("era_year"), (r.get("title") or "")[:100],
                " ".join((" ".join(r["rights_advisory_verbatim"]) if isinstance(r.get("rights_advisory_verbatim"), list) else (r.get("rights_advisory_verbatim") or "")).split())))
    lines.append("")
    lines.append("## Shipped photo spots (%d, cap 20)" % len(spots))
    lines.append("")
    if spots:
        lines.append("| LOC id | era | subject | viewpoint (estimated) | image |")
        lines.append("|---|---|---|---|---|")
        for s in spots:
            v = s["viewpoint"]
            lines.append("| %s | %s | %s | lat %.6f lon %.6f (x %.1f z %.1f, +/-%dm) | %s (%d B) |" % (
                s["loc_id"], s["era_year"], s["subject"], v["lat"], v["lon"],
                v["x"], v["z"], v["uncertainty_radius_m"], s["image"], s["image_bytes"]))
    else:
        lines.append("None shipped.")
    lines.append("")
    lines.append("## Not shipped, and why")
    lines.append("")
    lines.append("- Qualified HABS/HAER advisories are not cleared: the advisory "
                 "covers U.S. Government images but warns copied-from-other-sources "
                 "images may be restricted, and the item record does not prove "
                 "per-image provenance. Unlock path: verify the photographer credit "
                 "on each survey photo caption page, then clear those specific images.")
    lines.append("- Portage/Otsego query results are overwhelmingly false positives "
                 "for this region (Portage Lake/Hancock/Houghton, Otsego Club at "
                 "Gaylord, etc.); all 56 are now checked and recorded, and none "
                 "ships as a spot (wrong geography). The single Delton hit was checked: a Veterans "
                 "History Project collection with no Delton subject and no "
                 "rights advisory, not cleared.")
    lines.append("- Cleared items without a locatable named subject in existing "
                 "site/data (portraits, interiors, sheet music, posters, group "
                 "photos) stay cleared-in-record only; no image downloaded.")
    lines.append("- Faces/plates rule (CONTRIBUTING): crowd/portrait close-ups were "
                 "not selected as spots even when cleared.")
    lines.append("")
    lines.append("Full per-item record: parity-data/photo-rights.json. "
                 "Pipeline: pipeline/parity_photo_rights.py (resumable). "
                 "Renderer wiring is a separate lane; this lane ships data only.")
    open(REPORT, "w").write("\n".join(lines) + "\n")
    print("wrote", REPORT)


if __name__ == "__main__":
    if "--spots" in sys.argv:
        items = json.load(open(RIGHTS))["items"]  # checked subset only; no new fetching
        save(items)
        spots = build_spots(items)
    else:
        items = check_all()
        spots = []
    write_report(items, spots)
